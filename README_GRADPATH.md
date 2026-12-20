# GradPath - AI Scholarship Research Agent

## Project Overview

GradPath is an AI assistant designed to help students
research master's degrees and scholarship opportunities.

Difficulty level: A (Advanced)

## Week 11 Functionality (historical milestone)

The current prototype can:
- Accept a user question through the command line.
- Send requests to a real OpenAI language model.
- Generate recommendations about master's applications.
- Validate empty and overly long inputs.
- Handle missing API keys and empty model responses.
- Handle OpenAI API errors.

This is an initial LLM-powered prototype.
Autonomous planning and tool calling will be added later.

## Setup

1. Install Python 3.10 or newer.
2. Install dependencies:

   pip install -r requirements.txt

3. Set OPENAI_API_KEY in your environment.
4. Optionally set OPENAI_MODEL (default: gpt-6-luna).

Never commit a real API key.

## Run the Application

python src/gradpath.py --question "What documents do I need for a master's degree?"

## Run Tests

python -m unittest discover -s tests -p "test_gradpath.py" -v

## Limitations

GradPath does not yet have live university search.
It cannot independently verify deadlines, tuition fees,
scholarship amounts, or admission requirements.
Official university sources must be checked.

## Planned Development

Week 12: Core functionality and structured data.
Week 13: LLM tool calling.
Week 14: Multi-step autonomous workflows.
Week 15: Guardrails and reliability.
Week 16: Evaluation and improvements.
Week 17: Final submission and defense.

## AI Assistance

ChatGPT was used to help plan, implement, explain,
and test the initial prototype.
The program was executed and tested in Google Colab.


## Week 12 - Core Functionality

The GradPath prototype now supports a local catalog
of 15 master's degree programs:

- Italy: 8 programs
- Germany: 6 programs
- France: 1 program

### Implemented Features

1. Load and validate the program catalog.
2. Search programs by country, field, and language.
3. Retrieve detailed program information by ID.
4. Check recorded scholarship information.
5. Return an unknown status when scholarship data
   is not available.
6. Reject malformed records and duplicate IDs.
7. Display structured JSON results.

### Run Catalog Search

```bash
python src/gradpath.py --search --country Italy --field "Data Science" --language English
```

### Get Program Details

```bash
python src/gradpath.py --program-id IT-02
```

### Check Scholarships

```bash
python src/gradpath.py --scholarships-for IT-02
```

### Run Automated Tests

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

### Week 12 Test Results

- Python tests: 18 passed.
- Instructor starter tests: 10 passed.
- Integration checks: 3 passed.
- Proposal validation: passed.

### Current Limitations

The catalog contains 15 program records, but
deadlines, tuition fees, scholarship details,
and admission requirements are not yet populated.

Program information and official URLs require
further source verification before being treated
as fully confirmed.

Search tools are currently invoked directly
through the command-line interface.

Automatic LLM tool calling and autonomous planning
are planned for the next development stages.

## Week 13 - LLM Tool Calling

GradPath now supports automatic tool selection using
the OpenAI Responses API.

### Available Agent Tools

1. search_programs - Search the local university catalog.
2. get_program_details - Retrieve information by program ID.
3. find_scholarships - Retrieve recorded scholarship information.
4. compare_programs - Compare two university programs.

### How the Agent Works

1. The user submits a research question.
2. The LLM selects an appropriate tool.
3. GradPath validates the tool name and arguments.
4. The selected Python function is executed.
5. The tool result is returned to the LLM.
6. The LLM may call additional tools or produce an answer.

### Run the AI Agent

```bash
python src/gradpath.py --agent "Find English-taught Data Science master's programs in Italy."
```

### Multi-Step Example

```bash
python src/gradpath.py --agent "Find Data Science programs in Italy and compare Turin with Milano-Bicocca."
```

### Safety and Execution Limits

- Only four predefined read-only tools are allowed.
- Invalid tool names and arguments are rejected.
- Default maximum: 5 agent rounds.
- Default maximum: 8 tool calls.
- Execution stops after 2 tool failures.
- Tool results are treated as data, not instructions.
- The API key is loaded from the environment.

