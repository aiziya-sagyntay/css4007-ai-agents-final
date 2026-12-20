# Semester Week 17 Progress Report — Prepared Draft

**Prepared 20 December 2026, before the Week 17 window (21–22 December).** This is a preparation document and **not evidence that Week 17 has already occurred or received credit**. Update it only with real actions and commits from 21–22 December before submitting.

## Completed Work

The source code, evaluation plan, final report draft, research-paper slides, and defense instructions were prepared before Week 17. During the final window, the student will check these artifacts and record only the actual final submission/defense actions carried out.

## Important Commits

The Week 17 commit has not yet been created. After the last push, record the actual hash from `git log -1 --oneline` and submit it with the fork URL. Do not invent or backdate commit metadata.

## Current Functionality

GradPath's prepared final implementation offers four read-only catalog tools, model-selected execution, planning, state, bounded retries and stop conditions, basic prompt-injection filtering, answer verification, and trace export. Offline test evidence is stored under `evidence/`.

## Problems Encountered

Final-window actions are pending: final GitHub sync and human demonstration cannot be honestly documented in advance.

## Solutions

Use `docs/defense-guide.md` for the live demonstration, repeat the test suite in Colab, then commit any actual fixes and report the final SHA. Update this report with exactly what happened.

## What I Learned

The final delivery must separate verified results from planned work and preserve traceable GitHub commit evidence.

## Next Week

This is the final shortened reporting window. After submission, no further development milestones are scheduled by the project specification.


### Catalog enrichment from student planning spreadsheets

Eleven exact program matches were enriched with historical or estimated
financial and admission details from the student's CSV planning sheets.
The tool outputs now expose source row, cycle, and unverified status.
Four unmatched programs remain unknown rather than inheriting incorrect
information from similarly named degree courses. Tests cover provenance,
expired dates, and scholarships. No official live verification was performed.


### Final preparation: enriched catalog API test

On 20 December 2026, before the Week 17 submission
window, GradPath was tested with the real OpenAI API.

The final live test completed in 8 rounds, returned
a substantive comparison of Turin and Milano-Bicocca,
and passed output verification with zero flagged issues.

The catalog includes provenance and academic-cycle
warnings for unverified admissions information.

The final GitHub push and submission must be
recorded separately when completed.
