"""Check high-risk claims against local tool evidence."""

import re


def _values(data, field):
    """Collect a field from nested tool results."""
    if isinstance(data, dict):
        for key, value in data.items():
            if key == field and value is not None:
                yield value
            yield from _values(value, field)
    elif isinstance(data, list):
        for value in data:
            yield from _values(value, field)


def verify_answer(answer, tool_outputs):
    """Flag selected unsupported claims in an LLM answer."""

    if not isinstance(answer, str) or not answer.strip():
        return {"passed": False, "issues": ["empty_answer"]}

    issues = []
    outputs = tool_outputs if isinstance(tool_outputs, list) else []
    lines = answer.splitlines()

    for line in lines:
        text = line.lower()

        # The local tools cannot verify websites live.
        web_claim = re.search(
            r"\b(?:verified|checked|confirmed|visited|reviewed)\b"
            r".{0,90}\b(?:official|websites?|online|live sources?)\b",
            text
        )
        negated_web = re.search(
            r"\b(?:not|never|haven't|hasn't|cannot)\s+"
            r"(?:been\s+)?"
            r"(?:verified|checked|confirmed|visited|reviewed)\b",
            text
        )

        if web_claim and not negated_web:
            issues.append("unverified_web_check")

        # Never claim guaranteed scholarships without verification.
        guarantee = re.search(
            r"\b(?:guaranteed|guarantees?|assured)\b.{0,65}"
            r"\b(?:scholarships?|grants?|funding)\b"
            r"|\b(?:scholarships?|grants?|funding)\b.{0,65}"
            r"\b(?:guaranteed|guarantees?|assured)\b",
            text
        )
        negated_guarantee = re.search(
            r"\b(?:not|never|no|without)\b.{0,35}"
            r"\b(?:guaranteed|guarantees?|assured)\b",
            text
        )

        if guarantee and not negated_guarantee:
            issues.append("unsupported_scholarship_guarantee")

    # Collect tuition values actually present in tool results.
    known_fees = set()

    for output in outputs:
        for value in _values(output, "tuition_eur"):
            try:
                known_fees.add(
                    float(str(value).replace(",", ""))
                )
            except (ValueError, TypeError):
                continue

    # Check numerical tuition claims.
    fee_pattern = (
        r"€\s*([\d,]+(?:\.\d+)?)\b"
        r"|\bEUR\s*([\d,]+(?:\.\d+)?)\b"
        r"|\b([\d,]+(?:\.\d+)?)\s*(?:EUR|euros?)\b"
    )

    for match in re.finditer(fee_pattern, answer, re.I):
        value = float(
            next(g for g in match.groups() if g)
            .replace(",", "")
        )

        if value not in known_fees:
            issues.append("unsupported_tuition_amount")
            break

    # Compare application deadlines with recorded data.
    known_deadlines = [
        str(value).lower()
        for output in outputs
        for value in _values(output, "deadline")
    ]

    date_pattern = (
        r"\b20\d{2}-\d{2}-\d{2}\b"
        r"|\b\d{1,2}\s+"
        r"(?:Jan\w*|Feb\w*|Mar\w*|Apr\w*|May|Jun\w*|"
        r"Jul\w*|Aug\w*|Sep\w*|Oct\w*|Nov\w*|Dec\w*)"
        r"\s+20\d{2}\b"
        r"|\b(?:Jan\w*|Feb\w*|Mar\w*|Apr\w*|May|Jun\w*|"
        r"Jul\w*|Aug\w*|Sep\w*|Oct\w*|Nov\w*|Dec\w*)"
        r"\s+\d{1,2},?\s+20\d{2}\b"
    )

    for line in lines:
        if re.search(
            r"\b(?:deadline|apply by|applications? close)\b",
            line, re.I
        ):
            match = re.search(date_pattern, line, re.I)
            if match and match.group().lower() not in known_deadlines:
                issues.append("unsupported_application_deadline")
                break

    # Check numerical claims about search result counts.
    known_counts = set()

    for output in outputs:
        if isinstance(output, dict) and output.get("status") == "ok":
            data = output.get("data")
            if isinstance(data, dict):
                count = data.get("count")
                if isinstance(count, int):
                    known_counts.add(count)

    count_pattern = (
        r"\b(?:found|identified|returned|catalog lists?|"
        r"catalog contains?)\s+(\d+)\s+"
        r"(?:\w+[-\s]+){0,4}programs?\b"
    )

    for match in re.finditer(count_pattern, answer, re.I):
        if (
            known_counts
            and int(match.group(1)) not in known_counts
        ):
            issues.append("unsupported_program_count")
            break

    issues = sorted(set(issues))

    return {
        "passed": not issues,
        "issues": issues
    }
