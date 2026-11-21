
import json
from pathlib import Path
from urllib.parse import urlparse

CATALOG_PATH = (
    Path(__file__).resolve().parents[1]
    / "data" / "programs.json"
)


def validate_program(program):
    """Validate one program record."""

    if not isinstance(program, dict):
        raise ValueError("Program must be a dictionary.")

    required = [
        "id", "university", "country",
        "program_name", "field",
        "teaching_languages", "official_url"
    ]

    for field in required:
        if not isinstance(program.get(field), str):
            if field == "teaching_languages":
                continue
            raise ValueError(f"Invalid or missing field: {field}")

        if not program[field].strip():
            raise ValueError(f"Empty field: {field}")

    languages = program["teaching_languages"]

    if not isinstance(languages, list):
        raise ValueError("Teaching languages must be a list.")

    if not all(
        isinstance(lang, str) and lang.strip()
        for lang in languages
    ):
        raise ValueError("Invalid teaching language.")

    url = urlparse(program["official_url"])

    if url.scheme != "https" or not url.netloc:
        raise ValueError("Invalid official URL.")

    for key in ["deadline", "tuition_eur",
                "scholarships", "admission_requirements"]:
        if key not in program:
            raise ValueError(f"Missing field: {key}")

    return True


def load_catalog(path=None):
    """Load and validate the program catalog."""

    catalog_file = Path(path) if path else CATALOG_PATH

    with catalog_file.open(encoding="utf-8") as f:
        programs = json.load(f)

    if not isinstance(programs, list):
        raise ValueError("Catalog must be a list.")

    ids = set()

    for program in programs:
        validate_program(program)

        if program["id"] in ids:
            raise ValueError("Duplicate program ID.")

        ids.add(program["id"])

    return programs


def search_programs(country=None, field=None,
                    language=None, path=None):
    """Search programs using optional filters."""

    programs = load_catalog(path)
    results = []

    for program in programs:

        if country:
            if program["country"].casefold() != country.casefold():
                continue

        if field:
            searchable = (
                program["field"] + " " +
                program["program_name"]
            ).casefold()

            if field.casefold() not in searchable:
                continue

        if language:
            languages = [
                lang.casefold()
                for lang in program["teaching_languages"]
            ]

            if language.casefold() not in languages:
                continue

        results.append(program)

    return results


def get_program_details(program_id, path=None):
    """Return a program by ID, or None if missing."""

    for program in load_catalog(path):
        if program["id"] == program_id:
            return program

    return None


def find_scholarships(program_id, path=None):
    """Return recorded scholarships or an unknown status."""

    program = get_program_details(program_id, path)

    if program is None:
        return {
            "status": "not_found",
            "scholarships": []
        }

    scholarships = program["scholarships"]

    if scholarships is None:
        return {
            "status": "unknown",
            "scholarships": []
        }

    if not isinstance(scholarships, list):
        raise ValueError("Scholarships must be a list or null.")

    return {
        "status": "available_data",
        "scholarships": scholarships
    }
