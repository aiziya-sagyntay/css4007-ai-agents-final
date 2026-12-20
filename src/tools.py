
"""GradPath read-only agent tools for Week 13."""

from catalog import (
    search_programs as catalog_search,
    get_program_details,
    find_scholarships
)


# Tool definitions for the OpenAI Responses API
TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "search_programs",
        "description": "Search master's programs in the local catalog.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "country": {"type": ["string", "null"]},
                "field": {"type": ["string", "null"]},
                "language": {"type": ["string", "null"]}
            },
            "required": ["country", "field", "language"],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "get_program_details",
        "description": "Get information about a program by ID.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "program_id": {"type": "string"}
            },
            "required": ["program_id"],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "find_scholarships",
        "description": "Get recorded scholarship data for a program.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "program_id": {"type": "string"}
            },
            "required": ["program_id"],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "compare_programs",
        "description": "Compare two master's programs by their IDs.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "first_id": {"type": "string"},
                "second_id": {"type": "string"}
            },
            "required": ["first_id", "second_id"],
            "additionalProperties": False
        }
    }
]


# Only these tools may be executed
ALLOWED_TOOLS = {
    "search_programs",
    "get_program_details",
    "find_scholarships",
    "compare_programs"
}

EXPECTED_ARGS = {
    "search_programs": {"country", "field", "language"},
    "get_program_details": {"program_id"},
    "find_scholarships": {"program_id"},
    "compare_programs": {"first_id", "second_id"}
}


def compare_programs(first_id, second_id):
    """Compare two records without inventing information."""

    first = get_program_details(first_id)
    second = get_program_details(second_id)

    if first is None or second is None:
        return {
            "status": "not_found",
            "message": "One or both programs do not exist."
        }

    fields = [
        "university",
        "country",
        "program_name",
        "field",
        "teaching_languages",
        "deadline",
        "deadline_source_text",
        "tuition_eur",
        "tuition_unit",
        "tuition_details",
        "application_fee_notes",
        "scholarships",
        "admission_requirements",
        "source_info",
        "data_caveat",
        "official_url",
        "source_checked_on"
    ]

    comparison = {}

    for field in fields:
        comparison[field] = {
            first_id: first.get(field),
            second_id: second.get(field)
        }

    return {
        "status": "success",
        "programs": [first_id, second_id],
        "comparison": comparison
    }


def execute_tool(name, arguments):
    """Validate permissions and execute an allowed tool."""

    if not isinstance(name, str) or name not in ALLOWED_TOOLS:
        raise PermissionError(f"Tool not allowed: {name}")

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be an object.")

    if set(arguments) != EXPECTED_ARGS[name]:
        raise ValueError("Invalid tool arguments.")

    # Validate argument values
    for key, value in arguments.items():
        if name == "search_programs" and value is None:
            continue

        if not isinstance(value, str):
            raise ValueError(f"Invalid type for {key}")

        if name != "search_programs" and not value.strip():
            raise ValueError(f"Empty value for {key}")

        if len(value) > 120:
            raise ValueError(f"Argument too long: {key}")

        if any(
            ord(char) < 32 or ord(char) == 127
            for char in value
        ):
            raise ValueError(f"Control characters in {key}")

    if name == "search_programs":
        results = catalog_search(**arguments)
        return {
            "status": "success",
            "count": len(results),
            "programs": results
        }

    if name == "get_program_details":
        program = get_program_details(arguments["program_id"])
        return {
            "status": "success" if program else "not_found",
            "program": program
        }

    if name == "find_scholarships":
        return find_scholarships(arguments["program_id"])

    if name == "compare_programs":
        return compare_programs(
            arguments["first_id"],
            arguments["second_id"]
        )

    raise PermissionError("Unknown tool.")
