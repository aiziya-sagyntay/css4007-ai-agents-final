# Semester Week 13 Progress Report

## Completed Work

This week, I implemented LLM tool calling for GradPath, my master's degree and scholarship research agent.

- Created `src/tools.py` with four read-only tools.
- Implemented search_programs, get_program_details, find_scholarships, and compare_programs.
- Added tool schemas for the OpenAI Responses API.
- Created a tool permission allowlist and argument validation.
- Implemented `src/agent.py` with automatic LLM tool selection.
- Added a bounded tool-calling loop.
- Implemented basic error handling and execution limits.
- Integrated the agent into `src/gradpath.py` using the `--agent` option.
- Created 12 automated tests in `tests/test_agent.py`.
- Successfully tested real LLM tool calling.
- Completed a real multi-step research task.
- Updated `README_GRADPATH.md` with Week 13 functionality.

## Important Commits

- `e40e26feea83dd35978a09a182833a8f2f58ae7e` - Implemented four read-only tools,
  automatic LLM tool calling, agent execution limits,
  12 new tests, and updated documentation.

## Current Functionality

GradPath now supports automatic tool selection using an LLM.

Four tools are available:

1. search_programs - Searches the local catalog.
2. get_program_details - Retrieves program information.
3. find_scholarships - Returns recorded scholarship information.
4. compare_programs - Compares two programs.

The agent selects tools based on the user's request, validates arguments, executes Python functions, and returns results to the LLM.

The tool-calling loop supports multiple sequential tool calls.

A real multi-step test completed successfully:
- Status: completed.
- Rounds: 5.
- Total tool calls: 4.
- Tools used: search_programs, get_program_details twice, and compare_programs.

The agent found five Data Science programs in Italy and compared the University of Turin with the University of Milano-Bicocca.

The final response identified missing and unverified information instead of inventing details.

All 30 Python tests passed:
- Week 11: 5 tests.
- Week 12: 13 tests.
- Week 13: 12 tests.

The Week 13 tests use mocked model responses to verify the tool-calling logic.

## Problems Encountered

The previous OpenAI API key had expired, causing an authentication error during the first live agent test.

The agent also needed a way to validate tool names and arguments before executing functions.

Another challenge was supporting multiple tool calls while preventing unlimited execution.

The catalog still has missing information about admission requirements, deadlines, tuition fees, and scholarships.

## Solutions

I replaced the expired API key using Google Colab Secrets without storing the key in the repository.

I implemented an allowlist of permitted tools and argument validation.

I added limits for agent rounds, tool calls, and repeated tool failures.

I used mocked model responses to test the agent without unnecessary API costs.

Missing university information remains marked as unknown.

## What I Learned

I learned how to:
- Define function tools for the OpenAI Responses API.
- Let an LLM independently select tools.
- Execute Python functions based on model tool calls.
- Return tool results to the language model.
- Implement a multi-step tool-calling loop.
- Validate tool arguments and restrict permissions.
- Test agent behavior using mocked API responses.
- Apply basic execution limits and error handling.

## Next Week

In Week 14, I plan to:
- Implement more advanced autonomous planning.
- Add structured agent state and progress tracking.
- Introduce replanning when necessary.
- Improve tool failure handling.
- Test more complex multi-step tasks.
- Continue verifying university catalog information.
- Select and document a research paper for the Level A requirement.

The current version supports bounded multi-step tool calling, but advanced planning, persistent state, and full guardrail evaluation are not yet implemented.
