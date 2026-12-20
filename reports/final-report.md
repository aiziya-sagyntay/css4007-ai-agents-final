# GradPath — Final Project Report (A Level)

## Fork URL and Final Commit Hash

**Fork:** https://github.com/aiziya-sagyntay/css4007-ai-agents-final

**Final commit hash:** To be copied from `git rev-parse HEAD` after the last push; include the exact hash with the fork link in the course submission. The project files in this package were prepared from the Week 15 archive and have **not** been pushed to GitHub by this assistant. The last previously confirmed commit was `18daffc` (Week 15). A final hash embedded before a commit would immediately become stale after saving that commit.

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

The evaluation after Week 16 changes reported **80 passing Python unit tests**, **10 passing instructor JavaScript tests**, and **two passing deterministic offline scenarios**. In this package's offline Python environment, an import-only stub for the missing OpenAI SDK was used; all LLM replies were mocked by the tests. The prior Week 15 real API run was reported from Google Colab as `partial`, 7 rounds, 6 tools, with missing scholarship data and verification passed; the live model result is not directly reproducible from the provided ZIP. See [`evaluation-results.md`](evaluation-results.md).

**Limits:** offline 15-record catalog, no live university verification, many unknown fees/deadlines/scholarship fields; regex-based guardrails and output checks have blind spots and can overflag some benign phrasing. This is an evaluation prototype, not an authoritative admissions adviser.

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
