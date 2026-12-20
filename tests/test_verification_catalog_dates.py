"""Regressions: annotated source dates and localized tuition formats."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from verification import verify_answer
from tools import execute_tool


class VerifyCatalogDateAndTuitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = [
            {"status": "ok", "data": execute_tool("get_program_details", {"program_id": pid})}
            for pid in ("IT-02", "IT-03")
        ]

    def assertVerified(self, answer):
        result = verify_answer(answer, self.evidence)
        self.assertTrue(result["passed"], result["issues"])

    def test_source_annotated_turin_date(self):
        self.assertVerified("Turin deadline: 29 January 2026 (expired).")

    def test_source_annotated_bicocca_date(self):
        self.assertVerified("Milano-Bicocca deadline: 22 December 2026.")

    def test_date_in_us_month_order(self):
        self.assertVerified("Turin application deadline was January 29, 2026.")

    def test_date_with_abbreviated_month(self):
        self.assertVerified("The Milano-Bicocca deadline was 22 Dec 2026.")

    def test_iso_date_equivalent(self):
        self.assertVerified("Turin deadline: 2026-01-29.")

    def test_supported_both_dates_in_single_sentence(self):
        self.assertVerified("Turin deadline: 29 January 2026; Bicocca deadline: 22 December 2026.")

    def test_unsupported_date_still_blocked(self):
        result = verify_answer("Turin deadline: 1 April 2027.", self.evidence)
        self.assertIn("unsupported_application_deadline", result["issues"])

    def test_supported_euro_thousands_formats(self):
        self.assertVerified("Tuition at Turin is €2,800 or 2.800 EUR in some formats; Milano tuition is €506.")

    def test_supported_european_decimal_format(self):
        self.assertVerified("Turin tuition is €2.800,00 per year.")

    def test_unsupported_tuition_still_blocked(self):
        result = verify_answer("Tuition at Turin is €9,999 per year.", self.evidence)
        self.assertIn("unsupported_tuition_amount", result["issues"])

    def test_scholarship_amount_not_tuition(self):
        self.assertVerified("The recorded scholarship is €10,000 a year; Turin tuition is €2,800 a year.")

    def test_scholarship_amount_not_tuition_in_same_sentence(self):
        self.assertVerified("The scholarship is €10,000 a year and Turin tuition is €2,800 a year.")


if __name__ == "__main__":
    unittest.main()
