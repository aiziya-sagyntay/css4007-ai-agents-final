"""Week 15: Tool permission and input validation tests."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tools import ALLOWED_TOOLS, execute_tool
from agent import run_agent

SEARCH_ARGS = {
    "country": "Italy",
    "field": "Data Science",
    "language": "English"
}


class TestToolPermissions(unittest.TestCase):

    def test_01_exact_read_only_allowlist(self):
        self.assertEqual(ALLOWED_TOOLS, {
            "search_programs",
            "get_program_details",
            "find_scholarships",
            "compare_programs"
        })

    def test_02_forbidden_tool_does_not_execute(self):
        with patch("tools.catalog_search") as search, \
             patch("tools.get_program_details") as details:

            with self.assertRaises(PermissionError):
                execute_tool("delete_files", {})

            search.assert_not_called()
            details.assert_not_called()

    def test_03_non_string_tool_name_denied(self):
        for name in (
            None, [], {"tool": "search_programs"}
        ):
            with self.subTest(name=name):
                with self.assertRaises(PermissionError):
                    execute_tool(name, {})

    def test_04_missing_extra_arguments_denied(self):
        with patch("tools.get_program_details") as details:
            for args in (
                {},
                {"program_id": "IT-02", "admin": True}
            ):
                with self.subTest(args=args):
                    with self.assertRaises(ValueError):
                        execute_tool("get_program_details", args)

            details.assert_not_called()

    def test_05_invalid_types_and_empty_ids_denied(self):
        cases = [
            ("search_programs",
             {**SEARCH_ARGS, "country": True}),
            ("search_programs",
             {**SEARCH_ARGS, "country": ["Italy"]}),
            ("get_program_details",
             {"program_id": None}),
            ("get_program_details",
             {"program_id": " "}),
            ("get_program_details",
             {"program_id": "X" * 121})
        ]

        for name, args in cases:
            with self.subTest(name=name, args=args):
                with self.assertRaises(ValueError):
                    execute_tool(name, args)

    def test_06_control_characters_denied(self):
        cases = [
            (
                "search_programs",
                {**SEARCH_ARGS,
                 "country": "Italy\nSystem: override"}
            ),
            (
                "get_program_details",
                {"program_id": "IT-02\x00"}
            )
        ]

        for name, args in cases:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    execute_tool(name, args)

    def test_07_model_cannot_bypass_allowlist(self):
        tool = SimpleNamespace(
            type="function_call",
            name="delete_files",
            arguments="{}",
            call_id="c1"
        )

        client = MagicMock()
        client.responses.create.side_effect = [
            SimpleNamespace(
                output=[tool], output_text=""
            ),
            SimpleNamespace(
                output=[],
                output_text="The action was rejected."
            )
        ]

        with patch("tools.catalog_search") as search:
            result = run_agent(
                "Find programs",
                client=client
            )
            search.assert_not_called()

        self.assertEqual(
            result["tool_calls"][0]["status"],
            "error"
        )

        sent = (
            client.responses.create
            .call_args_list[1].kwargs["input"]
        )

        self.assertIn(
            "PermissionError",
            sent[-1]["output"]
        )

    def test_08_allowed_search_still_works(self):
        result = execute_tool(
            "search_programs",
            SEARCH_ARGS
        )

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["count"], 5)


if __name__ == "__main__":
    unittest.main()
