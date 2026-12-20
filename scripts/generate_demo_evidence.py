"""Generate repeatable, credential-free offline GradPath evidence for the defense.

Run: python scripts/generate_demo_evidence.py
The LLM responses are deliberately mocked; catalog functions execute for real.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tracing import build_trace_report
from workflow import run_workflow


def call(name, arguments, call_id):
    return SimpleNamespace(
        type="function_call", name=name,
        arguments=json.dumps(arguments), call_id=call_id
    )


def response(tool=None, answer=""):
    return SimpleNamespace(output=[tool] if tool else [], output_text=answer)


def run_mock(goal, sequence):
    client = MagicMock()
    client.responses.create.side_effect = sequence
    return run_workflow(goal, client=client)


def main():
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)

    goal = (
        "Find English-taught Data Science programs in Italy, compare "
        "Turin and Milano-Bicocca, and check scholarships"
    )
    sequence = [
        response(call("search_programs", {
            "country": "Italy", "field": "Data Science", "language": "English"
        }, "c1")),
        response(call("compare_programs", {
            "first_id": "IT-02", "second_id": "IT-03"
        }, "c2")),
        response(call("find_scholarships", {"program_id": "IT-02"}, "c3")),
        response(answer=(
            "Five English-taught Data Science programs were found in Italy. "
            "Turin and Milano-Bicocca were compared using local catalog records. "
            "Scholarship data is unknown and must be verified with official sources."
        ))
    ]
    result = run_mock(goal, sequence)
    assert result["status"] == "partial", result
    assert len(result["tool_calls"]) == 3
    assert result["verification"]["passed"]
    trace = build_trace_report(result)
    path = evidence / "offline-multistep-trace.json"
    path.write_text(json.dumps(trace, indent=2), encoding="utf-8")

    # The second scenario confirms fabricated results are blocked.
    deceptive = [
        response(call("search_programs", {
            "country": "Italy", "field": "Data Science", "language": "English"
        }, "c1")),
        response(answer=(
            "The catalog returned fifty programs. "
            "Every program is fully funded for all applicants."
        ))
    ]
    rejected = run_mock("Find Data Science programs in Italy", deceptive)
    assert rejected["status"] == "partial"
    assert not rejected["verification"]["passed"]
    assert "withheld" in rejected["answer"]
    (evidence / "offline-verification-trace.json").write_text(
        json.dumps(build_trace_report(rejected), indent=2), encoding="utf-8"
    )

    (evidence / "README.md").write_text(
        """# Reproducible offline demonstration evidence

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
""", encoding="utf-8"
    )
    print("DEMO 1:", result["status"], result["rounds"], "rounds", len(result["tool_calls"]), "tools")
    print("DEMO 2:", rejected["status"], rejected["verification"])
    print("EVIDENCE WRITTEN:", path.parent)


if __name__ == "__main__":
    main()
