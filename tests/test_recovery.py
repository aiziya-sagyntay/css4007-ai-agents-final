"""Week 15: Failure recovery tests."""

import sys
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from workflow import run_workflow


def response(tool=None, answer=""):
    return SimpleNamespace(
        output=[tool] if tool else [],
        output_text=answer
    )


def tool_call(name, args, call_id):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=json.dumps(args),
        call_id=call_id
    )


SEARCH = {
    "country": "Italy",
    "field": "Data Science",
    "language": "English"
}


class TestFailureRecovery(unittest.TestCase):

    def test_01_temporary_timeout_recovers(self):
        client = MagicMock()
        client.responses.create.side_effect = [
            TimeoutError("Temporary failure"),
            response(tool_call(
                "search_programs", SEARCH, "c1"
            )),
            response(answer="Five programs found.")
        ]

        result = run_workflow(
            "Find Data Science programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(
            client.responses.create.call_count, 3
        )
        self.assertEqual(result["rounds"], 2)
        self.assertTrue(any(
            event["event"] == "api_retry"
            for event in result["state"]["trace"]
        ))

    def test_02_repeated_timeouts_stop(self):
        client = MagicMock()
        client.responses.create.side_effect = [
            TimeoutError("Temporary failure"),
            TimeoutError("Still unavailable")
        ]

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "failed")
        self.assertEqual(
            client.responses.create.call_count, 2
        )
        self.assertIn(
            "TimeoutError",
            result["state"]["stop_reason"]
        )

    def test_03_permanent_error_not_retried(self):
        client = MagicMock()
        client.responses.create.side_effect = ValueError(
            "Invalid request"
        )

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "failed")
        self.assertEqual(
            client.responses.create.call_count, 1
        )
        self.assertFalse(any(
            event["event"] == "api_retry"
            for event in result["state"]["trace"]
        ))

    def test_04_forbidden_tool_not_retried(self):
        client = MagicMock()
        client.responses.create.side_effect = [
            response(tool_call(
                "delete_files", {}, "c1"
            )),
            response(
                answer="The forbidden action was rejected."
            )
        ]

        result = run_workflow(
            "Find programs in Italy",
            client=client
        )

        self.assertEqual(result["status"], "partial")
        self.assertEqual(
            client.responses.create.call_count, 2
        )
        self.assertEqual(
            result["tool_calls"][0]["status"],
            "error"
        )
        self.assertFalse(any(
            event["event"] == "api_retry"
            for event in result["state"]["trace"]
        ))


if __name__ == "__main__":
    unittest.main()
