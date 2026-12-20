"""Check high-risk claims against local tool evidence."""

import re
from datetime import date


def _canonical_date(raw):
    """Normalize supported application-date formats to ISO yyyy-mm-dd."""
    value = raw.strip().lower().replace(",", "")
    if re.fullmatch(r"20\d{2}-\d{2}-\d{2}", value):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            return None

    months = {
        name: i for i, name in enumerate(
            ("jan", "feb", "mar", "apr", "may", "jun",
             "jul", "aug", "sep", "oct", "nov", "dec"), 1
        )
    }
    # Some catalog source notes preserve the Russian dates used in
    # the original student spreadsheets.
    months.update({
        "янв": 1, "фев": 2, "мар": 3, "апр": 4,
        "мая": 5, "май": 5, "июн": 6, "июл": 7,
        "авг": 8, "сен": 9, "окт": 10, "ноя": 11,
        "дек": 12,
    })
    parts = value.split()
    if len(parts) != 3:
        return None
    if parts[0].isdigit():
        day_text, month_text, year_text = parts
    else:
        month_text, day_text, year_text = parts
    try:
        return date(
            int(year_text), months[month_text[:3]], int(day_text)
        ).isoformat()
    except (ValueError, KeyError):
        return None


def _parse_euro_amount(raw):
    """Read English and European thousands/decimal separators."""
    value = raw.strip().rstrip(".,").replace(" ", "")
    if "," in value and "." in value:
        decimal_sep = "," if value.rfind(",") > value.rfind(".") else "."
        group_sep = "." if decimal_sep == "," else ","
        value = value.replace(group_sep, "").replace(decimal_sep, ".")
    elif "," in value or "." in value:
        sep = "," if "," in value else "."
        segments = value.split(sep)
        if len(segments) > 2 or (len(segments) == 2 and len(segments[1]) == 3):
            value = value.replace(sep, "")
        else:
            value = value.replace(sep, ".")
    try:
        return float(value)
    except ValueError:
        return None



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


def _normalize_tool_outputs(outputs):
    """Read comparison columns as program records without changing tool data."""
    normalized = []
    for output in outputs:
        data = output.get("data") if isinstance(output, dict) else None
        comparison = data.get("comparison") if isinstance(data, dict) else None
        program_ids = data.get("programs") if isinstance(data, dict) else None
        if (
            isinstance(output, dict)
            and output.get("status") == "ok"
            and isinstance(comparison, dict)
            and isinstance(program_ids, list)
            and all(isinstance(pid, str) for pid in program_ids)
        ):
            records = [
                {
                    "id": pid,
                    **{
                        field: column.get(pid)
                        for field, column in comparison.items()
                        if isinstance(column, dict) and pid in column
                    },
                }
                for pid in program_ids
            ]
            output = {**output, "data": {**data, "comparison": records}}
        normalized.append(output)
    return normalized


