"""Financial role regression tests: tuition vs scholarships, deposits and fees."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tools import execute_tool
from verification import verify_answer


class TuitionFinancialRoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = [
            {"status": "ok", "data": execute_tool(
                "get_program_details", {"program_id": pid}
            )} for pid in ("IT-02", "IT-03")
        ]

    def assertSafe(self, text):
        self.assertEqual(
            verify_answer(text, self.evidence),
            {"passed": True, "issues": []}
        )

    def assertUnsafe(self, text):
        self.assertIn("unsupported_tuition_amount", verify_answer(
            text, self.evidence
        )["issues"])

    def test_tuition_followed_by_unlabeled_scholarship_support(self):
        self.assertSafe("Tuition €506 per year and €10,000 annual support for recipients.")

    def test_tuition_and_scholarship_shared_sentence(self):
        self.assertSafe("Tuition €2,800 per year and €20,000 in funding over two years.")

    def test_amount_precedes_scholarship_label(self):
        self.assertSafe("Tuition is €506, with €10,000 scholarship a year.")

    def test_amount_precedes_grant_label(self):
        self.assertSafe("Turin tuition is €2,800 and €20,000 grant over two years.")

    def test_amount_for_tuition_waiver_is_not_tuition(self):
        self.assertSafe("BISP: €10,000 per year, plus tuition exemption.")

    def test_annual_tuition_with_installment_breakdown(self):
        self.assertSafe("Annual tuition is €506, with €146 first installment and €300 second payment plus €60 regional tax.")

    def test_deposit_in_tuition_context(self):
        self.assertSafe("Tuition totals €506 and a €150 deposit is applied to payment.")

    def test_tuition_table_supported(self):
        self.assertSafe("| Tuition recorded | €2,800/year | €506/year |")

    def test_tuition_table_unsupported(self):
        self.assertUnsafe("| Tuition recorded | €8,800/year | €506/year |")

    def test_false_tuition_against_known_scholarship(self):
        self.assertUnsafe("Tuition is €10,000 per year at Bicocca.")

    def test_unsupported_euro_after_tuition_label(self):
        self.assertUnsafe("Bicocca tuition €1,600 per year.")

    def test_unsupported_euro_before_tuition_label(self):
        self.assertUnsafe("€8,800 tuition per year at Turin.")

    def test_unknown_scholarship_amount_not_tuition(self):
        self.assertSafe("Scholarship is €9,999 per year (unverified).")

    def test_application_fee_not_tuition(self):
        self.assertSafe("Tuition is €506; application fee is €30 and deposit €150.")

    def test_unsupported_tuition_alone_without_evidence(self):
        self.assertIn("unsupported_tuition_amount", verify_answer(
            "Tuition is €8,800 per year.", []
        )["issues"])


if __name__ == "__main__":
    unittest.main()
