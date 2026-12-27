"""English (plus Tanglish/Hinglish) deterministic parser for numbers, dates, and form entities."""

from __future__ import annotations

import re
from typing import Any

from app.services.parsers.common import (
    ParsedField,
    combine_indian_number_tokens,
    format_dmy,
    format_inr,
    safe_iso_date,
)

EN_NUM_WORDS: dict[str, int] = {
    "zero": 0, "oh": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
    "forty": 40, "fourty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
    "eighty": 80, "ninety": 90,
}

EN_ORDINALS: dict[str, int] = {
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
    "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
    "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14,
    "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18,
    "nineteenth": 19, "twentieth": 20, "thirtieth": 30,
}

EN_SCALES: dict[str, int] = {
    "hundred": 100,
    "thousand": 1000,
    "lakh": 100000,
    "lakhs": 100000,
    "lac": 100000,
    "lacs": 100000,
    "crore": 10000000,
    "crores": 10000000,
    "k": 1000,
}

EN_MONTHS: dict[str, int] = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3,
    "april": 4, "apr": 4, "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7,
    "august": 8, "aug": 8, "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
}

EN_NUM_STOPWORDS = {"and", "a", "an"}


def parse_english_number(text: str) -> int | None:
    """Parse English spoken/mixed numbers like 'one lakh twenty thousand', '2.5 lakhs', 'two thousand eight'."""
    cleaned = re.sub(r"[,\-₹]", " ", text.lower())
    cleaned = re.sub(r"\brs\.?\b", " ", cleaned)
    raw_tokens = re.findall(r"[a-z]+|\d+(?:\.\d+)?", cleaned)

    # Direct decimal with scale, e.g. "1.2 lakh" or "2.5 thousand"
    for i in range(len(raw_tokens) - 1):
        if re.fullmatch(r"\d+\.\d+", raw_tokens[i]) and raw_tokens[i + 1] in EN_SCALES:
            return int(round(float(raw_tokens[i]) * EN_SCALES[raw_tokens[i + 1]]))

    typed: list[tuple[str, int]] = []
    started = False
    for tok in raw_tokens:
        if tok in EN_NUM_STOPWORDS and started:
            continue
        if tok in EN_NUM_WORDS:
            typed.append(("num", EN_NUM_WORDS[tok]))
            started = True
        elif tok in EN_ORDINALS:
            typed.append(("num", EN_ORDINALS[tok]))
            started = True
        elif tok in EN_SCALES:
            typed.append(("scale", EN_SCALES[tok]))
            started = True
        elif re.fullmatch(r"\d+", tok):
            typed.append(("num", int(tok)))
            started = True
        elif started:
            break

    if not typed:
        return None
    # Special case: English spoken year "nineteen ninety eight" -> 1998
    if (
        len(typed) >= 2
        and typed[0][0] == "num"
        and 19 <= typed[0][1] <= 20
        and all(k == "num" for k, _ in typed[1:])
        and "scale" not in [k for k, _ in typed]
    ):
        tail = sum(v for _, v in typed[1:])
        if 0 <= tail <= 99:
            return typed[0][1] * 100 + tail
    return combine_indian_number_tokens(typed)


def extract_english_date(text: str) -> ParsedField | None:
    lower = text.lower()
    # Replace ordinal suffixes 12th -> 12
    normalized = re.sub(r"\b(\d{1,2})(?:st|nd|rd|th)\b", r"\1", lower)
    tokens = re.findall(r"[a-z]+|\d+", normalized)
    for idx, tok in enumerate(tokens):
        if tok in EN_MONTHS:
            month = EN_MONTHS[tok]
            # Look left up to 3 tokens for day
            left_slice = " ".join(tokens[max(0, idx - 3) : idx])
            left_day = parse_english_number(left_slice)
            right_tokens = tokens[idx + 1 : idx + 8]
            # Support "January 12, 2008" as well as "12 January 2008"
            day = left_day if left_day and 1 <= left_day <= 31 else None
            year_slice = right_tokens
            if day is None and right_tokens:
                # First token(s) after month might be day
                for split in (1, 2):
                    cand = parse_english_number(" ".join(right_tokens[:split]))
                    if cand and 1 <= cand <= 31:
                        day = cand
                        year_slice = right_tokens[split:]
                        break
            year = parse_english_number(" ".join(year_slice)) if year_slice else None
            if day and year:
                if year < 100:
                    year = 2000 + year if year <= 29 else 1900 + year
                iso = safe_iso_date(day, month, year)
                if iso:
                    return ParsedField(
                        field="date_of_birth",
                        value=iso,
                        display=format_dmy(iso),
                        confidence=0.95,
                        source="en_deterministic",
                    )
    return None