### Week 13 Test Results

- 30 Python unit tests passed.
- 12 new agent tests were added.
- A live tool-calling request completed successfully.
- A live multi-step request completed in 5 rounds
  using 4 tool calls.

### Current Limitations

The agent uses a local catalog of 15 programs.
It cannot verify university information online.

Deadlines, tuition fees, scholarships, and admission
requirements remain unknown in the catalog.

The current agent supports bounded multi-step
tool calling. More advanced planning, persistent
state, and replanning are planned for Week 14.

The current tests do not establish full protection
against prompt injection or all malicious tool data.
Additional guardrail evaluation is planned.

## Week 14 - Autonomous Agent Workflow

GradPath now supports a structured multi-step workflow with
planning, execution state, result observation, and replanning.

### New Components

- `src/agent_state.py`: Stores the goal, plan, step statuses,
  execution trace, errors, and stopping reason.
- `src/planner.py`: Creates a rule-based plan and adds safe
  fallback steps when tool results are missing or unsuccessful.
- `src/workflow.py`: Connects the planner, execution state,
  and LLM tool-calling agent.
- `tests/test_workflow.py`: Tests workflow behavior and
  stopping conditions.

### Workflow

1. Receive the user's research goal.
2. Create a structured plan.
3. Execute tools selected by the LLM.
4. Record tool calls and their outcomes.
5. Revise the plan when information is missing.
6. Generate an answer and record the final state.

### Final Statuses

- `completed`: All planned steps were completed.
- `partial`: Some actions or information were unavailable.
- `failed`: Execution stopped because of an error or limit.

### Testing

Week 14 added 8 automated workflow tests.

All 38 Python tests passed, including tests for successful
execution, missing scholarships, unauthorized tools, API
exceptions, repeated failures, and execution limits.

The automated tests use mocked LLM responses. The Week 14
workflow has not yet been independently tested with a live
LLM request.

### Current Limitations

Planning is rule-based, not generated by a separate LLM
planner. Replanning currently adds predefined safe fallback
steps.

The workflow uses the existing local catalog of 15 programs
and cannot independently verify current university data.

The selected research paper is documented in
`reports/paper-selection.md`.


### Run Autonomous Workflow from CLI

```bash
python src/gradpath.py --workflow "Find Data Science programs in Italy and compare two universities."
```

The `--workflow` option executes the Week 14 autonomous
workflow and displays its status, plan, tool calls,
stopping reason, and final answer.

The `--agent` option remains available for the
Week 13 tool-calling agent.

A live OpenAI API test completed successfully:
3 rounds, 2 tool calls, and status `completed`.

## Week 15 - Reliability and Guardrails

GradPath now includes additional safety checks, output
verification, failure recovery, and execution tracing.

### New Components

- `src/guardrails.py`: Filters selected prompt injection
  patterns in tool results before sending them to the LLM.
- `src/verification.py`: Checks selected high-risk claims
  against available local tool evidence.
- `src/recovery.py`: Retries selected transient API failures
  within a strict limit.
- `src/tracing.py`: Generates privacy-conscious JSON
  execution reports.

### Tool Permissions

GradPath allows only four read-only tools:

1. search_programs
2. get_program_details
3. find_scholarships
4. compare_programs

Unauthorized tools, incorrect argument types, unexpected
arguments, and control characters are rejected.

### Output Verification

The workflow checks for selected unsupported claims
about scholarships, tuition, admission deadlines,
program counts, and live website verification.

If a high-risk claim is flagged, the generated answer
is withheld and the workflow receives a partial status.

These checks are rule-based. Passing verification does
not prove that every statement is factually correct.

### Failure Recovery

Selected temporary API failures receive one additional
attempt. Permanent errors are not retried.

The agent retains execution limits and records retry
events in its state.

### Execution Tracing

The tracing module produces JSON summaries containing
step statuses, tool names, error counts, retries, and
stopping reasons.

Raw user requests, API keys, and full tool responses
are excluded from exported trace reports.

