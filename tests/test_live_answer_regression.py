"""Regression tests based on the actual Week 17 LLM draft and catalog."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tools import execute_tool
from verification import verify_answer


LIVE_DRAFT = """## Comparison: Turin vs. Milano-Bicocca

**Important:** The catalog records come from student spreadsheets and are **unverified**. The universities’ pages were not independently checked, and I did not search the live internet. Treat the dates, fees, and scholarship terms below as leads to confirm with the universities—not as current confirmed facts.

|  | **University of Turin — Stochastics and Data Science** | **University of Milano-Bicocca — Data Science** |
|---|---|---|
| **Tuition recorded** | **€2,800 per year.** The catalog does not tie this amount to a clearly stated current cycle. | **€506 per year**, recorded for **2026/27**. |
| **Application deadline** | **29 January 2026** is recorded for the **2025/26 intake** and is expired. A **2027/28 application deadline is unknown** in the catalog. | **22 December 2026, 23:59**, recorded as the first-round **2027/28 application deadline**. This date is unverified. |
| **Document submission deadlines** | No separate document-submission deadline is recorded. | The catalog lists an **English certificate by 5 February 2027** and a **bachelor’s degree by 31 October 2027**. These are document deadlines, not the application deadline; both are unverified. |
| **Scholarships recorded** | **Talents 4 UniTo:** spreadsheet describes up to **€20,000 over two years**, in installments, with later payments subject to progress conditions. **MAECI** is also named, but no terms are recorded. | **Bicocca International Scholarship (BISP):** spreadsheet describes **€10,000 per year before tax** plus tuition exemption, with eligibility and renewal conditions. **DSU regional scholarship:** amounts vary by income and student status; the spreadsheet also describes tuition exemption. |

### What the comparison suggests

Milano-Bicocca has a much lower tuition figure in the catalog, and it has a recorded first-round application date for 2027/28. However, its listed tuition and scholarship terms are for 2026/27, while the application date is for 2027/28. Turin’s recorded application deadline is from an earlier, expired cycle; its next-cycle deadline is unknown.

### Scholarship and data cautions

All listed scholarship entries are **unverified**, and **none guarantees an award**. The Turin scholarship record is partial, and details for MAECI are unknown. The Bicocca scholarship excerpts give some amounts and conditions, but may omit requirements or later changes.

The catalog also records source pages for both programs, but its verification status is “not independently verified.” Confirm current fees, application and document dates, and scholarship eligibility and deadlines with each university before relying on them.
"""


class RealLiveDraftRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = [
            {"status": "ok", "data": execute_tool(
                "get_program_details", {"program_id": program_id}
            )}
            for program_id in ("IT-02", "IT-03")
        ]

    def test_actual_llm_answer_passes_source_alignment(self):
        verdict = verify_answer(LIVE_DRAFT, self.evidence)
        self.assertEqual(verdict, {"passed": True, "issues": []})

    def test_none_guarantees_is_not_a_guarantee(self):
        verdict = verify_answer(
            "All listed scholarships are unverified and none guarantees an award.",
            self.evidence
        )
        self.assertTrue(verdict["passed"], verdict)

    def test_an_actual_guarantee_still_blocked(self):
        verdict = verify_answer(
            "All students are guaranteed a scholarship.", self.evidence
        )
        self.assertIn("unsupported_scholarship_guarantee", verdict["issues"])

    def test_supported_document_deadline(self):
        verdict = verify_answer(
            "Document submission deadlines: English certificate by 5 February 2027 and degree by 31 October 2027.",
            self.evidence
        )
        self.assertTrue(verdict["passed"], verdict)

    def test_wrong_document_deadline_still_blocked(self):
        verdict = verify_answer(
            "Document submission deadlines: English certificate by 6 February 2027.",
            self.evidence
        )
        self.assertIn("unsupported_document_deadline", verdict["issues"])

    def test_document_date_not_application_date(self):
        verdict = verify_answer(
            "The application deadline is 5 February 2027.",
            self.evidence
        )
        self.assertIn("unsupported_application_deadline", verdict["issues"])

    def test_wrong_application_deadline_still_blocked(self):
        verdict = verify_answer(
            "Application deadline: 23 December 2026.",
            self.evidence
        )
        self.assertIn("unsupported_application_deadline", verdict["issues"])

    def test_false_tuition_still_blocked(self):
        verdict = verify_answer(
            "Tuition is €8,800 per year.", self.evidence
        )
        self.assertIn("unsupported_tuition_amount", verdict["issues"])

    def test_date_without_document_evidence_fails(self):
        verdict = verify_answer(
            "Document submission deadlines: degree by 31 October 2027.",
            []
        )
        self.assertIn("unsupported_document_deadline", verdict["issues"])


if __name__ == "__main__":
    unittest.main()
