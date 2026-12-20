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

        future_check = re.search(
            r"\b(?:must|should|needs? to|has to|ought to)\s+"
            r"(?:still\s+)?be\s+"
            r"(?:verified|checked|confirmed|visited|reviewed)\b",
            text
        )
        if web_claim and not (negated_web or future_check):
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

        # A promise that all candidates receive full funding is a
        # financial guarantee even without the word 'scholarship'.
        full_funding = re.search(
            r"\b(?:fully funded|full funding|automatically funded)\b",
            text
        )
        funding_negated = re.search(
            r"\b(?:not|never|no|cannot|isn't|aren't)\b.{0,28}"
            r"\b(?:fully funded|full funding|automatically funded)\b",
            text
        )
        universal_funding = bool(re.search(
            r"\b(?:every|all|each)\b.{0,90}"
            r"\b(?:fully funded|full funding|automatically funded)\b"
            r"|\b(?:fully funded|full funding|automatically funded)\b"
            r".{0,90}\b(?:every|all|each)\b",
            text
        ))
        if (guarantee and not negated_guarantee) or (
            full_funding and universal_funding and not funding_negated
        ):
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

    # Check numerical tuition claims only when the surrounding sentence
    # identifies the amount as tuition. A living allowance or scholarship
    # amount must not be misclassified as a tuition fee.
    fee_pattern = (
        r"€\s*([\d,]+(?:\.\d+)?)\b"
        r"|\bEUR\s*([\d,]+(?:\.\d+)?)\b"
        r"|\b([\d,]+(?:\.\d+)?)\s*(?:EUR|euros?)\b"
    )

    for match in re.finditer(fee_pattern, answer, re.I):
        # Inspect the sentence or table cell containing this euro amount.
        # Avoid unrelated amounts (rent, stipends, travel, application fees).
        left = max(
            answer.rfind(".", 0, match.start()),
            answer.rfind("\n", 0, match.start()),
            answer.rfind("|", 0, match.start()),
        )
        right_candidates = [
            pos for pos in (
                answer.find(".", match.end()),
                answer.find("\n", match.end()),
                answer.find("|", match.end()),
            ) if pos >= 0
        ]
        right = min(right_candidates) if right_candidates else len(answer)
        context = answer[left + 1:right].lower()
        if not re.search(r"\b(?:tuition|tuition fees?|study fees?)\b", context):
            continue

        value = float(
            next(g for g in match.groups() if g).replace(",", "")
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

    # Compare explicit search-result counts with the actual tool result.
    # Small number words and multiples of ten cover common LLM phrasing
    # such as "five programs" and "fifty programs".
    known_counts = set()
    for output in outputs:
        if isinstance(output, dict) and output.get("status") == "ok":
            data = output.get("data")
            if isinstance(data, dict) and isinstance(data.get("count"), int):
                known_counts.add(data["count"])

    words = {
        "zero": 0, "one": 1, "two": 2, "three": 3,
        "four": 4, "five": 5, "six": 6, "seven": 7,
        "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
        "twelve": 12, "thirteen": 13, "fourteen": 14,
        "fifteen": 15, "sixteen": 16, "seventeen": 17,
        "eighteen": 18, "nineteen": 19, "twenty": 20,
        "thirty": 30, "forty": 40, "fifty": 50,
        "sixty": 60, "seventy": 70, "eighty": 80,
        "ninety": 90, "hundred": 100,
    }
    num_token = r"(?:\d+|" + "|".join(words) + r")"
    # Match positive claims about the number of programs discovered.
    count_pattern = (
        r"\b(?:found|identified|returned|catalog lists?|"
        r"catalog contains?|catalog returned|search returned|we found)"
        r"\s+(?:approximately\s+|about\s+)?"
        r"(" + num_token + r")\s+(?:\w+[-\s]+){0,4}programs?\b"
    )
    for match in re.finditer(count_pattern, answer, re.I):
        token = match.group(1).lower()
        actual = int(token) if token.isdigit() else words[token]
        if actual not in known_counts:
            issues.append("unsupported_program_count")
            break

    issues = sorted(set(issues))
    return {"passed": not issues, "issues": issues}
