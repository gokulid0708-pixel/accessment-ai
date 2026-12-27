"""Tamil deterministic parser for spoken numbers, sandhi compounds, dates, and form entities.

Supports natural Tamil & spoken colloquial variants such as:
- "என் பிறந்த தேதி பன்னிரண்டு ஜனவரி இரண்டாயிரத்து எட்டு" -> 2008-01-12 (12/01/2008)
- "என்னுடைய வருட வருமானம் ஒரு லட்சத்து இருபதாயிரம்" -> 120000 (₹1,20,000)
"""

from __future__ import annotations

import re

from app.services.parsers.common import (
    ParsedField,
    format_dmy,
    format_inr,
    safe_iso_date,
)

TA_MONTHS: dict[str, int] = {
    "ஜனவரி": 1, "ஜன": 1,
    "பிப்ரவரி": 2, "பிப்": 2,
    "மார்ச்": 3,
    "ஏப்ரல்": 4, "ஏப்": 4,
    "மே": 5,
    "ஜூன்": 6, "ஜுன்": 6,
    "ஜூலை": 7, "ஜுலை": 7,
    "ஆகஸ்ட்": 8, "ஆக": 8,
    "செப்டம்பர்": 9, "செப்": 9,
    "அக்டோபர்": 10, "அக்": 10,
    "நவம்பர்": 11, "நவ": 11,
    "டிசம்பர்": 12, "டிச": 12,
}

# Tamil base numbers (longest-first matching handles sandhi compounds cleanly!)
TA_UNITS: dict[str, int] = {
    "பூஜ்ஜியம்": 0, "சைபர்": 0,
    "ஒன்று": 1, "ஒரு": 1, "ஒண்ணு": 1, "ஓர்": 1,
    "இரண்டு": 2, "இரு": 2, "ரெண்டு": 2, "இரண்டா": 2,
    "மூன்று": 3, "மூணு": 3, "மு": 3,
    "நான்கு": 4, "நாலு": 4, "நால்": 4,
    "ஐந்து": 5, "அஞ்சு": 5, "ஐ": 5,
    "ஆறு": 6,
    "ஏழு": 7,
    "எட்டு": 8,
    "ஒன்பது": 9, "ஒம்போது": 9,
    "பத்து": 10,
    "பதினொன்று": 11, "பதினொண்ணு": 11,
    "பன்னிரண்டு": 12, "பன்னிரெண்டு": 12, "பண்ணிரெண்டு": 12, "பன்னண்டு": 12,
    "பதிமூன்று": 13, "பதிமூணு": 13,
    "பதினான்கு": 14, "பதிநாலு": 14,
    "பதினைந்து": 15, "பதினஞ்சு": 15,
    "பதினாறு": 16,
    "பதினேழு": 17,
    "பதினெட்டு": 18,
    "பத்தொன்பது": 19,
    "இருபது": 20, "இருபத்தி": 20, "இருபத்து": 20, "இருபத": 20,
    "முப்பது": 30, "முப்பத்தி": 30, "முப்பத்து": 30, "முப்பத": 30,
    "நாற்பது": 40, "நாற்பத்தி": 40, "நாற்பத்து": 40, "நாப்பத": 40, "நாப்பது": 40,
    "ஐம்பது": 50, "ஐம்பத்தி": 50, "ஐம்பத்து": 50, "அம்பது": 50, "அம்பத": 50, "ஐம்பத": 50,
    "அறுபது": 60, "அறுபத்தி": 60, "அறுபத்து": 60, "அறுபத": 60,
    "எழுபது": 70, "எழுபத்தி": 70, "எழுபத்து": 70, "எழுபத": 70,
    "எண்பது": 80, "எண்பத்தி": 80, "எண்பத்து": 80, "என்பத": 80, "என்பது": 80,
    "தொண்ணூறு": 90, "தொண்ணூத்தி": 90, "தொண்ணூற்று": 90,
}

