# Semester Week 15 Progress Report

## Completed Work

This week, I improved the reliability and safety of GradPath.

- Created `src/guardrails.py` for basic prompt injection filtering.
- Added four prompt injection and guardrail tests.
- Strengthened the tool permission and argument validation logic.
- Added eight tool permission tests.
- Created `src/verification.py` to check selected high-risk claims.
- Integrated output verification into the autonomous workflow.
- Added eight output verification tests.
- Created `src/recovery.py` for bounded API retries.
- Added four failure recovery tests.
- Created `src/tracing.py` for sanitized JSON execution reports.
- Added six execution tracing tests.
- Successfully tested the workflow using the OpenAI API.
- Updated the project documentation.

## Important Commits

- `d7dc6d4f364d4d592bf5648371741f5fcdf9c208` - Added prompt injection filtering,
  stronger tool permissions, output verification,
  bounded failure recovery, sanitized execution tracing,
  30 new tests, and updated documentation.

## Current Functionality

GradPath supports a multi-step workflow for researching master's programs and scholarships.

The agent uses four predefined read-only tools. Unauthorized tools and invalid arguments are rejected before execution.

Tool results pass through basic prompt injection filtering before being sent to the language model.

The workflow checks final answers for selected unsupported claims about scholarship guarantees, tuition fees, application deadlines, program counts, and live website verification.

If verification flags a high-risk claim, the answer is withheld and the workflow receives a partial status.

The agent also retries selected temporary API failures within a strict limit.

A separate tracing module produces JSON execution summaries without exporting API keys, complete user requests, or raw tool responses.

## Testing Results

All 68 Python unit tests passed.

This includes:
- 38 tests from Weeks 11–14.
- 4 prompt injection tests.
- 8 tool permission tests.
- 8 output verification tests.
- 4 failure recovery tests.
- 6 execution tracing tests.

All 10 instructor Node.js tests passed.

The Python tests use mocked LLM responses for repeatable testing.

A live OpenAI API workflow was also completed.

Live results:
- Agent rounds: 7.
- Tool calls: 6.
- Final status: partial.
- Output verification: passed.
- Verification issues: none.
- Recorded errors: 2.
- Execution trace events: 28.

The agent identified five English-taught Data Science programs in Italy and compared Turin with Milano-Bicocca.

Scholarship information was unavailable for both programs. The agent reported this limitation instead of inventing scholarship details.

## Problems Encountered

Tool outputs may contain malicious instructions intended to influence the LLM.

The LLM may also generate claims that are not supported by available university records.

Temporary API failures can interrupt execution.

Detailed execution traces may accidentally expose sensitive user inputs or credentials if stored without filtering.

## Solutions

I introduced basic filtering of suspicious instructions in tool results.

I strengthened read-only tool permissions and added strict argument checks.

I implemented output verification for selected high-risk claims.

I added a bounded retry mechanism for temporary API errors.

I created sanitized execution reports that store technical events without raw sensitive content.

## What I Learned

I learned how to test prompt injection attempts, restrict tool execution, verify selected factual claims, handle temporary API failures, and produce privacy-conscious execution traces.

I also learned that passing automated tests does not guarantee complete safety. The reliability of an LLM agent requires several independent checks.

## Next Week

In Week 16, I plan to prepare GradPath for final evaluation and demonstration.

The next tasks include reviewing remaining requirements, improving grounding and error handling, checking repository completeness, running final tests, and preparing evidence for the project defense.

The current guardrails are rule-based and do not guarantee protection from every attack or factual error.