def extract_english_income(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}
    lower = text.lower()
    # Find income clauses separately so monthly & annual can even appear in the same utterance
    monthly_match = re.search(
        r"(?:monthly\s+(?:family\s+)?(?:income|salary|earning)|per\s+month|every\s+month)\s*(?:is|of|around|about|:)?\s*([^.,;\n]+)",
        lower,
    )
    annual_match = re.search(
        r"(?:annual\s+(?:family\s+)?(?:income|salary|earning)|yearly\s+(?:family\s+)?(?:income|salary)|per\s+year|per\s+annum|family\s+income|income)\s*(?:is|of|around|about|:)?\s*([^.,;\n]+)",
        lower,
    )
    has_separate_annual = bool(
        annual_match and not (monthly_match and monthly_match.start() <= annual_match.start() < monthly_match.end())
    )

    if monthly_match:
        val = parse_english_number(monthly_match.group(1))
        if val is not None and 0 <= val <= 10000000:
            out["monthly_income"] = ParsedField(
                field="monthly_income",
                value=val,
                display=format_inr(val),
                confidence=0.92,
                source="en_deterministic",
            )
            # Also provide derived annual income suggestion flagged for confirmation if user only gave monthly
            if not has_separate_annual and val > 0:
                annual_est = val * 12
                out["annual_family_income_suggested"] = ParsedField(
                    field="annual_family_income",
                    value=annual_est,
                    display=format_inr(annual_est),
                    confidence=0.80,
                    source="en_deterministic_derived",
                    needs_confirmation=True,
                    reason=f"Derived from monthly income ({format_inr(val)} × 12). Please confirm.",
                )

    if has_separate_annual and annual_match:
        val = parse_english_number(annual_match.group(1))
        if val is not None and 0 <= val <= 100000000:
            out["annual_family_income"] = ParsedField(
                field="annual_family_income",
                value=val,
                display=format_inr(val),
                confidence=0.94,
                source="en_deterministic",
            )
            out.pop("annual_family_income_suggested", None)

    return out


