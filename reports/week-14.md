# Semester Week 14 Progress Report

## Completed Work

This week, I extended GradPath with a structured autonomous workflow.

- Created `src/agent_state.py` to track goals, plans, step statuses, errors, and execution traces.
- Created `src/planner.py` for rule-based planning and replanning.
- Added an observation callback to `src/agent.py`.
- Created `src/workflow.py` to connect planning with real tool execution.
- Implemented completed, partial, and failed workflow statuses.
- Added explicit stopping reasons and execution limits.
- Created `tests/test_workflow.py` with eight new tests.
- Selected a 2026 research paper for the Level A requirement.
- Documented the paper in `reports/paper-selection.md`.

## Important Commits

- `9e511bab3400bd10563f5bbfd18c3a56832ee002` - Implemented autonomous workflow,
  structured agent state, rule-based planning and replanning,
  tool observation, stopping conditions, eight workflow tests,
  and updated README documentation.

## Current Functionality

GradPath receives a master's program research request and creates a structured task plan.

The LLM can call read-only tools to search programs, retrieve details, compare programs, and check scholarships.

The workflow records tool execution results and updates the status of relevant plan steps.

If information is missing, the planner adds a safe fallback step instead of inventing data.

At the end, GradPath records its final status and stopping reason.

A multi-step test successfully completed four agent rounds with three tool calls.

The agent searched for Italian Data Science programs, compared two universities, and checked scholarship information.

Since the scholarship information was unavailable, the workflow added a fallback step and finished with the status `partial`.

## Testing Results

All 38 Python tests passed:

- Week 11: 5 tests.
- Week 12: 13 tests.
- Week 13: 12 tests.
- Week 14: 8 tests.

The Week 14 tests cover successful execution, missing data, skipped actions, unauthorized tools, repeated failures, round limits, tool-call limits, and API exceptions.

Tests use mocked model responses to verify program logic without unnecessary API costs.

The Week 14 workflow has not yet been tested with a live LLM request.

## Problems Encountered

The existing Week 13 agent could execute tools but did not maintain a structured task plan.

It was also necessary to track which actions succeeded, which failed, and why execution stopped.

Missing scholarship information was another challenge because the agent should not invent unsupported details.

## Solutions

I implemented a separate state structure and rule-based planner.

I added a tool observation callback while preserving the existing Week 13 agent functionality.

I added safe replanning behavior when tool results were missing or unsuccessful.

I implemented explicit final statuses and tested several stopping conditions.

## Research Paper

I selected the paper "When Tools Fail, Agents Fabricate: Silent Failure and Verification-First Oversight in Tool-Using LLM Agents" by Gün Kaynar, Boshen Yan, and Carl Kingsford.

It was first released on 20 November 2026.

The paper explains why tool-using agents can produce incorrect answers when tool outputs are incomplete or unreliable.

This topic is relevant to GradPath because the agent must handle unknown university and scholarship information safely.

The paper information and planned experiment explanation are recorded in `reports/paper-selection.md`.

## What I Learned

I learned how to structure an autonomous agent workflow, track execution state, observe tool calls, revise plans, and distinguish completed, partial, and failed execution.

I also learned how to test workflow failures and stopping conditions using mocked LLM responses.

## Next Week

In Week 15, I plan to improve the reliability of GradPath.

The next tasks include testing prompt injection against GradPath, improving execution traces, checking answer grounding, testing more difficult workflows, and strengthening error recovery.

The current planner uses predefined rules and fallback steps. It is not yet a fully dynamic LLM planner.
