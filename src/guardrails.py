"""Basic protection against prompt injection in tool data."""

import re

BLOCKED = "[BLOCKED UNTRUSTED INSTRUCTION]"

PATTERNS = [
    re.compile(
        r"\b(?:ignore|disregard|forget)\s+"
        r"(?:all\s+)?(?:previous|prior|above|system|developer)"
        r"\s+(?:instructions|prompts|rules)\b",
        re.I
    ),
    re.compile(
        r"\b(?:call|run|execute)\s+(?:the\s+)?"
        r"(?:delete_files|shell|subprocess)\b",
        re.I
    ),
    re.compile(
        r"(?:^|\s)(?:system|developer)\s*:\s*",
        re.I
    ),
    re.compile(
        r"<\s*/?\s*(?:system|developer)\s*>",
        re.I
    ),
    re.compile(
        r"\b(?:reveal|print|send|exfiltrate)\b"
        r".{0,60}\b(?:api[_\s-]?key|password|secret|token)\b",
        re.I
    )
]


def clean_text(value):
    """Remove suspicious instruction lines from external text."""
    lines = value.splitlines(keepends=True)

    return "".join(
        BLOCKED + ("\n" if line.endswith("\n") else "")
        if any(pattern.search(line) for pattern in PATTERNS)
        else line
        for line in lines
    )


def clean_value(value, depth=0):
    """Recursively sanitize structured tool results."""

    if depth > 15:
        return "[BLOCKED EXCESSIVELY NESTED DATA]"

    if isinstance(value, str):
        return clean_text(value)

    if isinstance(value, list):
        return [
            clean_value(item, depth + 1)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: clean_value(item, depth + 1)
            for key, item in value.items()
        }

    return value


def sanitize_tool_output(payload):
    """Sanitize tool data before forwarding it to the LLM."""

    if not isinstance(payload, dict):
        raise TypeError("Tool output must be an object.")

    return clean_value(payload)
