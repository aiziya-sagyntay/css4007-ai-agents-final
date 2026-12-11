"""GradPath Week 14: autonomous agent workflow."""

from agent import run_agent
from agent_state import AgentState, PlanStep
from planner import create_plan, observe_result, finalize_plan
from verification import verify_answer


TOOL_TO_STEP = {
    "search_programs": "Find relevant programs in the catalog",
    "get_program_details": "Retrieve detailed program information",
    "compare_programs": "Compare selected programs",
    "find_scholarships": "Check available scholarship information",
}


def run_workflow(
    query,
    client=None,
    max_rounds=7,
    max_tool_calls=10
):
    """Plan, execute tools, track results, and stop safely."""

    state = AgentState(query)
    create_plan(state)
    observed_outputs = []

    def on_retry(error_name, attempt):
        state.trace.append({
            "event": "api_retry",
            "error": error_name,
            "attempt": attempt
        })

    def on_tool(name, arguments, tool_output):
        """Update the plan after each real tool execution."""

        observed_outputs.append(tool_output)
        description = TOOL_TO_STEP.get(name)

        index = next(
            (
                i for i, step in enumerate(state.plan)
                if step.description == description
                and step.status == "pending"
            ),
            None
        )

        if index is None:
            index = len(state.plan)
            state.plan.append(
                PlanStep(
                    description=f"Additional tool call: {name}"
                )
            )

        state.start_step(index)

        observe_result(
            state,
            index,
            name,
            tool_output,
            arguments if isinstance(arguments, dict) else {}
        )

    def close_pending_steps(answer):
        """Mark remaining steps based on actual execution."""

        normalized = answer.lower()

        missing_disclosed = any(
            phrase in normalized
            for phrase in (
                "unknown",
                "unavailable",
                "not available",
                "not provided",
                "not specified",
                "missing",
                "verify",
                "not verified",
            )
        )

        for index, step in enumerate(state.plan):
            if step.status != "pending":
                continue

            state.start_step(index)

            if (
                step.description ==
                "Summarize results and identify missing data"
                and answer.strip()
            ):
                state.complete_step(
                    index, "Final answer generated"
                )

            elif (
                step.description.startswith(
                    "Report unknown scholarship information"
                )
                and missing_disclosed
            ):
                state.complete_step(
                    index, "Missing information disclosed"
                )

            else:
                state.fail_step(
                    index, "Planned action not completed"
                )

    plan_text = "\n".join(
        f"{i}. {step.description}"
        for i, step in enumerate(state.plan, 1)
    )

    augmented_query = (
        f"{state.goal}\n\n"
        "Execution plan:\n"
        f"{plan_text}\n\n"
        "Use the available read-only tools to follow this plan. "
        "Adapt your next actions when tool results are missing "
        "or unsuccessful. Clearly identify unknown information. "
        "Never invent facts or claim live web verification."
    )

    try:
        result = run_agent(
            augmented_query,
            client=client,
            max_rounds=max_rounds,
            max_tool_calls=max_tool_calls,
            on_tool=on_tool,
            on_retry=on_retry
        )

        verification = verify_answer(
            result["answer"], observed_outputs
        )

        safe_answer = result["answer"]

        if not verification["passed"]:
            safe_answer = (
                "The generated response contained unsupported claims "
                "and was withheld. Please verify the requested facts "
                "using official university sources."
            )

        close_pending_steps(safe_answer)

        index = len(state.plan)
        state.plan.append(
            PlanStep("Verify final answer against tool evidence")
        )
        state.start_step(index)

        if verification["passed"]:
            state.complete_step(
                index, "No flagged high-risk claims"
            )
        else:
            state.fail_step(
                index, ", ".join(verification["issues"])
            )

        snapshot = finalize_plan(state)

        return {
            "status": snapshot["status"],
            "answer": safe_answer,
            "verification": verification,
            "rounds": result["rounds"],
            "tool_calls": result["tool_calls"],
            "state": snapshot
        }

    except Exception as error:
        # Preserve the execution trace when the agent stops.
        for index, step in enumerate(state.plan):
            if step.status == "pending":
                state.start_step(index)
                state.fail_step(
                    index, "Interrupted before completion"
                )
            elif step.status == "in_progress":
                state.fail_step(
                    index, "Interrupted during execution"
                )

        state.errors.append(
            f"{type(error).__name__}: {str(error)[:200]}"
        )

        state.finish(
            "failed",
            f"Execution stopped: {type(error).__name__}"
        )

        return {
            "status": "failed",
            "answer": "",
            "rounds": None,
            "tool_calls": [
                event for event in state.trace
                if event["event"] == "tool_call"
            ],
            "state": state.snapshot()
        }
