
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gradpath import ask_gradpath


class TestGradPath(unittest.TestCase):

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("gradpath.OpenAI")
    def test_valid_query(self, mock_openai):
        mock_client = mock_openai.return_value
        mock_client.responses.create.return_value.output_text = (
            "Check official admission requirements."
        )

        result = ask_gradpath(
            "What documents do I need?"
        )

        self.assertIn("admission", result)
        mock_client.responses.create.assert_called_once()

    def test_empty_query(self):
        with self.assertRaises(ValueError):
            ask_gradpath("   ")

    def test_long_query(self):
        with self.assertRaises(ValueError):
            ask_gradpath("A" * 3001)

    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    def test_missing_api_key(self):
        with self.assertRaises(RuntimeError):
            ask_gradpath("Find scholarships")

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("gradpath.OpenAI")
    def test_empty_model_response(self, mock_openai):
        mock_client = mock_openai.return_value
        mock_client.responses.create.return_value.output_text = ""

        with self.assertRaises(RuntimeError):
            ask_gradpath("Find scholarships")


if __name__ == "__main__":
    unittest.main()
