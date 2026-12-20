"""Reproduce three offline workflows using mocked LLM replies and real tools."""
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
        arguments=json.dumps(arguments), call_id=call_id,
    )


def response(tool=None, answer=""):
    return SimpleNamespace(output=[tool] if tool else [], output_text=answer)


def run_mock(goal, sequence):
    client = MagicMock()
    client.responses.create.side_effect = sequence
    return run_workflow(goal, client=client)


def run_scenarios():
    """Return success, missing-data and rejected-answer runs without writing files."""
    completed = run_mock(
        "Find Data Science programs in Italy, compare Turin and Milano-Bicocca, "
        "and check scholarships for both programs",
        [
            response(call("search_programs", {
                "country": "Italy", "field": "Data Science", "language": "English",
            }, "c1")),
            response(call("compare_programs", {
                "first_id": "IT-02", "second_id": "IT-03",
            }, "c2")),
            response(call("find_scholarships", {"program_id": "IT-02"}, "c3")),
            response(call("find_scholarships", {"program_id": "IT-03"}, "c4")),
            response(answer=(
                "The catalog search and comparison are complete. "
                "Turin tuition is recorded as EUR 2,800 per year, and "
                "Milano-Bicocca tuition as EUR 506 per year. "
                "Turin lists Talents 4 UniTo and MAECI; Milano-Bicocca lists "
                "BISP and DSU. These are unverified spreadsheet records. "
                "Bicocca fees refer to 2026/27; Turin's fee cycle is unspecified. "
                "Current fees and scholarship eligibility must be checked. "
                "No scholarship award is guaranteed."
            )),
        ],
    )
    assert completed["status"] == "completed", completed
    assert completed["verification"]["passed"], completed
    assert len(completed["tool_calls"]) == 4

    missing = run_mock(
        "Find Data Science programs in Germany, get details for DE-02, "
        "and check its scholarship information",
        [
            response(call("search_programs", {
                "country": "Germany", "field": "Data Science", "language": "English",
            }, "m1")),
            response(call("get_program_details", {"program_id": "DE-02"}, "m2")),
            response(call("find_scholarships", {"program_id": "DE-02"}, "m3")),
            response(answer=(
                "FAU Data Science (DE-02) is in the local catalog. "
                "Its scholarship information is unknown. "
                "Please verify current information using official sources."
            )),
        ],
    )
    assert missing["status"] == "partial", missing
    assert missing["verification"]["passed"], missing
    assert any(e["event"] == "plan_revised" for e in missing["state"]["trace"])

    rejected = run_mock(
        "Find Data Science programs in Italy",
        [
            response(call("search_programs", {
                "country": "Italy", "field": "Data Science", "language": "English",
            }, "r1")),
            response(answer=(
                "The catalog returned fifty programs. "
                "Every program is fully funded for all applicants."
            )),
        ],
    )
    assert rejected["status"] == "partial", rejected
    assert not rejected["verification"]["passed"], rejected
    assert "withheld" in rejected["answer"]
    assert set(rejected["verification"]["issues"]) == {
        "unsupported_program_count", "unsupported_scholarship_guarantee",
    }
    return {"completed": completed, "missing": missing, "rejected": rejected}


def main():
    scenarios = run_scenarios()
    evidence = ROOT / "evidence"
    evidence.mkdir(exist_ok=True)
    filenames = {
        "completed": "offline-multistep-trace.json",
        "missing": "offline-missing-data-trace.json",
        "rejected": "offline-verification-trace.json",
    }
    for name, result in scenarios.items():
        (evidence / filenames[name]).write_text(
            json.dumps(build_trace_report(result), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(
            name.upper() + ":", result["status"], result["rounds"], "rounds,",
            len(result["tool_calls"]), "tools, verification:", result["verification"],
        )
    (evidence / "README.md").write_text(
        """# Reproducible offline demonstration evidence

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
""", encoding="utf-8",
    )
    print("OFFLINE DEMOS: PASS")


if __name__ == "__main__":
    main()
