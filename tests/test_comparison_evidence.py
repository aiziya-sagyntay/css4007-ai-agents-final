"""Regressions for comparison-only evidence and the final offline demos."""
import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tools import execute_tool
from verification import verify_answer
from workflow import run_workflow


class ComparisonEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.evidence = [{"status": "ok", "data": execute_tool(
            "compare_programs", {"first_id": "IT-02", "second_id": "IT-03"},
        )}]

    def test_01_recorded_tuition_from_comparison_is_accepted(self):
        answer = "Turin tuition is EUR 2,800 per year; Bicocca tuition is EUR 506 per year."
        self.assertEqual(verify_answer(answer, self.evidence), {"passed": True, "issues": []})

    def test_02_unrecorded_tuition_is_rejected(self):
        verdict = verify_answer("Turin tuition is EUR 9,999 per year.", self.evidence)
        self.assertIn("unsupported_tuition_amount", verdict["issues"])

    def test_03_recorded_document_dates_are_accepted(self):
        answer = "Document submission deadlines: certificate by 5 February 2027; degree by 31 October 2027."
        self.assertTrue(verify_answer(answer, self.evidence)["passed"])

    def test_04_wrong_document_date_is_rejected(self):
        verdict = verify_answer("Document deadline: 6 February 2027.", self.evidence)
        self.assertIn("unsupported_document_deadline", verdict["issues"])

    def test_05_verification_does_not_mutate_tool_results(self):
        original = copy.deepcopy(self.evidence)
        verify_answer("Tuition is EUR 506 per year.", self.evidence)
        self.assertEqual(self.evidence, original)

    def workflow(self, answer):
        client = MagicMock()
        tool = SimpleNamespace(
            type="function_call", name="compare_programs", call_id="c1",
            arguments=json.dumps({"first_id": "IT-02", "second_id": "IT-03"}),
        )
        client.responses.create.side_effect = [
            SimpleNamespace(output=[tool], output_text=""),
            SimpleNamespace(output=[], output_text=answer),
        ]
        return run_workflow("Compare Turin and Milano-Bicocca tuition", client=client)

    def test_06_workflow_returns_supported_comparison_answer(self):
        answer = "Turin tuition is EUR 2,800 per year; Bicocca tuition is EUR 506 per year."
        result = self.workflow(answer)
        self.assertTrue(result["verification"]["passed"])
        self.assertEqual(result["answer"], answer)

    def test_07_workflow_still_withholds_wrong_tuition(self):
        result = self.workflow("Turin tuition is EUR 9,999 per year.")
        self.assertFalse(result["verification"]["passed"])
        self.assertIn("withheld", result["answer"])

    def test_08_offline_scenarios_match_current_catalog(self):
        spec = importlib.util.spec_from_file_location(
            "gradpath_demo_regression", ROOT / "scripts/generate_demo_evidence.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        results = module.run_scenarios()
        self.assertEqual({k: v["status"] for k, v in results.items()}, {
            "completed": "completed", "missing": "partial", "rejected": "partial",
        })
        self.assertTrue(any(
            e["event"] == "plan_revised"
            for e in results["missing"]["state"]["trace"]
        ))


if __name__ == "__main__":
    unittest.main()
