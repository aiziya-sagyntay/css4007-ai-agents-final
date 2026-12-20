# Reproducible offline demonstration evidence

Generate these files with `python scripts/generate_demo_evidence.py`.
LLM replies are mocked; the read-only catalog tools run for real.
These runs do not call the OpenAI API or check university websites.

- `offline-multistep-trace.json`: completed search, comparison and scholarship
  retrieval for Turin and Milano-Bicocca; 5 rounds, 4 tool calls.
- `offline-missing-data-trace.json`: scholarship data is missing for FAU Data
  Science (DE-02); 4 rounds, 3 tool calls, observed plan revision, partial status.
- `offline-verification-trace.json`: invented program count and universal
  funding claim rejected; 2 rounds, 1 tool call, answer withheld.

The traces contain structural metadata rather than raw goals or tool contents.
For the separately documented live API run see
`live-catalog-test-2026-12-20.md`. Offline success does not prove live success.
