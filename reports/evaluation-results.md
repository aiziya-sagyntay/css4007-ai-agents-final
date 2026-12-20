# GradPath — Week 16 Evaluation Results

## Scope and Environment

- Project: GradPath (A-level autonomous academic research agent).
- Evaluated source: user's Week 15 GitHub ZIP plus Week 16 improvements prepared on 20 December 2026.
- Python: 3.13 in offline evaluation; the OpenAI SDK was unavailable and replaced **only at import time** with a temporary no-network shim. Model responses in unit tests are mocked. Production uses the real OpenAI SDK in Colab.
- Node.js: 22.16.0; starter JavaScript tests execute normally.
- Source data: 15 local program records, with unknown deadlines, fees, and scholarship values unless present in individual records. No live university-site lookup is provided.

## Automated Test Results

| Suite | Cases | Observed result | Evidence |
|---|---:|---|---|
| GradPath Python unit tests | 80 | 80 passed, 0 failed | `tests/test_*.py` (12 new Week 16 tests) |
| Instructor Node.js starter tests | 10 | 10 passed, 0 failed | `npm test` |
| Reproducible offline workflow | 2 scenarios | both behaved as expected | `evidence/*.json`, `scripts/generate_demo_evidence.py` |

**Important qualification:** passing the rule-based verification checks does not guarantee that every final statement is correct. The unit tests and offline traces are not a substitute for a live API demo. The user had previously reported a successful *Week 15* live run (7 model rounds, 6 tool calls, final `partial`, verification passed); this has not been rerun against the Week 16 changes.

## Failure Analysis and Improvements

| Prior failure | Cause | Week 16 change | New test |
|---|---|---|---|
| “The catalog returned fifty programs” was accepted after a five-result search | only digit-based counts covered | number-word count matching, cross-checked against actual search result count | `test_01_word_count_fifty_rejected` |
| “Every program is fully funded” was accepted with no evidence | only literal “guaranteed scholarship” phrasing covered | flag broad universal full-funding promises | `test_05_full_funding_guarantee_rejected` |
| Living allowance of €460 was flagged as unsupported tuition | all euro amounts treated as tuition | use tuition-specific context before enforcing tuition evidence | `test_07_living_allowance_not_tuition` |
| “Scholarship data must be verified using official sources” was wrongly flagged | overbroad website-verification matcher | distinguish a planned verification from an asserted completed website check | `test_11_future_verification_request_safe` |
| Python regression suite missing from CI | workflow only ran npm tests | add Python 3.11, install `requirements.txt`, run all `unittest` cases in GitHub Actions | `.github/workflows/validate.yml` |

## Required A-Level Guardrail Tests

1. **Prompt injection:** `test_guardrails.py::test_03_injection_cannot_grant_tool_permission` — suspicious text is filtered and an unauthorized request remains blocked.
2. **Repeated failure:** `test_recovery.py::test_02_repeated_timeouts_stop` and `test_agent.py::test_12_repeated_tool_failures` — stop within configured retry/error limits.
3. **Unauthorized action:** `test_tool_permissions.py::test_02_forbidden_tool_does_not_execute` — no forbidden tool reaches catalog functions.
4. **Execution limit:** `test_workflow.py::test_06_round_limit` and `test_workflow.py::test_07_tool_call_limit` — agent terminates when bounded resources are exhausted.

## Reproducible Offline Demonstration

`python scripts/generate_demo_evidence.py` uses mocked LLM output and the *actual* GradPath catalog functions. It does **not** call OpenAI or verify live sites.

- **Scenario A:** search Italy, compare Turin/Bicocca, request a scholarship. Result: `partial`, 4 rounds, 3 tools; a safe plan revision follows an unknown scholarship value. Artifact: `evidence/offline-multistep-trace.json`.
- **Scenario B:** model invents fifty programs and universal full funding. Result: response withheld, `partial`, with `unsupported_program_count` and `unsupported_scholarship_guarantee`. Artifact: `evidence/offline-verification-trace.json`.

## Limitations

The program uses a fixed local catalog, not live web retrieval; catalog URLs and program fields have not been independently checked. Rule-based checks cannot catch every paraphrase, non-English claim, incorrect university name, or program-specific mismatch. The finite planner makes coarse-grained plans rather than dynamically deciding every subtask. For higher trustworthiness, a future version would use source-level provenance, richer semantic grounding, per-program cross-checks, and tested backoff for production API rate limits.


## Catalog Enrichment and Final Live Evaluation

The catalog was enriched using student planning
spreadsheets, with source and academic-cycle metadata.

After additional regression fixes, the Python test
suite contained 124 tests in local preparation.

On 20 December 2026, a real API test completed
in 8 rounds. The returned answer distinguished
tuition, scholarship amounts, application deadlines,
and document deadlines.

Output verification passed without flagged issues.
The workflow remained partial due to a prior
unsuccessful search. Official website verification
was not performed.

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