def extract_english_entities(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}
    lower = text.lower()

    # Name with optional initials (e.g., "S. Arun Kumar", "Arun Kumar S", "K V Priya")
    name_m = re.search(
        r"(?:my\s+full\s+name\s+is|my\s+name\s+is|full\s+name\s+is|name\s+is|i\s+am|call\s+me|change\s+name\s+to|en\s+peyar|name\s*:)\s*"
        r"([A-Za-z][A-Za-z\.\s]{1,55}?)(?=\s*(?:,|;|\b(?:and|my|from|living|residing|born|dob|date|phone|mobile|number|annual|monthly|income|salary|occupation|job|work|house|door|street|area|city|district|state|pin|pincode|for|father|mother|spouse|appa|amma)\b|$))",
        text,
        re.IGNORECASE,
    )
    if name_m:
        raw_name = re.sub(r"\s+", " ", name_m.group(1)).strip(" .,-")
        if len(raw_name) >= 2:
            # Preserve uppercase initials like "S." cleanly
            parts = []
            for p in raw_name.split(" "):
                if len(p) <= 2 and p.replace(".", "").isalpha():
                    parts.append(p.upper())
                else:
                    parts.append(p.capitalize())
            clean_name = " ".join(parts)
            out["applicant_name"] = ParsedField(
                field="applicant_name",
                value=clean_name,
                display=clean_name,
                confidence=0.93,
                source="en_deterministic",
            )

    # Parent / spouse name
    parent_m = re.search(
        r"(?:father(?:'s)?\s+name|mother(?:'s)?\s+name|spouse(?:'s)?\s+name|parent(?:'s)?\s+name|father|mother|spouse|appa|amma)\s*(?:is|:)?\s*"
        r"([A-Za-z][A-Za-z\.\s]{1,50}?)(?=\s*(?:,|;|\b(?:and|my|from|born|dob|phone|mobile|income|district|address|for)\b|$))",
        text,
        re.IGNORECASE,
    )
    if parent_m:
        p_name = re.sub(r"\s+", " ", parent_m.group(1)).strip(" .,-")
        if len(p_name) >= 2:
            out["parent_or_spouse_name"] = ParsedField(
                field="parent_or_spouse_name",
                value=p_name.title(),
                display=p_name.title(),
                confidence=0.90,
                source="en_deterministic",
            )

    # Date of birth
    dob = extract_english_date(text)
    if dob:
        out["date_of_birth"] = dob

    # Income
    out.update(extract_english_income(text))

    # Occupation & income_source
    occ_map: list[tuple[list[str], str, str]] = [
        (["farmer", "agriculture", "cultivator", "agri"], "Farmer", "Agriculture"),
        (["salaried", "software engineer", "teacher", "clerk", "nurse", "employee", "office job"], "Salaried Employee", "Salaried"),
        (["shopkeeper", "business", "self employed", "self-employed", "tailor", "merchant"], "Self-Employed", "Self-Employed"),
        (["daily wage", "labour", "laborer", "construction worker", "driver", "coolie"], "Daily Wage Worker", "Daily Wage"),
        (["student", "studying", "college"], "Student", "Other"),
        (["retired", "pensioner"], "Retired", "Other"),
    ]
    for keywords, occ_label, src_label in occ_map:
        if any(kw in lower for kw in keywords):
            out["occupation"] = ParsedField(
                field="occupation",
                value=occ_label,
                display=occ_label,
                confidence=0.88,
                source="en_deterministic",
            )
            out["income_source"] = ParsedField(
                field="income_source",
                value=src_label,
                display=src_label,
                confidence=0.88,
                source="en_deterministic",
            )
            break

    # Address components
    house_m = re.search(
        r"(?:house\s*(?:no|number)?|door\s*(?:no|number)?|flat\s*(?:no|number)?|plot\s*(?:no|number)?)\s*[:\-#]?\s*([0-9A-Za-z/\-]+)",
        text,
        re.IGNORECASE,
    )
    if house_m:
        val = house_m.group(1).strip(" ,.")
        out["house_number"] = ParsedField("house_number", val, val, 0.90, "en_deterministic")

    street_m = re.search(
        r"(?:house|door|flat|plot)\s*(?:no|number)?\s*[:\-#]?\s*[0-9A-Za-z/\-]+\s*,?\s*([A-Za-z][A-Za-z0-9\s]{1,35}\s+(?:street|road|rd|avenue|lane|nagar|colony|main\s+road|cross))",
        text,
        re.IGNORECASE,
    ) or re.search(
        r"(?<!\bhouse\s)(?<!\bdoor\s)([A-Za-z][A-Za-z0-9\s]{1,35}\s+(?:street|road|rd|avenue|lane|nagar|colony|main\s+road|cross))",
        text,
        re.IGNORECASE,
    )
    if street_m:
        val = re.sub(r"\s+", " ", street_m.group(1)).strip(" ,.").title()
        val = re.sub(r"^(?:house|door|flat|plot)\s*(?:no|number)?\s*[:\-#]?\s*[0-9A-Za-z/\-]+\s*,?\s*", "", val, flags=re.IGNORECASE)
        val = re.sub(r"^(?:no|number)\s*[:\-#]?\s*\d+[A-Za-z/\-]*\s*,?\s*", "", val, flags=re.IGNORECASE)
        if val:
            out["street"] = ParsedField("street", val, val, 0.85, "en_deterministic")

    full_addr_m = re.search(
        r"(?:address\s*(?:is|:)|living\s+at|reside\s+at|residing\s+at)\s+([^.\n]{8,140}?)(?=\s*(?:\b(?:annual|monthly|income|mobile|phone|purpose|for\s+scholarship|occupation|dob|born)\b|$))",
        text,
        re.IGNORECASE,
    )
    if full_addr_m:
        val = full_addr_m.group(1).strip(" ,.")
        out["address"] = ParsedField("address", val, val, 0.86, "en_deterministic")

    # Purpose
    if "scholarship" in lower:
        out["purpose"] = ParsedField("purpose", "College Scholarship", "College Scholarship", 0.90, "en_deterministic")
    elif "fee concession" in lower or "fees" in lower:
        out["purpose"] = ParsedField("purpose", "Fee Concession", "Fee Concession", 0.88, "en_deterministic")
    elif "pension" in lower:
        out["purpose"] = ParsedField("purpose", "Old Age Pension", "Old Age Pension", 0.88, "en_deterministic")
    elif "welfare" in lower or "scheme" in lower:
        out["purpose"] = ParsedField("purpose", "Welfare Scheme Application", "Welfare Scheme Application", 0.85, "en_deterministic")

    return out
