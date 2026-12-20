# GradPath — Final Project Report (A Level)

## Fork URL and Final Commit Hash

**GitHub:** https://github.com/aiziya-sagyntay/css4007-ai-agents-final

**Reviewed baseline commit:** `cdd1c9bcd156b98904db0955b17967a4c4db18c4`.

**Final submission commit:** provide the exact SHA printed after the final corrective
commit/push. The baseline SHA does not include these follow-up fixes. The submission
SHA is supplied separately because another documentation commit changes HEAD again.


## Demonstrated Level and Functionality

**Claimed level: A — Advanced** (subject to instructor's assessment). GradPath is an LLM-based academic program research assistant. It searches a local catalog of 15 master's programs in Italy, Germany, and France; retrieves details; compares two programs; and returns recorded scholarship information or explicitly `unknown`. The LLM selects tools via the OpenAI Responses API. The application also provides bounded multi-step execution, rule-based planning and adaptation, explicit state, error handling, optional API retries, output verification, and sanitized traces.

## Setup and Execution

1. Python 3.11+ and Node.js 22+ recommended.
2. Run `python -m pip install -r requirements.txt`.
3. Put your OpenAI API key in `OPENAI_API_KEY` (environment / Colab Secrets); never commit the key. `OPENAI_MODEL` optionally selects the model.
4. Execute a live autonomous query:
   `python src/gradpath.py --workflow "Find English-taught Data Science programs in Italy, compare Turin and Milano-Bicocca, and check scholarships."`
5. Local-only search without an API key:
   `python src/gradpath.py --search --country Italy --field "Data Science" --language English`
6. Execute all Python tests:
   `python -m unittest discover -s tests -p "test_*.py" -v`
7. Instructor checks: `npm test`, `npm run validate`, `npm run report -- 16` (and later 17).
8. Reproduce *offline/mock* traces:
   `python scripts/generate_demo_evidence.py`.

## Architecture and Decisions

```text
User goal -> rule-based Planner + AgentState -> OpenAI Responses API
    -> LLM selects a function tool -> validated read-only executor
    -> local program catalog -> sanitized tool data -> LLM observation
    -> update plan and trace -> LLM final answer
    -> rule-based verification -> completed / partial / failed
    -> optional sanitized JSON trace export
```

The four exposed tools are `search_programs`, `get_program_details`, `find_scholarships`, and `compare_programs`. All tools are read-only; there is no email sending, deletion, purchasing, or write tool. Therefore no external-action approval workflow is needed. Tool permissions are enforced in `src/tools.py` (not just in prompts). The model may make conditional tool choices, but the initial plan and fallback descriptions are rule-based, not a standalone autonomous LLM planner.

## Evaluation Results and Limitations

The enriched GradPath implementation was evaluated
using automated tests and the real OpenAI API.

**Automated tests:**
- 124 Python unit tests passed in local preparation.
- 10 instructor Node.js tests passed.
- Output verification regression tests cover dates,
  tuition, scholarships, and misleading claims.

**Real API evaluation on 20 December 2026:**
- The agent completed 8 rounds.
- It compared Turin and Milano-Bicocca.
- It reported recorded tuition, application deadlines,
  document deadlines, and scholarship information.
- Output verification passed with zero flagged issues.
- The final response was returned successfully.
- The workflow status was `partial` because an
  initial unsuccessful search remained in the plan.

**Data provenance:** Admissions and scholarship
information came from student planning spreadsheets.
These records have not been independently verified
using live official university websites.

**Limitations:** GradPath uses a fixed local catalog.
Its planner and output verification are rule-based.
A passing verification does not guarantee that
every statement is factually correct.

See `reports/evaluation-results.md` and
`evidence/live-catalog-test-2026-12-20.md`.


## Catalog Data Enrichment and Provenance

Eleven of the original 15 records now include student-spreadsheet research
notes on application periods, admission conditions, tuition, and scholarship
names. Each enriched record identifies its spreadsheet source, row, and
cycle caveat. The spreadsheet notes have not been independently checked on
official university pages: `source_checked_on` remains `null`.

The 2026 Turin deadline is explicitly marked expired; some Pisa and Naples
2027 dates are forecasts, not confirmed admissions deadlines; 2026/27 fees
and scholarship amounts are not necessarily valid for 2027/28.

Four catalog records have no exact university-and-program match and remain
unknown. Private planning notes and the full source spreadsheets were not
added to the GitHub repository. See `data/README-sources.md` for details.

## Tool Selection Evidence (C/A)

- `tests/test_agent.py`: mocked model responses select search, use sequential tools, and reject unsupported functions.
- `tests/test_workflow.py`: multi-tool execution, missing data, failed actions, and explicit stopping.
- `evidence/offline-multistep-trace.json`: search followed by comparison followed by scholarship lookup with observed plan revision.

Tool call order is LLM-provided, not hardcoded by the local catalog. The deterministic evaluation uses scripted LLM responses so the multi-tool path can be reproduced.

## State, Multi-step Trace, and Guardrails (A)

- **State:** `src/agent_state.py` tracks goal, plan steps and statuses, errors, tool observations, and stop reason.
- **Planning/adaptation:** `src/planner.py` creates and revises a task plan when tools return unknown or unavailable results.
- **Guardrails:** `src/guardrails.py` filters selected prompt-injection patterns. `src/tools.py` denies unauthorized function names, disallowed arguments, wrong types, long inputs, and control characters.
- **Execution limits:** bounded rounds, tool calls, and repeated failures; `src/recovery.py` adds limited retries for transient API errors.
- **Verification:** `src/verification.py` flags some unsupported high-risk claims; negative cases result in a withheld answer and `partial` status.
- **Safe trace:** `src/tracing.py` exports step metadata and tool names without raw user questions or API keys. The reproduction command and files appear in `evidence/`.
- **Mandatory challenge scenarios:** prompt injection, repeated tool failures, unauthorized tool attempts, and execution limit are separately covered by tests (see `reports/evaluation-results.md`).

## Research Paper and Presentation (A)

**Selected paper:** Gün Kaynar, Boshen Yan, and Carl Kingsford. *When Tools Fail, Agents Fabricate: Silent Failure and Verification-First Oversight in Tool-Using LLM Agents*. First released 20 November 2026. https://arxiv.org/abs/2611.28341

The paper introduces RetryRealistic and a verification-first Monitor. Its controlled experiments show correct recovery increasing from 45.6% to 56.3% and fabrication decreasing from 17.3% to 10.8% with the full monitor. See `reports/paper-selection.md` and `presentation/` for the 5–7-minute slide deck and speaker notes. The GradPath implementation is related in motivation but does **not** reproduce the paper's experimental system.

## AI Assistance Disclosure

ChatGPT was used to help understand requirements, draft and revise Python code, design and review tests, explain technical concepts, debug execution, and prepare documentation and presentation materials. The student ran the project and tests in Google Colab, reviewed outputs, and remains responsible for understanding and explaining all submitted code. No API keys, admissions facts, or research results were created by ChatGPT as substitute for program execution or source verification.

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
