# Reproducible offline demonstration evidence

These JSON files were generated using `python scripts/generate_demo_evidence.py`.
They use **mock LLM responses** and the real read-only local catalog.
They do not represent live OpenAI API results or website verification.

- `offline-multistep-trace.json`: 4 model rounds, 3 catalog tool calls,
  a missing-scholarship result, safe plan revision, and `partial` completion.
- `offline-verification-trace.json`: a fabricated 50-program count and
  guaranteed full funding are detected; the response is withheld.

The trace exports intentionally omit user queries, raw source contents,
credentials, and the model's private reasoning. The project also completed
an earlier *live* API run in Colab (7 rounds, 6 calls, `partial`); that live
execution must be re-run by the student for independent verification.
