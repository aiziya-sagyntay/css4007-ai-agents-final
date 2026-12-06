"""Planning and replanning for GradPath."""

from agent_state import AgentState, PlanStep


def create_plan(state: AgentState):
    """Create a task plan based on the user's goal."""

    goal = state.goal.lower()
    steps = []

    wants_compare = any(
        word in goal
        for word in ("compare", "comparison", "versus", " vs ")
    )

    wants_scholarships = any(
        word in goal
        for word in ("scholarship", "funding", "grant")
    )

    wants_details = any(
        word in goal
        for word in ("details", "requirements", "tuition", "deadline")
    )

    wants_search = any(
        word in goal
        for word in (
            "find", "search", "program", "university",
            "universities", "master"
        )
    )

    if wants_search or wants_compare or wants_scholarships:
        steps.append("Find relevant programs in the catalog")

    if wants_details:
        steps.append("Retrieve detailed program information")

    if wants_compare:
        steps.append("Compare selected programs")

    if wants_scholarships:
        steps.append("Check available scholarship information")

    steps.append("Summarize results and identify missing data")

    state.set_plan(steps)
    return state


def observe_result(
    state: AgentState,
    step_index: int,
    tool_name: str,
    tool_output: dict,
    arguments=None
):
    """Update state after observing a tool result."""

    if not isinstance(tool_output, dict):
        raise ValueError("Tool output must be an object.")

    if state.plan[step_index].status != "in_progress":
        raise ValueError("Step must be in progress.")

    outer_status = tool_output.get("status")
    data = tool_output.get("data", tool_output)

    inner_status = (
        data.get("status") if isinstance(data, dict) else None
    )

    missing = (
        outer_status == "error"
        or inner_status in ("unknown", "not_found", "error")
        or (
            tool_name == "search_programs"
            and isinstance(data, dict)
            and data.get("count") == 0
        )
    )

    state.record_tool(
        tool_name,
        arguments or {},
        "missing_or_error" if missing else "ok",
        f"outer={outer_status}, inner={inner_status}"
    )

    if not missing:
        state.complete_step(
            step_index,
            f"{tool_name}: successful result"
        )
        return "continue"

    state.fail_step(
        step_index,
        f"{tool_name}: missing data or tool error"
    )

    # Select a safe fallback without inventing information.
    if tool_name == "find_scholarships":
        fallback = (
            "Report unknown scholarship information "
            "and recommend official verification"
        )
    elif tool_name == "search_programs":
        fallback = (
            "Consider broader search filters "
            "or explain that no matching records exist"
        )
    else:
        fallback = (
            "Report the unavailable information "
            "and suggest a safe next action"
        )

    if not any(
        step.description == fallback for step in state.plan
    ):
        state.plan.append(PlanStep(description=fallback))

        state.trace.append({
            "event": "plan_revised",
            "reason": "Missing data or tool failure",
            "new_step": fallback
        })

    return "replanned"


def finalize_plan(state: AgentState):
    """Finish when no plan steps are still active."""

    if any(
        step.status in ("pending", "in_progress")
        for step in state.plan
    ):
        raise ValueError("Plan still has unfinished steps.")

    if any(step.status == "failed" for step in state.plan):
        state.finish("partial", "Some information was unavailable")
    else:
        state.finish("completed", "All planned steps completed")

    return state.snapshot()
