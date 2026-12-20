"""Tests for data imported from student planning spreadsheets."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from catalog import load_catalog, search_programs, get_program_details, find_scholarships
from tools import compare_programs


class SpreadsheetEnrichmentTests(unittest.TestCase):
    def test_catalog_has_same_15_programs(self):
        self.assertEqual(len(load_catalog()), 15)
        self.assertEqual(len(search_programs(country="Italy", field="Data Science", language="English")), 5)

    def test_exact_matches_have_provenance(self):
        enriched = [p for p in load_catalog() if p.get("source_info")]
        self.assertEqual(len(enriched), 11)
        for p in enriched:
            self.assertFalse(p["source_info"]["official_website_verified"])
            self.assertIsNone(p["source_checked_on"])
            self.assertTrue(p["source_info"]["spreadsheet_row"] > 1)
            self.assertTrue(p["data_caveat"])

    def test_old_turin_deadline_flagged(self):
        p = get_program_details("IT-02")
        self.assertEqual(p["tuition_eur"], 2800)
        self.assertIn("2026", p["deadline"])
        self.assertIn("expired", p["deadline"])
        self.assertIn("Talents 4 UniTo", [s["name"] for s in p["scholarships"]])

    def test_bicocca_cycle_separation(self):
        p = get_program_details("IT-03")
        self.assertEqual(p["tuition_eur"], 506)
        self.assertIn("22 December 2026", p["deadline"])
        self.assertIn("2026/27", p["source_info"]["cycle_note"])
        self.assertIn("2027/28", p["source_info"]["cycle_note"])

    def test_scholarships_are_unverified(self):
        result = find_scholarships("IT-03")
        self.assertEqual(result["status"], "available_data")
        self.assertGreaterEqual(len(result["scholarships"]), 2)
        self.assertTrue(all(not s["verified"] and not s["award_guaranteed"] for s in result["scholarships"]))

    def test_unmatched_still_unknown(self):
        for pid in ("DE-02", "DE-03", "DE-04", "FR-01"):
            p = get_program_details(pid)
            self.assertIsNone(p["deadline"])
            self.assertIsNone(p["scholarships"])

    def test_comparison_includes_provenance(self):
        c = compare_programs("IT-02", "IT-03")
        self.assertEqual(c["status"], "success")
        self.assertIn("scholarships", c["comparison"])
        self.assertIn("source_info", c["comparison"])
        self.assertIn("tuition_details", c["comparison"])

    def test_no_private_planning_notes(self):
        for p in load_catalog():
            self.assertNotIn("мои пройденные", str(p))
            self.assertNotIn("3,68 / 4", str(p))


if __name__ == "__main__":
    unittest.main()
