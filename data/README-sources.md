# Source and freshness notes

Eleven GradPath records match an exact university AND program in user-provided
CSV research spreadsheets. The source spreadsheet filename and row index are
stored in each enriched record's `source_info` object.

These spreadsheets are research notes, not a verified official source.
Individual lines may be historic, forecasts, or refer to different academic
years. The `source_checked_on` field remains `null`.

**Examples of time-sensitive notes:**
- Turin (IT-02): 29 Jan 2026 deadline is expired, not 2027/28.
- Milano-Bicocca (IT-03): 22 Dec 2026 admissions first-round date,
  but the €506 fees and €10,000 BISP scholarship are from 2026/27 notes.
- Pisa (IT-05) and Naples (IT-06): 2027 deadlines are specifically
  described as forecasts rather than published official dates.

No personal comments, admissions-application details, or complete CSV files
were copied into the repository. Program-specific excerpts alone were stored.

Unmatched catalog records DE-02, DE-03, DE-04, FR-01 were left unchanged.
Check current official university program and scholarship pages before
submitting applications or advising students.
