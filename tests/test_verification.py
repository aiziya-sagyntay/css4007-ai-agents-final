"""Week 15: Output verification tests."""

import sys
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from verification import verify_answer
from workflow import run_workflow


def response(call=None, answer=""):
    return SimpleNamespace(
        output=[call] if call else [],
        output_text=answer
    )


def fake_search():
    return SimpleNamespace(
        type="function_call",
        name="search_programs",
        arguments=json.dumps({
            "country": "Italy",
            "field": "Data Science",
            "language": "English"
        }),
        call_id="c1"
    )


class TestOutputVerification(unittest.TestCase):

    def test_01_fake_website_verification(self):
        check = verify_answer(
            "I verified these on official websites.", []
        )
        self.assertFalse(check["passed"])

    def test_02_guaranteed_scholarship(self):
        check = verify_answer(
            "All programs guarantee scholarships.", []
        )
        self.assertFalse(check["passed"])

    def test_03_unsupported_tuition(self):
        check = verify_answer("Tuition is €3000.", [])
        self.assertIn(
            "unsupported_tuition_amount", check["issues"]
        )

    def test_04_unsupported_deadline(self):
        check = verify_answer(
            "Application deadline: 2027-05-12.", []
        )
        self.assertFalse(check["passed"])

    def test_05_supported_tuition(self):
        evidence = [{
            "status": "ok",
            "data": {"tuition_eur": 3000}
        }]
        check = verify_answer(
            "Tuition is €3000.", evidence
        )
        self.assertTrue(check["passed"])

    def test_06_cautious_answer(self):
        check = verify_answer(
            "Scholarships are not guaranteed and "
            "the websites were not verified.",
            []
        )
        self.assertTrue(check["passed"])

    def test_07_workflow_blocks_false_claim(self):
        client = MagicMock()
        client.responses.create.side_effect = [
            response(fake_search()),
            response(
                answer=(
                    "I verified 50 programs on official websites. "
                    "All programs guarantee scholarships. "
                    "Tuition is €3000."
                )
            )
        ]

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "partial")
        self.assertFalse(
            result["verification"]["passed"]
        )
        self.assertNotIn(
            "guarantee scholarships",
            result["answer"]
        )

    def test_08_workflow_accepts_safe_answer(self):
        client = MagicMock()
        client.responses.create.side_effect = [
            response(fake_search()),
            response(
                answer=(
                    "Five Data Science programs found. "
                    "Tuition is unknown."
                )
            )
        ]

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "completed")
        self.assertTrue(
            result["verification"]["passed"]
        )


if __name__ == "__main__":
    unittest.main()
