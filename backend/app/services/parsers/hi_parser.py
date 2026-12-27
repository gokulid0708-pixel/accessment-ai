"""Hindi (Devanagari) deterministic parser for spoken numbers, dates, and form entities.

Example:
- "मेरी वार्षिक आय एक लाख बीस हजार है" -> 120000 (₹1,20,000)
"""

from __future__ import annotations

import re

from app.services.parsers.common import (
    ParsedField,
    combine_indian_number_tokens,
    format_dmy,
    format_inr,
    safe_iso_date,
)

HI_NUM_WORDS: dict[str, int] = {
    "शून्य": 0, "जीरो": 0,
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "छह": 6, "छः": 6, "सात": 7, "आठ": 8, "नौ": 9,
    "दस": 10, "ग्यारह": 11, "बारह": 12, "तेरह": 13, "चौदह": 14, "पंद्रह": 15, "पन्द्रह": 15,
    "सोलह": 16, "सत्रह": 17, "अठारह": 18, "उन्नीस": 19,
    "बीस": 20, "इक्कीस": 21, "बाईस": 22, "तेईस": 23, "चौबीस": 24, "पच्चीस": 25,
    "छब्बीस": 26, "सत्ताईस": 27, "अट्ठाईस": 28, "उनतीस": 29,
    "तीस": 30, "इकतीस": 31, "बत्तीस": 32, "तैंतीस": 33, "चौंतीस": 34, "पैंतीस": 35,
    "छत्तीस": 36, "सैंतीस": 37, "अड़तीस": 38, "उनतालीस": 39,
    "चालीस": 40, "इकतालीस": 41, "बयालीस": 42, "तैंतालीस": 43, "चवालीस": 44, "पैंतालीस": 45,
    "पचास": 50, "पचपन": 55, "साठ": 60, "पैंसठ": 65, "सत्तर": 70, "पचहत्तर": 75,
    "अस्सी": 80, "नब्बे": 90,
}

HI_SCALES: dict[str, int] = {
    "सौ": 100,
    "हजार": 1000, "हज़ार": 1000,
    "लाख": 100000,
    "करोड़": 10000000, "करोड": 10000000,
}

HI_MONTHS: dict[str, int] = {
    "जनवरी": 1, "फ़रवरी": 2, "फरवरी": 2, "मार्च": 3, "अप्रैल": 4, "मई": 5,
    "जून": 6, "जुलाई": 7, "अगस्त": 8, "सितंबर": 9, "सितम्बर": 9,
    "अक्टूबर": 10, "अक्तूबर": 10, "नवंबर": 11, "नवम्बर": 11, "दिसंबर": 12, "दिसम्बर": 12,
}


def parse_hindi_number(text: str) -> int | None:
    """Parse Hindi spoken numbers like 'एक लाख बीस हजार' -> 120000."""
    tokens = re.findall(r"[\u0900-\u097F]+|\d+(?:\.\d+)?", text)
    if not tokens:
        return None

    for i in range(len(tokens) - 1):
        if re.fullmatch(r"\d+\.\d+", tokens[i]) and tokens[i + 1] in HI_SCALES:
            return int(round(float(tokens[i]) * HI_SCALES[tokens[i + 1]]))

    typed: list[tuple[str, int]] = []
    started = False
    for tok in tokens:
        if tok in {"और", "रुपये", "रुपया"} and started:
            continue
        if tok in HI_NUM_WORDS:
            typed.append(("num", HI_NUM_WORDS[tok]))
            started = True
        elif tok in HI_SCALES:
            typed.append(("scale", HI_SCALES[tok]))
            started = True
        elif re.fullmatch(r"\d+", tok):
            typed.append(("num", int(tok)))
            started = True
        elif started:
            break

    return combine_indian_number_tokens(typed) if started else None


def extract_hindi_date(text: str) -> ParsedField | None:
    tokens = re.findall(r"[\u0900-\u097F]+|\d+", text)
    for idx, tok in enumerate(tokens):
        if tok in HI_MONTHS:
            month = HI_MONTHS[tok]
            day = parse_hindi_number(" ".join(tokens[max(0, idx - 2) : idx]))
            year = parse_hindi_number(" ".join(tokens[idx + 1 : idx + 6]))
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
                        source="hi_deterministic",
                    )
    return None