def verify_answer(answer, tool_outputs):
    """Flag selected unsupported claims in an LLM answer."""

    if not isinstance(answer, str) or not answer.strip():
        return {"passed": False, "issues": ["empty_answer"]}

    issues = []
    outputs = _normalize_tool_outputs(
        tool_outputs if isinstance(tool_outputs, list) else []
    )
    lines = answer.splitlines()

    for line in lines:
        text = line.lower()

        # Check each website-verification assertion separately.
        web_text = re.sub(r"[*_`]", "", text)
        modifiers = r"(?:(?:been|be|being|independently|officially|personally|fully|yet|recently|directly|still)\s+)*"

        for claim in re.finditer(
            r"\b(?:verified|checked|confirmed|visited|reviewed)\b",
            web_text
        ):
            following = re.split(
                r"[.;!?]", web_text[claim.end():], maxsplit=1
            )[0][:90]

            if not re.search(
                r"\b(?:official|websites?|online|live sources?)\b",
                following
            ):
                continue

            prefix = web_text[:claim.start()]

            negated = re.search(
                r"\b(?:not|never|cannot|haven['’]t|hasn['’]t|hadn['’]t|didn['’]t|wasn['’]t|weren['’]t|isn['’]t|aren['’]t|can['’]t)\s+"
                + modifiers + r"$",
                prefix
            )

            planned = re.search(
                r"\b(?:must|should|needs? to|has to|ought to)\s+"
                r"(?:still\s+)?be\s+" + modifiers + r"$",
                prefix
            )

            if not (negated or planned):
                issues.append("unverified_web_check")
                break

        # Never claim guaranteed scholarships without verification.
        guarantee = re.search(
            r"\b(?:guaranteed|guarantees?|assured)\b.{0,65}"
            r"\b(?:scholarships?|grants?|funding)\b"
            r"|\b(?:scholarships?|grants?|funding)\b.{0,65}"
            r"\b(?:guaranteed|guarantees?|assured)\b",
            text
        )
        negated_guarantee = re.search(
            r"\b(?:not|never|no|none|neither|without)\b.{0,35}"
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

    # Verify tuition using both the amount and its financial role.
    # Tuition, scholarship awards, application fees and payment installments
    # may all appear together in comparisons; only explicit TUITION amounts
    # should be checked against annual tuition_eur values.
    known_fees = set()
    known_fee_components = set()

    euro_pattern = re.compile(
        r"€\s*([0-9][0-9,.]*)"
        r"|\bEUR\s*([0-9][0-9,.]*)"
        r"|\b([0-9][0-9,.]*)\s*(?:EUR|euros?|евро)\b",
        re.I
    )

    for output in outputs:
        for value in _values(output, "tuition_eur"):
            try:
                known_fees.add(float(str(value).replace(",", "")))
            except (ValueError, TypeError):
                continue
        for detail in _values(output, "tuition_details"):
            for entry in euro_pattern.finditer(str(detail)):
                amount = _parse_euro_amount(
                    next(group for group in entry.groups() if group)
                )
                if amount is not None:
                    known_fee_components.add(amount)

    financial_labels = re.compile(
        r"\b(?:"
        # "tuition waiver" is a benefit, not the amount of tuition.
        r"(?P<non_tuition>"
        r"tuition\s+(?:waivers?|exemptions?)|"
        r"scholarships?|bursar(?:y|ies)|grants?|awards?|"
        r"funding|stipends?|living\s+(?:allowances?|costs?|expenses?)|"
        r"housing|accommodation|rents?|support|financial\s+aid|"
        r"benefits?|waivers?|exemptions?|"
        r"application\s+fees?|administrative\s+fees?|"
        r"regional\s+tax(?:es)?|deposits?|"
        r"installments?|instalments?|payments?)"
        r"|(?P<tuition>tuition(?:\s+fees?)?|"
        r"study\s+fees?|annual\s+fees?|yearly\s+fees?|"
        r"university\s+fees?)"
        r")\b",
        re.I
    )

    for match in euro_pattern.finditer(answer):
        amount = _parse_euro_amount(
            next(group for group in match.groups() if group)
        )
        if amount is None or amount in known_fees:
            continue

        # Limits prevent a previous tuition sentence/column from
        # misclassifying a later scholarship or living allowance.
        left = max(
            answer.rfind(".", 0, match.start()),
            answer.rfind("\n", 0, match.start()),
            answer.rfind("|", 0, match.start()),
            answer.rfind(";", 0, match.start()),
        )
        right_candidates = [
            pos for pos in (
                answer.find(".", match.end()),
                answer.find("\n", match.end()),
                answer.find("|", match.end()),
                answer.find(";", match.end()),
            ) if pos >= 0
        ]
        right = min(right_candidates) if right_candidates else len(answer)
        preceding = answer[left + 1:match.start()][-85:]
        following = answer[match.end():right][:55]
        before_labels = list(financial_labels.finditer(preceding))
        after_labels = list(financial_labels.finditer(following))
        before = before_labels[-1] if before_labels else None
        after = after_labels[0] if after_labels else None

        tuition_claim = False
        if before is not None and len(preceding) - before.end() <= 60:
            tuition_claim = bool(before.group("tuition"))
            # E.g. "tuition €506 and €10,000 annual support".
            # The post-amount support label is more specific to €10,000.
            if (tuition_claim and after is not None
                    and after.group("non_tuition")
                    and after.start() <= 32
                    and (len(preceding) - before.end()) > after.start()):
                tuition_claim = False
        elif after is not None and after.start() <= 30:
            tuition_claim = bool(after.group("tuition"))

        # In Markdown tuition comparison rows, amounts often sit in cells
        # under a single tuition label in the first cell.
        if before is None and after is None:
            row_start = answer.rfind("\n", 0, match.start()) + 1
            row_end = answer.find("\n", match.end())
            if row_end < 0:
                row_end = len(answer)
            row = answer[row_start:row_end]
            if row.lstrip().startswith("|"):
                cells = row.split("|")
                first_cell = cells[1] if len(cells) > 1 else ""
                labels = list(financial_labels.finditer(first_cell))
                if labels:
                    tuition_claim = bool(labels[-1].group("tuition"))

        # A source may explicitly break down an annual charge into
        # deposits, administrative fees and installment amounts.
        # These are not separate annual tuition claims.
        detail_context = preceding + " " + following
        is_component = bool(re.search(
            r"\b(?:installments?|instalments?|payments?|"
            r"deposits?|administrative|regional\s+tax|"
            r"first\s+instalment|second\s+instalment)\b",
            detail_context, re.I
        ))
        if tuition_claim and amount not in known_fees:
            if amount in known_fee_components and is_component:
                continue
            issues.append("unsupported_tuition_amount")
            break

    # Distinguish application closing dates from document submission
    # dates. A spreadsheet may include both; treating *every* date in
    # a line containing "deadline" as an application deadline gives
    # false positives on comparison tables.
    month_name = (
        r"(?:Jan\w*|Feb\w*|Mar\w*|Apr\w*|May|Jun\w*|"
        r"Jul\w*|Aug\w*|Sep\w*|Oct\w*|Nov\w*|Dec\w*|"
        r"янв\w*|фев\w*|мар\w*|апр\w*|ма[йя]|"
        r"июн\w*|июл\w*|авг\w*|сен\w*|окт\w*|"
        r"ноя\w*|дек\w*)"
    )
    date_pattern = re.compile(
        r"\b20\d{2}-\d{2}-\d{2}\b"
        r"|\b\d{1,2}\s+" + month_name + r"\s+20\d{2}\b"
        r"|\b" + month_name + r"\s+\d{1,2},?\s+20\d{2}\b",
        re.I
    )

    def date_values(source):
        return {
            parsed for found in date_pattern.finditer(str(source))
            if (parsed := _canonical_date(found.group())) is not None
        }

    # The normalized `deadline` field contains application deadlines.
    known_application_dates = set()
    known_document_dates = set()
    for output in outputs:
        for raw in _values(output, "deadline"):
            known_application_dates.update(date_values(raw))

        # The original catalog retains document requirements in
        # `deadline_source_text`, often as Russian-language lines.
        for raw in _values(output, "deadline_source_text"):
            for source_line in str(raw).splitlines():
                if re.search(
                    r"сертификат|диплом|документ|certificate|"
                    r"diploma|degree|document",
                    source_line, re.I
                ):
                    known_document_dates.update(date_values(source_line))

    for line in lines:
        # The heading for a comparison table is inherited by the
        # whole row, so prioritize an explicit document-deadline label.
        document_context = bool(re.search(
            r"(?:document(?:\s+submission)?\s+deadlines?|"
            r"certificate\s+(?:submission\s+)?deadlines?|"
            r"degree\s+(?:submission\s+)?deadlines?|"
            r"documents?\s+due)", line, re.I
        ))
        application_context = bool(re.search(
            r"\b(?:application deadline|deadline|apply by|applications? close|"
            r"admission deadline)\b",
            line, re.I
        ))
        # Don't treat dates from a document-submission row as
        # application deadlines merely because the row also contains
        # "not the application deadline".
        if document_context:
            allowed = known_document_dates
            issue = "unsupported_document_deadline"
        elif application_context:
            allowed = known_application_dates
            issue = "unsupported_application_deadline"
        else:
            continue

        for found in date_pattern.finditer(line):
            stated = _canonical_date(found.group())
            if stated is None or stated not in allowed:
                issues.append(issue)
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
