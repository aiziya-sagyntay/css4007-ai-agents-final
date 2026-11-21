
import json
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from catalog import (
    load_catalog,
    search_programs,
    get_program_details,
    find_scholarships
)


class TestCatalog(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "programs.json"
        self.programs = deepcopy(load_catalog())
        self.save()

    def tearDown(self):
        self.temp_dir.cleanup()

    def save(self):
        self.path.write_text(
            json.dumps(self.programs, ensure_ascii=False),
            encoding="utf-8"
        )

    def test_01_load_catalog(self):
        result = load_catalog(self.path)
        self.assertEqual(len(result), 15)

    def test_02_search_italy(self):
        result = search_programs(
            country="Italy", path=self.path
        )
        self.assertEqual(len(result), 8)

    def test_03_search_data_science(self):
        result = search_programs(
            country="Italy",
            field="Data Science",
            language="English",
            path=self.path
        )
        self.assertEqual(len(result), 5)

    def test_04_case_insensitive_search(self):
        result = search_programs(
            country="italy",
            language="english",
            path=self.path
        )
        self.assertGreater(len(result), 0)

    def test_05_program_details(self):
        result = get_program_details("IT-02", self.path)
        self.assertEqual(
            result["university"],
            "University of Turin"
        )

    def test_06_unknown_program(self):
        result = get_program_details("XX-999", self.path)
        self.assertIsNone(result)

    def test_07_unknown_scholarships(self):
        result = find_scholarships("IT-02", self.path)
        self.assertEqual(result["status"], "unknown")

    def test_08_duplicate_id(self):
        self.programs.append(deepcopy(self.programs[0]))
        self.save()

        with self.assertRaises(ValueError):
            load_catalog(self.path)

    def test_09_missing_required_field(self):
        del self.programs[0]["country"]
        self.save()

        with self.assertRaises(ValueError):
            load_catalog(self.path)

    def test_10_invalid_url(self):
        self.programs[0]["official_url"] = "invalid-url"
        self.save()

        with self.assertRaises(ValueError):
            load_catalog(self.path)

    def test_11_invalid_languages(self):
        self.programs[0]["teaching_languages"] = "English"
        self.save()

        with self.assertRaises(ValueError):
            load_catalog(self.path)

    def test_12_invalid_catalog_format(self):
        self.path.write_text(
            '{"programs": []}',
            encoding="utf-8"
        )

        with self.assertRaises(ValueError):
            load_catalog(self.path)

    def test_13_scholarships_available(self):
        self.programs[0]["scholarships"] = [
            {"name": "Example Test Scholarship"}
        ]
        self.save()

        result = find_scholarships(
            self.programs[0]["id"], self.path
        )

        self.assertEqual(
            result["status"], "available_data"
        )
        self.assertEqual(len(result["scholarships"]), 1)


if __name__ == "__main__":
    unittest.main()