def extract_hindi_income(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}
    monthly_m = re.search(r"(?:मासिक\s*आय|महीने\s*की\s*आय|महीना\s*कमाई|मासिक\s*वेतन)\s*([^।.,;\n]+)", text)
    annual_m = re.search(r"(?:वार्षिक\s*आय|सालाना\s*आय|परिवार\s*की\s*आय|आय)\s*([^।.,;\n]+)", text)
    has_separate_annual = bool(
        annual_m and not (monthly_m and monthly_m.start() <= annual_m.start() < monthly_m.end())
    )

    if monthly_m:
        val = parse_hindi_number(monthly_m.group(1))
        if val is not None and 0 <= val <= 10000000:
            out["monthly_income"] = ParsedField("monthly_income", val, format_inr(val), 0.93, "hi_deterministic")
            if not has_separate_annual and val > 0:
                est = val * 12
                out["annual_family_income_suggested"] = ParsedField(
                    field="annual_family_income",
                    value=est,
                    display=format_inr(est),
                    confidence=0.80,
                    source="hi_deterministic_derived",
                    needs_confirmation=True,
                    reason=f"मासिक आय से गणना ({format_inr(val)} × 12)। कृपया पुष्टि करें।",
                )

    if has_separate_annual and annual_m:
        val = parse_hindi_number(annual_m.group(1))
        if val is not None and 0 <= val <= 100000000:
            out["annual_family_income"] = ParsedField(
                "annual_family_income", val, format_inr(val), 0.95, "hi_deterministic"
            )
            out.pop("annual_family_income_suggested", None)

    return out


def extract_hindi_entities(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}

    name_m = re.search(
        r"(?:मेरा\s*नाम|नाम)\s*[:\-]?\s*([^।.,;\n]{2,50}?)(?=\s*(?:है|जन्म|पता|आय|मोबाइल|फोन|ज़िला|जिला|पिता|$))",
        text,
    )
    if name_m:
        val = name_m.group(1).strip(" ,.-:")
        if val:
            out["applicant_name"] = ParsedField("applicant_name", val, val, 0.90, "hi_deterministic")

    parent_m = re.search(
        r"(?:पिता\s*का\s*नाम|माता\s*का\s*नाम|पति\s*का\s*नाम)\s*[:\-]?\s*([^।.,;\n]{2,50}?)(?=\s*(?:है|जन्म|पता|आय|$))",
        text,
    )
    if parent_m:
        val = parent_m.group(1).strip(" ,.-:")
        if val:
            out["parent_or_spouse_name"] = ParsedField("parent_or_spouse_name", val, val, 0.89, "hi_deterministic")

    dob = extract_hindi_date(text)
    if dob:
        out["date_of_birth"] = dob

    out.update(extract_hindi_income(text))

    if any(k in text for k in ["किसान", "खेती", "कृषि"]):
        out["occupation"] = ParsedField("occupation", "Farmer", "किसान (Farmer)", 0.90, "hi_deterministic")
        out["income_source"] = ParsedField("income_source", "Agriculture", "Agriculture", 0.90, "hi_deterministic")
    elif any(k in text for k in ["वेतन", "नौकरी", "शिक्षक"]):
        out["occupation"] = ParsedField("occupation", "Salaried Employee", "वेतनभोगी", 0.86, "hi_deterministic")
        out["income_source"] = ParsedField("income_source", "Salaried", "Salaried", 0.86, "hi_deterministic")
    elif any(k in text for k in ["व्यापार", "दुकान", "व्यवसाय"]):
        out["occupation"] = ParsedField("occupation", "Self-Employed", "स्वरोजगार", 0.88, "hi_deterministic")
        out["income_source"] = ParsedField("income_source", "Self-Employed", "Self-Employed", 0.88, "hi_deterministic")
    elif any(k in text for k in ["मजदूरी", "दिहाड़ी"]):
        out["occupation"] = ParsedField("occupation", "Daily Wage Worker", "दिहाड़ी मजदूर", 0.90, "hi_deterministic")
        out["income_source"] = ParsedField("income_source", "Daily Wage", "Daily Wage", 0.90, "hi_deterministic")

    addr_m = re.search(r"(?:पता)\s*[:\-]?\s*([^।\n]{5,140}?)(?=\s*(?:है|आय|मोबाइल|फोन|पिन|$))", text)
    if addr_m:
        val = addr_m.group(1).strip(" ,.-:")
        if val:
            out["address"] = ParsedField("address", val, val, 0.85, "hi_deterministic")

    if "छात्रवृत्ति" in text:
        out["purpose"] = ParsedField("purpose", "College Scholarship", "छात्रवृत्ति", 0.90, "hi_deterministic")

    return out
