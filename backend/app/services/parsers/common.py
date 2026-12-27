"""Shared utilities, types, formatting, and Indian-number combiners for TA/EN/HI parsers."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any

# Common Indian states and major districts for deterministic recognition
INDIAN_STATES = [
    "Tamil Nadu", "Kerala", "Karnataka", "Andhra Pradesh", "Telangana",
    "Maharashtra", "Delhi", "Gujarat", "Rajasthan", "Uttar Pradesh",
    "Madhya Pradesh", "West Bengal", "Bihar", "Odisha", "Punjab", "Haryana",
]

TAMIL_NADU_DISTRICTS: list[tuple[str, list[str]]] = [
    ("Coimbatore", ["coimbatore", "kovai", "கோயம்புத்தூர்", "கோவை", "कोयंबटूर"]),
    ("Chennai", ["chennai", "madras", "சென்னை", "चेन्नई"]),
    ("Madurai", ["madurai", "மதுரை", "मदुरै"]),
    ("Tiruchirappalli", ["tiruchirappalli", "trichy", "திருச்சி", "திருச்சிராப்பள்ளி", "तिरुचिरापल्ली"]),
    ("Salem", ["salem", "சேலம்", "सेलम"]),
    ("Erode", ["erode", "ஈரோடு", "इरोड"]),
    ("Tiruppur", ["tiruppur", "tirupur", "திருப்பூர்", "तिरुपुर"]),
    ("Tirunelveli", ["tirunelveli", "nellai", "திருநெல்வேலி", "நெல்லை", "तिरुनेलवेली"]),
    ("Vellore", ["vellore", "வேலூர்", "वेल्लोर"]),
    ("Thanjavur", ["thanjavur", "tanjore", "தஞ்சாவூர்", "தஞ்சை", "तंजावुर"]),
    ("Kanyakumari", ["kanyakumari", "nagercoil", "கன்னியாகுமரி", "நாகர்கோவில்", "कन्याकुमारी"]),
    ("Dindigul", ["dindigul", "திண்டுக்கல்", "डिंडीगुल"]),
    ("Kanchipuram", ["kanchipuram", "kanchee", "காஞ்சிபுரம்", "कांचीपुरम"]),
    ("Cuddalore", ["cuddalore", "கடலூர்", "कडलोर"]),
    ("Karur", ["karur", "கரூர்", "करूर"]),
    ("Namakkal", ["namakkal", "நாமக்கல்", "नामक्कल"]),
    ("Thoothukudi", ["thoothukudi", "tuticorin", "தூத்துக்குடி", "तूतीकोरिन"]),
    ("Chengalpattu", ["chengalpattu", "செங்கல்பட்டு", "चेंगलपट्टू"]),
    ("Villupuram", ["villupuram", "விழுப்புரம்"]),
    ("Sivaganga", ["sivaganga", "சிவகங்கை"]),
    ("Krishnagiri", ["krishnagiri", "கிருஷ்ணகிரி"]),
    ("Dharmapuri", ["dharmapuri", "தர்மபுரி"]),
    ("Tiruvannamalai", ["tiruvannamalai", "திருவண்ணாமலை"]),
    ("Theni", ["theni", "தேனி"]),
    ("Nagapattinam", ["nagapattinam", "நாகப்பட்டினம்"]),
    ("Pudukkottai", ["pudukkottai", "புதுக்கோட்டை"]),
    ("Ramanathapuram", ["ramanathapuram", "ராமநாதபுரம்"]),
    ("Virudhunagar", ["virudhunagar", "விருதுநகர்"]),
    ("Nilgiris", ["nilgiris", "ooty", "நீலகிரி", "ஊட்டி"]),
    ("Bengaluru", ["bengaluru", "bangalore", "பெங்களூர்", "बेंगलुरु"]),
    ("Mumbai", ["mumbai", "मुंबई"]),
    ("New Delhi", ["new delhi", "नई दिल्ली"]),
    ("Hyderabad", ["hyderabad", "हैदराबाद"]),
    ("Kochi", ["kochi", "cochin", "கொச்சி"]),
]

PIN_RE = re.compile(r"(?<!\d)([1-9]\d{5})(?!\d)")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?91)?([6-9]\d{9})(?!\d)")
ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4})[-/](\d{1,2})[-/](\d{1,2})(?!\d)")
DMY_DATE_RE = re.compile(r"(?<!\d)(\d{1,2})[./-](\d{1,2})[./-](\d{4})(?!\d)")


@dataclass
class ParsedField:
    field: str
    value: Any
    display: str
    confidence: float
    source: str  # e.g. "ta_deterministic", "en_deterministic", "hi_deterministic", "llm_fallback"
    needs_confirmation: bool = False
    reason: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


def format_inr(amount: int | float) -> str:
    """Format a number using Indian numbering system (e.g. 120000 -> ₹1,20,000)."""
    val = int(round(amount))
    negative = val < 0
    s = str(abs(val))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted = ",".join(reversed(groups)) + "," + last3
    return f"{'-' if negative else ''}₹{formatted}"


def format_dmy(iso_str: str) -> str:
    """Convert YYYY-MM-DD to DD/MM/YYYY for Indian user display."""
    m = ISO_DATE_RE.fullmatch(str(iso_str).strip())
    if not m:
        return str(iso_str)
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return f"{d:02d}/{mo:02d}/{y:04d}"


def safe_iso_date(day: int, month: int, year: int) -> str | None:
    if year < 1900 or year > date.today().year + 1:
        return None
    if not (1 <= month <= 12 and 1 <= day <= 31):
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def detect_utterance_languages(text: str, preferred_lang: str = "en") -> list[str]:
    """Detect all languages present in a (possibly code-mixed) sentence, ordered by relevance."""
    has_ta = any("\u0B80" <= c <= "\u0BFF" for c in text)
    has_hi = any("\u0900" <= c <= "\u097F" for c in text)
    has_latin = any("a" <= c.lower() <= "z" for c in text)

    langs: list[str] = []
    if has_ta:
        langs.append("ta")
    if has_hi:
        langs.append("hi")
    if has_latin or not langs:
        langs.append("en")

    # Prioritize preferred language if present
    if preferred_lang in langs:
        langs.remove(preferred_lang)
        langs.insert(0, preferred_lang)
    return langs


def detect_correction_intent(text: str) -> bool:
    """Detect whether the user is asking to correct/change a previously entered field."""
    lower = text.lower()
    markers = (
        "change ", "correct ", "update ", "replace ", "not ", "instead of", "actually ",
        "sorry ", "fix ", "edit ",
        "மாற்று", "திருத்து", "தவறு", "இல்லை", "அல்ல",
        "बदलो", "बदलना", "सही करो", "गलत", "नहीं", "अपडेट",
    )
    return any(m in lower for m in markers)


def extract_phone_common(text: str) -> ParsedField | None:
    # Collapse spaces/hyphens only inside digit runs so phone numbers split across speech chunks still match
    compact = re.sub(r"(\d)[\s\-]+(\d)", r"\1\2", text)
    compact = re.sub(r"(\d)[\s\-]+(\d)", r"\1\2", compact)
    compact = re.sub(r"(\d)[\s\-]+(\d)", r"\1\2", compact)
    # Strip trailing/leading word-boundary issue when adjacent to letters (e.g., "mobile9876543210")
    no_sep = re.sub(r"[\s\-]", "", text)
    m = PHONE_RE.search(compact) or PHONE_RE.search(no_sep)
    if m:
        digits = m.group(1)
        return ParsedField(
            field="mobile_number",
            value=digits,
            display=digits,
            confidence=0.96,
            source="common_deterministic",
        )
    return None


def extract_pin_code(text: str) -> ParsedField | None:
    # Avoid matching substrings of 10-digit phone numbers
    phone_cleaned = re.sub(r"(?<!\d)(?:\+?91[\s\-]?)?[6-9][\d\s\-]{8,12}\d(?!\d)", " ", text)
    # Prefer explicit PIN context first
    pin_ctx = re.search(
        r"(?:pin\s*code|pincode|pin|postal|zip|அஞ்சல்\s*குறியீடு|பின்\s*கோடு|பின்கோடு|पिन\s*कोड|पिन)\s*[:\-]?\s*(\d{3}\s*\d{3})",
        phone_cleaned,
        re.IGNORECASE,
    )
    if pin_ctx:
        pin = re.sub(r"\s+", "", pin_ctx.group(1))
        if PIN_RE.fullmatch(pin):
            return ParsedField(
                field="pin_code",
                value=pin,
                display=pin,
                confidence=0.97,
                source="common_deterministic",
            )
    # Fallback standalone 6-digit Indian PIN code (starts 1-8)
    m = re.search(r"(?<!\d)([1-8]\d{5})(?!\d)", phone_cleaned)
    if m:
        pin = m.group(1)
        # Skip common income figures like 120000, 150000, 200000, 250000
        if not pin.endswith("000") and not pin.endswith("0000"):
            return ParsedField(
                field="pin_code",
                value=pin,
                display=pin,
                confidence=0.78,
                source="common_deterministic",
                needs_confirmation=True,
                reason="Detected 6-digit number as PIN code; please confirm.",
            )
    return None


def extract_district_and_state(text: str) -> dict[str, ParsedField]:
    out: dict[str, ParsedField] = {}
    lower = text.lower()
    for canonical, aliases in TAMIL_NADU_DISTRICTS:
        for alias in aliases:
            if alias.lower() in lower:
                out["district"] = ParsedField(
                    field="district",
                    value=canonical,
                    display=canonical,
                    confidence=0.93,
                    source="common_deterministic",
                )
                break
        if "district" in out:
            break

    state_aliases = {
        "Tamil Nadu": ["tamil nadu", "tamilnadu", "தமிழ்நாடு", "தமிழ் நாடு", "तमिलनाडु"],
        "Kerala": ["kerala", "கேரளா", "केरल"],
        "Karnataka": ["karnataka", "கர்நாடகா", "कर्नाटक"],
        "Andhra Pradesh": ["andhra pradesh", "andhra", "ஆந்திரா", "आंध्र प्रदेश"],
        "Telangana": ["telangana", "தெலங்கானா", "तेलंगाना"],
        "Maharashtra": ["maharashtra", "महाराष्ट्र"],
        "Delhi": ["delhi", "டெல்லி", "दिल्ली"],
    }
    for st, aliases in state_aliases.items():
        if any(a in lower for a in aliases):
            out["state"] = ParsedField(
                field="state",
                value=st,
                display=st,
                confidence=0.94,
                source="common_deterministic",
            )
            break
    return out


def extract_numeric_date(text: str) -> ParsedField | None:
    iso = ISO_DATE_RE.search(text)
    if iso:
        y, mo, d = int(iso.group(1)), int(iso.group(2)), int(iso.group(3))
        norm = safe_iso_date(d, mo, y)
        if norm:
            return ParsedField(
                field="date_of_birth",
                value=norm,
                display=format_dmy(norm),
                confidence=0.96,
                source="common_deterministic",
            )
    dmy = DMY_DATE_RE.search(text)
    if dmy:
        d, mo, y = int(dmy.group(1)), int(dmy.group(2)), int(dmy.group(3))
        norm = safe_iso_date(d, mo, y)
        if norm:
            return ParsedField(
                field="date_of_birth",
                value=norm,
                display=format_dmy(norm),
                confidence=0.95,
                source="common_deterministic",
            )
    return None


def combine_indian_number_tokens(tokens: list[tuple[str, int]]) -> int | None:
    """Combine classified number tokens [('num', 1), ('scale', 100000), ('num', 20), ('scale', 1000)] -> 120000."""
    if not tokens:
        return None
    total = 0
    current = 0
    seen = False
    for kind, val in tokens:
        seen = True
        if kind == "num":
            current += val
        elif kind == "scale":
            if val == 100:
                current = (current if current else 1) * 100
            else:
                total += (current if current else 1) * val
                current = 0
    if not seen:
        return None
    return total + current
