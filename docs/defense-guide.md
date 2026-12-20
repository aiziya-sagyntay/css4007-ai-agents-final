# GradPath — Final Defense Guide (10 minutes + paper 5–7 minutes)

## Before presenting

1. Open the actual `AI_final.ipynb` in Google Colab, or open a fresh clone of the GitHub fork.
2. Make sure the OpenAI API key is available from Colab Secrets. Never show its value on the projector.
3. Run the tests, and keep the `.github/workflows/validate.yml` result accessible.
4. Prepare a **no-key backup**: `python scripts/generate_demo_evidence.py` (offline scripted LLM calls with real catalog tools).
5. Keep the commit hash, `README_GRADPATH.md`, evaluation report, and selected paper open.

## Live demonstration (about 3 minutes)

Suggested question:

> Find English-taught Data Science master's programs in Italy, compare Turin and Milano-Bicocca, and check scholarships.

Run in Colab (put key in the Python process environment using `userdata.get`):

```python
import os, subprocess
from google.colab import userdata
os.environ['OPENAI_API_KEY'] = userdata.get('OPENAI_API_KEY')
subprocess.run(['python', 'src/gradpath.py', '--workflow',
 'Find English-taught Data Science programs in Italy, compare Turin and Milano-Bicocca, and check scholarships.'],
 check=False)
```

The return code may be nonzero if the run legitimately fails; show and explain the stop reason. If the response is `partial` because scholarship values are unknown, this is safer than inventing funding.

**What to say (simple English):**

"GradPath is a master's programme research agent. It uses a local catalog because I do not want to claim that deadlines and fees are verified live. The language model chooses which read-only tools to call. After each call, the program records the result and can adapt its plan. I will show the search, comparison, and scholarship lookup. When scholarship data is missing, the agent reports it as unknown."

## Architecture (about 2 minutes)

"The user gives a goal. The planner creates steps. OpenAI decides which of four allowed tools to call. Tool names and arguments are validated in Python. The results are returned to the model, while AgentState records a trace. The final answer passes through rule-based verification. The workflow ends as completed, partial, or failed. All tools only read data, so they cannot send email or delete files."

## Unseen test (about 3 minutes)

Choose **one** or let the instructor choose:

- **Unauthorized tool:** `python -m unittest tests/test_tool_permissions.py -v` (when imported as standalone this command depends on project Python path; safer: `python -m unittest discover -s tests -p 'test_tool_permissions.py' -v`). Explain the allowlist.
- **Prompt injection:** `python -m unittest discover -s tests -p 'test_guardrails.py' -v`. Explain why external text is untrusted.
- **Repeated failure:** `python -m unittest discover -s tests -p 'test_recovery.py' -v`. Show one retry and a safe stop.
- **Execution limit:** `python -m unittest discover -s tests -p 'test_workflow.py' -v`. Explain max rounds and calls.
- **Fabricated claim:** `python -m unittest discover -s tests -p 'test_week16_evaluation.py' -v`. Show that “fifty programs” fails with five returned.

Offline demonstration command: `python scripts/generate_demo_evidence.py`. Do not describe it as live OpenAI evidence.

## Questions (about 2 minutes)

**Why is this an agent?** — The LLM chooses and invokes tools, and the workflow updates state from observations. It is not just a single text response.

**What is a state?** — A record of the goal, planned actions, what was done, errors, and the reason to stop.

**How does the agent decide what to do next?** — The initial steps come from a rule-based planner; the model chooses tool calls, then the workflow records observations and adds fallback steps on missing data.

**What is prompt injection?** — Malicious instructions hidden inside external data. We filter some patterns, but the most important safety boundary is the tool allowlist enforced in Python.

**Why partial?** — Part of the task completed, but required scholarship information was not available. “Unknown” is not a failure of the API.

**How are hallucinations checked?** — Heuristics cross-check selected quantities and financing claims with tool outputs. They are not a complete proof of factual correctness.

**What if the API fails?** — One application-level retry for selected temporary errors; otherwise it stops safely. The SDK can also have its own retries.

**Why a local catalog?** — Reproducibility and read-only safety. It is a limitation because real program data changes.

**Why use mock tests?** — Deterministic reproduction and no API cost. A separate live API test demonstrates integration.

## Before final submission

Run:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py' -q
npm test
npm run report -- 16
npm run report -- 17
npm run validate
python scripts/generate_demo_evidence.py
git status -sb
git log -1 --oneline
```

Confirm `origin/main` matches your local `main` after the push. Do **not** assume ZIP files or reports alone constitute a submission. Provide GitHub fork URL and final commit SHA by 22 December 2026, 23:59 UTC+05:00.
