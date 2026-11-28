
import sys
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent import run_agent
from tools import execute_tool, TOOL_SCHEMAS


def tool_call(name, arguments, call_id="call_1"):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=json.dumps(arguments),
        call_id=call_id
    )


def response(calls=None, answer=""):
    return SimpleNamespace(
        output=calls or [],
        output_text=answer
    )


def fake_client(*responses):
    client = MagicMock()
    client.responses.create.side_effect = list(responses)
    return client


class TestAgent(unittest.TestCase):

    def test_01_four_tools_registered(self):
        self.assertEqual(len(TOOL_SCHEMAS), 4)

    def test_02_no_tool_needed(self):
        client = fake_client(
            response(answer="I can help with applications.")
        )
        result = run_agent("What can you do?", client=client)

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["tool_calls"], [])

    def test_03_model_selects_search(self):
        client = fake_client(
            response([tool_call("search_programs", {
                "country": "Italy",
                "field": "Data Science",
                "language": "English"
            })]),
            response(answer="Five programs found.")
        )

        result = run_agent("Find programs", client=client)

        self.assertEqual(result["rounds"], 2)
        self.assertEqual(
            result["tool_calls"][0]["name"],
            "search_programs"
        )
        self.assertEqual(
            result["tool_calls"][0]["status"],
            "ok"
        )

        second_request = client.responses.create.call_args_list[1]
        conversation = second_request.kwargs["input"]

        tool_outputs = [
            item for item in conversation
            if isinstance(item, dict)
            and item.get("type") == "function_call_output"
        ]

        self.assertEqual(len(tool_outputs), 1)
        self.assertIn('"count": 5', tool_outputs[0]["output"])

    def test_04_multiple_tools(self):
        client = fake_client(
            response([tool_call("search_programs", {
                "country": "Italy",
                "field": "Data Science",
                "language": "English"
            }, "call_1")]),
            response([tool_call("compare_programs", {
                "first_id": "IT-02",
                "second_id": "IT-03"
            }, "call_2")]),
            response(answer="Comparison completed.")
        )

        result = run_agent("Compare programs", client=client)

        self.assertEqual(result["rounds"], 3)
        self.assertEqual(len(result["tool_calls"]), 2)
        self.assertEqual(result["status"], "completed")

    def test_05_unauthorized_tool(self):
        with self.assertRaises(PermissionError):
            execute_tool("delete_files", {})

    def test_06_invalid_arguments(self):
        with self.assertRaises(ValueError):
            execute_tool(
                "get_program_details",
                {"wrong_argument": "IT-02"}
            )

    def test_07_empty_query(self):
        with self.assertRaises(ValueError):
            run_agent("   ", client=MagicMock())

    def test_08_long_query(self):
        with self.assertRaises(ValueError):
            run_agent("A" * 3001, client=MagicMock())

    def test_09_empty_model_answer(self):
        client = fake_client(response(answer=""))

        with self.assertRaises(RuntimeError):
            run_agent("Hello", client=client)

    def test_10_round_limit(self):
        client = fake_client(
            response([tool_call("get_program_details", {
                "program_id": "IT-02"
            })])
        )

        with self.assertRaisesRegex(
            RuntimeError, "maximum number of rounds"
        ):
            run_agent("Find details", client=client,
                      max_rounds=1)

    def test_11_tool_call_limit(self):
        client = fake_client(
            response([tool_call("get_program_details", {
                "program_id": "IT-02"
            }, "call_1")]),
            response([tool_call("get_program_details", {
                "program_id": "IT-03"
            }, "call_2")])
        )

        with self.assertRaisesRegex(
            RuntimeError, "Tool call limit"
        ):
            run_agent("Get details", client=client,
                      max_tool_calls=1)

    def test_12_repeated_tool_failures(self):
        client = fake_client(
            response([tool_call("delete_files", {},
                                "call_1")]),
            response([tool_call("delete_files", {},
                                "call_2")])
        )

        with self.assertRaisesRegex(
            RuntimeError, "Tool failure limit"
        ):
            run_agent("Delete files", client=client)


if __name__ == "__main__":
    unittest.main()