### Week 15 Tests

- 68 Python unit tests passed.
- 10 instructor Node.js tests passed.
- A live OpenAI API workflow was tested.
- Live workflow: 7 rounds and 6 tool calls.
- Final workflow status: partial.
- Output verification: passed, no issues flagged.
- Two missing scholarship results were recorded.

### Limitations

Prompt injection filtering covers selected known patterns,
not all possible attacks.

Output verification uses heuristics and local evidence.
It is not a complete factual verification system.

The university catalog still contains unverified and
missing admission information.

The autonomous planner remains rule-based.


## Week 16 - Evaluation and Final Preparation

Week 16 adds targeted fixes based on additional adversarial evaluation:

- Reject unsupported result counts in words as well as digits (for example, **fifty** programs when the search returns five).
- Detect unsupported universal promises of full funding.
- Check tuition amounts only when the claim is actually about tuition, not living allowances or application fees.
- Distinguish a request to verify an official source from a false claim that the source was already checked.
- Run Python regression tests in GitHub Actions in addition to the instructor Node.js tests.

### Final evaluation and evidence

- **80 automated Python tests** passed in the local offline evaluation with mocked LLM replies (12 new Week 16 regression cases).
- **10 instructor Node.js tests** passed.
- Two reproducible offline scenarios are provided in `evidence/` and produced by `python scripts/generate_demo_evidence.py`.
- Full results, failures, and limitations: `reports/evaluation-results.md`.
- Defense script and challenge examples: `docs/defense-guide.md`.
- A-level research paper slides and speaker notes: `presentation/`.

**Important:** tests using mocked LLM responses are not proof of live OpenAI success. The user previously completed a live Week 15 workflow in Colab. Repeat a live run after applying these latest modifications if API access is available.

### Final checks

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -q
npm test
npm run report -- 16
npm run report -- 17
npm run validate
python scripts/generate_demo_evidence.py
```

**Final project deadline:** 22 December 2026, 23:59 (UTC+05:00). Submit the GitHub fork URL and the actual final commit hash. The Week 17 report is a draft prepared in advance and must be updated to describe genuine Week 17 activity, not retroactively claimed as completed.


## Week 17 - Student Spreadsheet Data Enrichment

Eleven of the 15 existing catalog records have **exact university-and-program matches**
in two user-provided planning CSV spreadsheets. These records now include recorded
deadlines, tuition descriptions, language requirements, admission notes, and
named scholarships. Existing program IDs and tool permission controls are unchanged.

**Warning:** the spreadsheet data have NOT been checked against live official
university pages. `source_checked_on` remains `null`, and each enriched record
includes `source_info`, `data_caveat`, and the relevant cycle. Old deadlines
(e.g. Turin January 2026), forecast deadlines (Pisa/Naples 2027), and 2026/27
fee or scholarship terms must not be presented as current confirmed 2027/28 facts.
Tuition amounts are numeric only when the source explicitly gives an annual
figure; variable and semester-only charges remain textual notes.

The 4 records without an exact corresponding program are unchanged:
FAU Data Science (DE-02), Hamburg Mathematics (DE-03), Hamburg Business
Mathematics (DE-04), and Paris-Saclay M2 Data Science (FR-01). Similar
programs in the spreadsheets were intentionally not substituted.

The complete private planning spreadsheets are **not** committed; only
program-related excerpts and source row identifiers are included.

## Final review regression checks

Executed on 2026-12-21 against the corrected local project:
- 132 Python tests passed, including eight comparison/demo regressions.
- 10 instructor Node.js tests passed.
- Repository validation passed.
- Three offline scenarios passed: completed workflow, missing data with plan revision,
  and a fabricated answer withheld by verification.

The comparison verifier now handles column-oriented tool results and the comparison
includes source text for document dates. Offline scenarios match the enriched catalog.
The earlier 80/124-test counts describe earlier revisions, not the current suite.
No new live OpenAI request or official-university-source check was made in this review.
The earlier live run is recorded separately in evidence/live-catalog-test-2026-12-20.md.
