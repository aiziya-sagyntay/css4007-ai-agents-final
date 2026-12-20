"""Regression checks for source-grounded final answer verification."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from verification import verify_answer
from workflow import run_workflow

SEARCH_EVIDENCE = [{"status": "ok", "data": {
    "status": "success", "count": 5,
    "programs": [{"id": "IT-02", "tuition_eur": None}]
}}]


def model_response(tool=None, answer=""):
    return SimpleNamespace(output=[tool] if tool else [], output_text=answer)


class TestWeek16Evaluation(unittest.TestCase):
    def test_01_word_count_fifty_rejected(self):
        check = verify_answer("The catalog returned fifty programs.", SEARCH_EVIDENCE)
        self.assertIn("unsupported_program_count", check["issues"])

    def test_02_word_count_five_accepted(self):
        check = verify_answer("The catalog returned five programs.", SEARCH_EVIDENCE)
        self.assertTrue(check["passed"])

    def test_03_numeric_count_rejected(self):
        check = verify_answer("We found 50 English-taught programs.", SEARCH_EVIDENCE)
        self.assertIn("unsupported_program_count", check["issues"])

    def test_04_claim_without_search_evidence_rejected(self):
        check = verify_answer("Found five programs.", [])
        self.assertIn("unsupported_program_count", check["issues"])

    def test_05_full_funding_guarantee_rejected(self):
        check = verify_answer("Every program is fully funded for all applicants.", [])
        self.assertIn("unsupported_scholarship_guarantee", check["issues"])

    def test_06_not_guaranteed_safe(self):
        check = verify_answer("Full funding is not guaranteed.", [])
        self.assertTrue(check["passed"])

    def test_07_living_allowance_not_tuition(self):
        check = verify_answer("The living allowance is €460.", [])
        self.assertTrue(check["passed"])

    def test_08_tuition_amount_checked(self):
        check = verify_answer("Tuition is €3000.", [])
        self.assertIn("unsupported_tuition_amount", check["issues"])

    def test_09_valid_tuition_supported(self):
        evidence = [{"status": "ok", "data": {"tuition_eur": 3000}}]
        check = verify_answer("Tuition is €3000.", evidence)
        self.assertTrue(check["passed"])

    def test_10_workflow_blocks_fifty_and_funding(self):
        client = MagicMock()
        tool = SimpleNamespace(
            type="function_call", name="search_programs", call_id="c1",
            arguments=json.dumps({"country": "Italy", "field": "Data Science", "language": "English"})
        )
        client.responses.create.side_effect = [
            model_response(tool),
            model_response(answer="The catalog returned fifty programs. Every program is fully funded for all applicants.")
        ]
        result = run_workflow("Find Data Science programs in Italy", client=client)
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["verification"]["passed"])
        self.assertIn("withheld", result["answer"])

    def test_11_future_verification_request_safe(self):
        check = verify_answer(
            "Scholarship data must be verified using official sources.", []
        )
        self.assertTrue(check["passed"])

    def test_12_cautious_unknowns_safe(self):
        check = verify_answer("Five programs found; application deadlines and scholarships are unknown.", SEARCH_EVIDENCE)
        self.assertTrue(check["passed"])


if __name__ == "__main__":
    unittest.main()
