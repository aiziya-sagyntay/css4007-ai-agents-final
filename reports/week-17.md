# Semester Week 17 Progress Report

## Completed Work

On 2026-12-21, applied the final review fixes and executed the checks below in Colab.
Corrected comparison-only answer verification, included document-date source text in
comparison results, added eight regression tests and regenerated offline evidence.
Updated the final documentation with the actual observed test counts.

## Important Commits

Reviewed baseline: `cdd1c9bcd156b98904db0955b17967a4c4db18c4`.
The corrective commit and push are separate subsequent actions. Record the actual
final SHA from the Git output when those actions have succeeded; no new SHA is
claimed in this report before that happens.

## Current Functionality

Four LLM-callable read-only tools, rule-based planning and adaptation, execution
state, bounded retries, permission checks, verification, and structural traces.
132 Python tests and 10 Node.js tests passed in this run.
Three offline scenarios were checked: completed, missing-data partial, and rejected-answer partial.

## Problems Encountered

Comparison tool outputs used a column-oriented format that the fee verifier did not
read correctly. The original offline demo expected missing Turin scholarships even
after those records were added to the catalog.

## Solutions

Normalized comparison evidence inside verification without mutating original tool
results. Preserved document-date source text. Separated successful, missing-data and
fabricated-answer demo cases and tested them against the current catalog.

## What I Learned

A passing test suite can miss another valid tool-call path. Regression tests must
cover both full-program records and comparison-only evidence. Demo assertions must
remain consistent with the dataset.

## Next Week

This is the final submission window. Review and commit the corrections, push them,
submit the actual final SHA and fork URL, and demonstrate the final project and paper.
A new live demonstration and submission are pending; they are not claimed as done here.

## Earlier preparation

The previous preparation document was written on 20 December 2026, before Week 17.
It recorded the enriched-catalog live run of 8 rounds with partial status and passed
verification. That historical preparation alone does not establish Week 17 activity.
Active weeks and grading remain subject to instructor verification.
