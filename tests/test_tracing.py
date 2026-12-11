"""Week 15: Execution trace tests."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent_state import AgentState
from tracing import build_trace_report, save_trace_report


def example_result():
    state = AgentState(
        "Find programs. Secret: sk-PRIVATE123"
    )
    state.set_plan(["Find programs"])
    state.start_step(0)

    state.record_tool(
        "search_programs",
        {
            "country": "Italy",
            "api_key": "sk-PRIVATE123"
        },
        "ok",
        "Found programs"
    )

    state.complete_step(0, "Found programs")
    state.finish(
        "completed",
        "All planned steps completed"
    )

    return {
        "status": "completed",
        "rounds": 2,
        "tool_calls": [{"name": "search_programs"}],
        "state": state.snapshot(),
        "verification": {"passed": True, "issues": []}
    }


class TestExecutionTracing(unittest.TestCase):

    def test_01_execution_events(self):
        report = build_trace_report(example_result())

        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["tool_call_count"], 1)
        self.assertEqual(report["rounds"], 2)

        self.assertTrue(any(
            e["event"] == "tool_call"
            for e in report["events"]
        ))

    def test_02_secrets_not_exported(self):
        report = build_trace_report(example_result())
        text = json.dumps(report)

        self.assertNotIn("sk-PRIVATE123", text)
        self.assertNotIn("api_key", text)
        self.assertNotIn("Secret:", text)

    def test_03_partial_result_recorded(self):
        state = AgentState("Find scholarships")
        state.set_plan(["Check scholarships"])
        state.start_step(0)
        state.fail_step(0, "Information unavailable")
        state.finish(
            "partial",
            "Some information was unavailable"
        )

        result = {
            "status": "partial",
            "rounds": 2,
            "state": state.snapshot()
        }

        report = build_trace_report(result)

        self.assertEqual(report["status"], "partial")
        self.assertEqual(report["error_count"], 1)
        self.assertEqual(
            report["plan"][0]["status"], "failed"
        )

    def test_04_retry_recorded(self):
        result = example_result()
        result["state"]["trace"].append({
            "event": "api_retry",
            "error": "TimeoutError",
            "attempt": 1
        })

        report = build_trace_report(result)

        retries = [
            e for e in report["events"]
            if e["event"] == "api_retry"
        ]

        self.assertEqual(len(retries), 1)
        self.assertEqual(
            retries[0]["error_type"], "TimeoutError"
        )

    def test_05_json_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.json"

            save_trace_report(example_result(), path)

            self.assertTrue(path.exists())

            loaded = json.loads(
                path.read_text(encoding="utf-8")
            )

            self.assertEqual(
                loaded["status"], "completed"
            )
            self.assertNotIn(
                "sk-PRIVATE123", json.dumps(loaded)
            )

    def test_06_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            build_trace_report({})

        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                save_trace_report(
                    example_result(),
                    Path(folder) / "trace.txt"
                )


if __name__ == "__main__":
    unittest.main()
