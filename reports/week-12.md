# Semester Week 12 Progress Report

## Completed Work

This week, I extended GradPath with core functionality for master's degree and scholarship research.

- Created a structured catalog of 15 master's programs.
- Included 8 programs from Italy, 6 from Germany, and 1 from France.
- Stored program names, universities, countries, fields, teaching languages, and source URLs.
- Added `src/catalog.py` with functions for loading, searching, and retrieving program information.
- Implemented input data validation and duplicate ID detection.
- Added program search by country, field, and teaching language.
- Implemented scholarship information retrieval with an unknown status for missing data.
- Integrated catalog functionality into the GradPath command-line application.
- Created 13 additional automated tests.
- Updated `README_GRADPATH.md` with new instructions and examples.

## Important Commits

- `7f983541713927ada818aa25a6c931c12ae7f6ca` - Implemented the program catalog,
  search functions, validation, 13 additional tests,
  and updated documentation.

## Current Functionality

GradPath now supports two main modes:

1. LLM-based assistance through the OpenAI Responses API.
2. Local university program search using structured data.

The application can:
- Search programs by country, field, and language.
- Retrieve program details using a program ID.
- Return recorded scholarship information.
- Identify missing scholarship information.
- Reject invalid catalog records.
- Return structured JSON results.

The catalog currently contains 15 programs.

Three command-line integration checks passed successfully.

All 18 Python tests passed, including five tests from Week 11 and 13 new tests from Week 12.

All 10 instructor starter tests passed.

The proposal validation also completed successfully.

The current version uses direct function calls. Autonomous planning and LLM tool calling have not yet been implemented.

## Problems Encountered

Some university information, including deadlines, tuition fees, scholarship amounts, and admission requirements, was not available in the current catalog.

The initial command-line integration check did not display the subprocess output clearly in Google Colab.

It was also necessary to ensure that new catalog functionality did not break the existing LLM application.

## Solutions

Unknown information was stored as null instead of creating unsupported values.

The integration checks were repeated using captured subprocess output and explicit exit-code verification.

I added automated catalog tests and ran regression tests to verify that the existing application still worked.

The catalog includes source URLs, but the accuracy and current status of individual program details still require further verification.

## What I Learned

I learned how to:
- Organize university information in JSON format.
- Build reusable Python functions for data searching.
- Validate structured records.
- Handle missing information without inventing results.
- Write unit tests using unittest.
- Integrate separate Python modules into one application.
- Perform regression testing after modifying existing code.

## Next Week

In Week 13, I plan to:
- Introduce LLM tool calling.
- Convert catalog functions into agent tools.
- Allow the LLM to select appropriate tools automatically.
- Validate tool arguments and results.
- Handle unknown information and invalid tool requests.
- Add automated tool-calling tests.
- Continue verifying university program sources.