# Precomputed Tamil hundred/thousand/lakh/crore stems (longest first for sandhi splitting!)
TA_COMPOUND_THOUSANDS: dict[str, int] = {
    "தொண்ணூறாயிரம்": 90000, "தொண்ணூறாயிரத்து": 90000,
    "எண்பதாயிரம்": 80000, "எண்பதாயிரத்து": 80000,
    "எழுபதாயிரம்": 70000, "எழுபதாயிரத்து": 70000,
    "அறுபதாயிரம்": 60000, "அறுபதாயிரத்து": 60000,
    "ஐம்பதாயிரம்": 50000, "ஐம்பதாயிரத்து": 50000, "அம்பதாயிரம்": 50000,
    "நாற்பதாயிரம்": 40000, "நாற்பதாயிரத்து": 40000, "நாப்பதாயிரம்": 40000,
    "முப்பதாயிரம்": 30000, "முப்பதாயிரத்து": 30000,
    "இருபதாயிரம்": 20000, "இருபதாயிரத்து": 20000, "இருபத்தாயிரம்": 20000, "இருபதா": 20000,
    "பதினைந்தாயிரம்": 15000, "பதினஞ்சாயிரம்": 15000,
    "பத்தாயிரம்": 10000, "பத்தாயிரத்து": 10000,
    "ஒன்பதாயிரம்": 9000, "ஒன்பதாயிரத்து": 9000,
    "எட்டாயிரம்": 8000, "எட்டாயிரத்து": 8000,
    "ஏழாயிரம்": 7000, "ஏழாயிரத்து": 7000,
    "ஆறாயிரம்": 6000, "ஆறாயிரத்து": 6000,
    "ஐயாயிரம்": 5000, "ஐயாயிரத்து": 5000, "அஞ்சாயிரம்": 5000,
    "நாலாயிரம்": 4000, "நாலாயிரத்து": 4000, "நான்காயிரம்": 4000,
    "மூவாயிரம்": 3000, "மூவாயிரத்து": 3000, "மூணாயிரம்": 3000,
    "இரண்டாயிரத்து": 2000, "இரண்டாயிரத்தி": 2000, "இரண்டாயிரம்": 2000, "ரெண்டாயிரத்து": 2000, "ரெண்டாயிரம்": 2000,
    "ஆயிரத்து": 1000, "ஆயிரத்தி": 1000, "ஆயிரம்": 1000, "ஓராயிரம்": 1000,
}

TA_COMPOUND_HUNDREDS: dict[str, int] = {
    "தொள்ளாயிரத்து": 900, "தொள்ளாயிரத்தி": 900, "தொள்ளாயிரம்": 900,
    "எண்ணூற்று": 800, "எண்ணூத்தி": 800, "எண்ணூறு": 800,
    "எழுநூற்று": 700, "எழுநூத்தி": 700, "எழுநூறு": 700,
    "அறுநூற்று": 600, "அறுநூத்தி": 600, "அறுநூறு": 600,
    "ஐந்நூற்று": 500, "ஐநூற்று": 500, "ஐந்நூறு": 500, "ஐநூறு": 500,
    "நானூற்று": 400, "நானூத்தி": 400, "நானூறு": 400,
    "முந்நூற்று": 300, "முன்னூற்று": 300, "முந்நூறு": 300, "முன்னூறு": 300,
    "இருநூற்று": 200, "இருநூத்தி": 200, "இருநூறு": 200,
    "நூற்று": 100, "நூத்தி": 100, "நூறு": 100,
}

TA_SCALES: dict[str, int] = {
    "கோடி": 10000000, "கோடியே": 10000000,
    "லட்சத்து": 100000, "லட்சத்தி": 100000, "லட்சம்": 100000, "இலட்சத்து": 100000, "இலட்சம்": 100000, "லச்சம்": 100000,
    "ஆயிரத்து": 1000, "ஆயிரத்தி": 1000, "ஆயிரம்": 1000,
}


def _parse_single_tamil_token(tok: str) -> tuple[str, int] | None:
    """Classify a single Tamil word (or compound word) into ('abs'|'num'|'scale', value)."""
    if tok.isdigit():
        return ("num", int(tok))
    if tok in TA_SCALES:
        return ("scale", TA_SCALES[tok])
    if tok in TA_COMPOUND_THOUSANDS:
        return ("abs", TA_COMPOUND_THOUSANDS[tok])
    if tok in TA_COMPOUND_HUNDREDS:
        return ("abs", TA_COMPOUND_HUNDREDS[tok])
    if tok in TA_UNITS:
        return ("num", TA_UNITS[tok])

    # Handle glued tens+units like "இருபத்தைந்து" -> 20 + 5, "முப்பத்திரண்டு" -> 30 + 2
    for prefix, base in sorted(TA_UNITS.items(), key=lambda kv: -len(kv[0])):
        if base in {20, 30, 40, 50, 60, 70, 80, 90} and tok.startswith(prefix) and len(tok) > len(prefix):
            rest = tok[len(prefix) :].lstrip("த்")
            # Try direct match on rest
            if rest in TA_UNITS and 1 <= TA_UNITS[rest] <= 9:
                return ("abs", base + TA_UNITS[rest])
            for unit_k, unit_v in TA_UNITS.items():
                if 1 <= unit_v <= 9 and tok.endswith(unit_k):
                    return ("abs", base + unit_v)

    # Handle glued number+thousand like "பதினெட்டாயிரம்" or "இருபத்தஞ்சாயிரம்"
    if tok.endswith(("ஆயிரம்", "ஆயிரத்து", "ஆயிரத்தி", "யிரம்", "யிரத்து")):
        stem = re.sub(r"(?:ஆயிரம்|ஆயிரத்து|ஆயிரத்தி|யிரம்|யிரத்து)$", "", tok)
        if stem in TA_UNITS:
            return ("abs", TA_UNITS[stem] * 1000)

    return None


