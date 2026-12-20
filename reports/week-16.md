# Semester Week 16 Progress Report

## Completed Work

During Week 16 (14–20 December 2026), I reviewed the Week 15 agent against A-level requirements and improved answer verification. I added number-word counting, broader full-funding guarantee detection, and contextual handling of tuition figures. I also refined website-verification wording so the assistant can suggest checking a source without falsely claiming it already did so. I added twelve regression tests in `tests/test_week16_evaluation.py`, extended GitHub Actions to run Python tests, and prepared reproducible offline demonstration traces, an evaluation report, and the paper presentation.

## Important Commits

The Week 16 changes are prepared in a working copy. **The Week 16 implementation commit hash must be recorded after the changes are committed and pushed to the fork.** A local ZIP is not Git commit evidence. The latest independently reported Week 15 commit before these changes is `18daffc`.

## Current Functionality

GradPath is an A-level prototype with a four-tool read-only allowlist, automatic LLM tool selection, multi-step planning, stateful trace recording, safe stopping, selected prompt-injection filtering, bounded API retries, and rule-based answer verification. New verification rules flag unsupported numbers and universal full-funding promises, while allowing ordinary living-allowance statements.

## Problems Encountered

The original verifier missed number words (such as `fifty`), did not recognize some unsupported financing guarantees, and incorrectly interpreted all euro amounts as tuition. It also treated suggestions to check official websites as claims that a website check had already occurred. GitHub Actions did not independently execute Python tests.

## Solutions

I added targeted rules and tests rather than rewriting the agent. This reduced the risk of breaking the previous 68 Python tests. I also updated GitHub Actions and created a mocked, repeatable evidence generator that does not need an API key.

## Evaluation and Evidence

- **80/80 Python tests passed** in an offline test environment with a temporary import-only stub for the unavailable OpenAI SDK; no live model call was made in this environment.
- **10/10 instructor Node.js tests passed**.
- Offline Scenario A: 4 rounds, 3 real local catalog tool calls; result `partial` because scholarships are unknown.
- Offline Scenario B: deliberately fabricated program count and universal funding promise were blocked.
- Full test breakdown and limitations: [`reports/evaluation-results.md`](evaluation-results.md).
- Sanitized trace files: [`evidence/`](../evidence/).

## What I Learned

I learned that high test counts alone are not enough: assertions must reflect the user-facing failure modes. Verifiers need to balance missed unsupported claims (false negatives) with blocking valid cautious answers (false positives). I also learned the importance of separating mocked offline evidence from real API results and keeping verification independently reproducible in CI.

## Next Week

Week 17 (21–22 December): verify the GitHub branch after pushing Week 16 changes, run a final test suite, record the actual final commit hash for submission, demonstrate GradPath live, explain a new guardrail challenge, present the selected paper, and complete the final submission and defense.
