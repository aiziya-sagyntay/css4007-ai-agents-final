"""Week 14 tests for autonomous GradPath workflow."""

import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from workflow import run_workflow


def call(name, arguments, call_id):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=json.dumps(arguments),
        call_id=call_id
    )


def response(tool=None, answer=""):
    return SimpleNamespace(
        output=[tool] if tool else [],
        output_text=answer
    )


def client_with(*responses):
    client = MagicMock()
    client.responses.create.side_effect = list(responses)
    return client


SEARCH = {
    "country": "Italy",
    "field": "Data Science",
    "language": "English"
}


class TestWorkflow(unittest.TestCase):

    def test_01_successful_workflow(self):
        client = client_with(
            response(call("search_programs", SEARCH, "c1")),
            response(answer="Five programs found.")
        )

        result = run_workflow(
            "Find Data Science programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["rounds"], 2)
        self.assertEqual(len(result["tool_calls"]), 1)
        self.assertEqual(
            result["state"]["stop_reason"],
            "All planned steps completed"
        )

    def test_02_missing_scholarships(self):
        client = client_with(
            response(call("search_programs", SEARCH, "c1")),
            response(call(
                "find_scholarships",
                {"program_id": "IT-02"}, "c2"
            )),
            response(answer=(
                "Scholarship information is unknown. "
                "Please verify official university sources."
            ))
        )

        result = run_workflow(
            "Find programs and check scholarships",
            client=client
        )

        self.assertEqual(result["status"], "partial")
        self.assertTrue(any(
            e["event"] == "plan_revised"
            for e in result["state"]["trace"]
        ))

    def test_03_skipped_planned_tool(self):
        client = client_with(
            response(answer="Here is a general response.")
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "partial")
        self.assertTrue(any(
            s["status"] == "failed"
            for s in result["state"]["plan"]
        ))

    def test_04_unauthorized_tool(self):
        client = client_with(
            response(call("delete_files", {}, "c1")),
            response(answer="That action was not executed.")
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "partial")
        self.assertTrue(any(
            e["event"] == "tool_call"
            and e["outcome"] == "missing_or_error"
            for e in result["state"]["trace"]
        ))

    def test_05_repeated_failures_stop(self):
        client = client_with(
            response(call("delete_files", {}, "c1")),
            response(call("delete_files", {}, "c2"))
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "failed")
        self.assertIn(
            "RuntimeError",
            result["state"]["stop_reason"]
        )

    def test_06_round_limit(self):
        client = client_with(
            response(call("search_programs", SEARCH, "c1"))
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client,
            max_rounds=1
        )

        self.assertEqual(result["status"], "failed")
        self.assertIsNotNone(
            result["state"]["stop_reason"]
        )

    def test_07_tool_call_limit(self):
        client = client_with(
            response(call("search_programs", SEARCH, "c1")),
            response(call(
                "get_program_details",
                {"program_id": "IT-02"}, "c2"
            ))
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client,
            max_tool_calls=1
        )

        self.assertEqual(result["status"], "failed")
        self.assertEqual(len(result["tool_calls"]), 1)

    def test_08_api_exception(self):
        client = MagicMock()
        client.responses.create.side_effect = RuntimeError(
            "Service unavailable"
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "failed")
        self.assertTrue(result["state"]["errors"])


if __name__ == "__main__":
    unittest.main()