def parse_tamil_number(text: str) -> int | None:
    """Parse Tamil spoken number phrases such as 'ஒரு லட்சத்து இருபதாயிரம்' -> 120000."""
    tokens = re.findall(r"[\u0B80-\u0BFF]+|\d+(?:\.\d+)?", text)
    if not tokens:
        return None

    # Handle decimal + scale e.g. "1.5 லட்சம்"
    for i in range(len(tokens) - 1):
        if re.fullmatch(r"\d+\.\d+", tokens[i]) and tokens[i + 1] in TA_SCALES:
            return int(round(float(tokens[i]) * TA_SCALES[tokens[i + 1]]))

    total = 0
    current = 0
    started = False

    for tok in tokens:
        classified = _parse_single_tamil_token(tok)
        if not classified:
            if started:
                break
            continue
        kind, val = classified
        started = True
        if kind == "scale":
            mult = current if current else 1
            total += mult * val
            current = 0
        elif kind == "abs":
            # e.g. "இருபதாயிரம்" (20000) or "இரண்டாயிரத்து" (2000)
            total += val
        elif kind == "num":
            # Avoid accidentally adding two independent words? For tens+unit ("இருபத்து ஐந்து"), sum cleanly!
            current += val

    if not started:
        return None
    return total + current


def extract_tamil_date(text: str) -> ParsedField | None:
    tokens = re.findall(r"[\u0B80-\u0BFF]+|\d+", text)
    for idx, tok in enumerate(tokens):
        if tok in TA_MONTHS:
            month = TA_MONTHS[tok]
            # Day appears before month in Tamil ("பன்னிரண்டு ஜனவரி இரண்டாயிரத்து எட்டு")
            day_tokens = tokens[max(0, idx - 3) : idx]
            day = parse_tamil_number(" ".join(day_tokens))
            # Support trailing "ஜனவரி 12 2008" fallback
            year_tokens = tokens[idx + 1 : idx + 7]
            if (day is None or not (1 <= day <= 31)) and year_tokens:
                cand = parse_tamil_number(year_tokens[0])
                if cand and 1 <= cand <= 31:
                    day = cand
                    year_tokens = year_tokens[1:]
            year = parse_tamil_number(" ".join(year_tokens)) if year_tokens else None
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
                        source="ta_deterministic",
                    )
    return None


def extract_tamil_income(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}
    monthly_m = re.search(r"(?:மாத\s*வருமானம்|மாதாந்திர\s*வருமானம்|மாத\s*சம்பளம்|மாதம்)\s*([^\.,;\n]+)", text)
    annual_m = re.search(r"(?:வருட\s*வருமானம்|ஆண்டு\s*வருமானம்|வருடாந்திர\s*வருமானம்|வருமானம்)\s*([^\.,;\n]+)", text)
    has_separate_annual = bool(
        annual_m and not (monthly_m and monthly_m.start() <= annual_m.start() < monthly_m.end())
    )

    if monthly_m:
        val = parse_tamil_number(monthly_m.group(1))
        if val is not None and 0 <= val <= 10000000:
            out["monthly_income"] = ParsedField(
                field="monthly_income",
                value=val,
                display=format_inr(val),
                confidence=0.93,
                source="ta_deterministic",
            )
            if not has_separate_annual and val > 0:
                est = val * 12
                out["annual_family_income_suggested"] = ParsedField(
                    field="annual_family_income",
                    value=est,
                    display=format_inr(est),
                    confidence=0.80,
                    source="ta_deterministic_derived",
                    needs_confirmation=True,
                    reason=f"மாத வருமானத்திலிருந்து கணக்கிடப்பட்டது ({format_inr(val)} × 12). உறுதிப்படுத்தவும்.",
                )

    if has_separate_annual and annual_m:
        val = parse_tamil_number(annual_m.group(1))
        if val is not None and 0 <= val <= 100000000:
            out["annual_family_income"] = ParsedField(
                field="annual_family_income",
                value=val,
                display=format_inr(val),
                confidence=0.95,
                source="ta_deterministic",
            )
            out.pop("annual_family_income_suggested", None)

    return out


def extract_tamil_entities(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}

    # Name: "என் பெயர் கவிதா சுந்தரம்" / "என்னுடைய பெயர் ..."
    name_m = re.search(
        r"(?:என்\s*பெயர்|என்னுடைய\s*பெயர்|பெயர்)\s*[:\-]?\s*([^\.,;\n]{2,50}?)(?=\s*(?:பிறந்த|வயது|முகவரி|மாவட்டம்|வருமானம்|தொலைபேசி|கைபேசி|தந்தை|அப்பா|அம்மா|$))",
        text,
    )
    if name_m:
        val = name_m.group(1).strip(" ,.-:")
        if val:
            out["applicant_name"] = ParsedField("applicant_name", val, val, 0.90, "ta_deterministic")

    # Parent / spouse name
    parent_m = re.search(
        r"(?:தந்தை\s*பெயர்|தாயார்\s*பெயர்|அப்பா\s*பெயர்|அம்மா\s*பெயர்|துணைவர்\s*பெயர்)\s*[:\-]?\s*([^\.,;\n]{2,50}?)(?=\s*(?:பிறந்த|முகவரி|மாவட்டம்|வருமானம்|$))",
        text,
    )
    if parent_m:
        val = parent_m.group(1).strip(" ,.-:")
        if val:
            out["parent_or_spouse_name"] = ParsedField("parent_or_spouse_name", val, val, 0.89, "ta_deterministic")

    # Date of birth
    dob = extract_tamil_date(text)
    if dob:
        out["date_of_birth"] = dob

    # Income
    out.update(extract_tamil_income(text))

    # Occupation & income_source
    if any(k in text for k in ["விவசாயி", "விவசாயம்"]):
        out["occupation"] = ParsedField("occupation", "Farmer", "விவசாயி (Farmer)", 0.90, "ta_deterministic")
        out["income_source"] = ParsedField("income_source", "Agriculture", "Agriculture", 0.90, "ta_deterministic")
    elif any(k in text for k in ["சம்பளம்", "அலுவலகம்", "ஆசிரியர்", "வேலை"]):
        out["occupation"] = ParsedField("occupation", "Salaried Employee", "சம்பள பணியாளர்", 0.86, "ta_deterministic")
        out["income_source"] = ParsedField("income_source", "Salaried", "Salaried", 0.86, "ta_deterministic")
    elif any(k in text for k in ["வியாபாரம்", "கடை", "சுயதொழில்"]):
        out["occupation"] = ParsedField("occupation", "Self-Employed", "சுயதொழில்", 0.88, "ta_deterministic")
        out["income_source"] = ParsedField("income_source", "Self-Employed", "Self-Employed", 0.88, "ta_deterministic")
    elif any(k in text for k in ["கூலி", "தினக்கூலி"]):
        out["occupation"] = ParsedField("occupation", "Daily Wage Worker", "தினக்கூலி", 0.90, "ta_deterministic")
        out["income_source"] = ParsedField("income_source", "Daily Wage", "Daily Wage", 0.90, "ta_deterministic")

    # Address
    addr_m = re.search(r"(?:முகவரி)\s*[:\-]?\s*([^\.\n]{5,140}?)(?=\s*(?:வருமானம்|கைபேசி|தொலைபேசி|பின்கோடு|பின்\s*கோடு|நோக்கம்|$))", text)
    if addr_m:
        val = addr_m.group(1).strip(" ,.-:")
        if val:
            out["address"] = ParsedField("address", val, val, 0.86, "ta_deterministic")

    # Purpose
    if "உதவித்தொகை" in text:
        out["purpose"] = ParsedField("purpose", "College Scholarship", "கல்வி உதவித்தொகை", 0.90, "ta_deterministic")
    elif "ஓய்வூதியம்" in text:
        out["purpose"] = ParsedField("purpose", "Old Age Pension", "முதியோர் ஓய்வூதியம்", 0.88, "ta_deterministic")

    return out
