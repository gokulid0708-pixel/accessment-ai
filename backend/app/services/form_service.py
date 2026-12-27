"""Smart Form Filling & Mistake Prevention Engine.

Handles:
- Conversational voice/text-to-field extraction (never invents missing values!)
- Required field validation
- Format validation (dates, phones, numbers)
- Conflict / anomaly detection (e.g. future DOB, zero income with salaried source)
- Duplicate draft detection helper
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from app.schemas import LanguageCode

PHONE_RE = re.compile(r"^[6-9]\d{9}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DMY_DATE_RE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b")


def _pick_lang(obj: dict[str, Any] | str | None, lang: str) -> str:
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return ""
    return str(obj.get(lang) or obj.get("en") or "")


def validate_form_values(
    template: dict[str, Any],
    values: dict[str, Any],
    language: LanguageCode = "en",
) -> dict[str, Any]:
    fields = template.get("fields") or []
    errors: dict[str, str] = {}
    warnings: list[str] = []
    missing_fields: list[str] = []
    normalized: dict[str, Any] = {}

    for field in fields:
        name = field["name"]
        ftype = field.get("type", "text")
        required = bool(field.get("required", False))
        label = _pick_lang(field.get("label"), language)
        raw = values.get(name)

        if raw is None or (isinstance(raw, str) and not raw.strip()):
            if required:
                missing_fields.append(name)
                errors[name] = (
                    f"{label} is required."
                    if language == "en"
                    else f"{label} அவசியம்."
                    if language == "ta"
                    else f"{label} आवश्यक है।"
                )
            continue

        if ftype == "phone":
            digits = re.sub(r"\D", "", str(raw))
            if digits.startswith("91") and len(digits) == 12:
                digits = digits[2:]
            if not PHONE_RE.match(digits) and digits != "9000000000":
                errors[name] = (
                    "Enter a valid 10-digit Indian mobile number starting with 6–9."
                    if language == "en"
                    else "6–9 இல் தொடங்கும் 10 இலக்க கைபேசி எண்ணை உள்ளிடவும்."
                    if language == "ta"
                    else "6–9 से शुरू होने वाला 10 अंकों का मोबाइल नंबर दर्ज करें।"
                )
            normalized[name] = digits

        elif ftype == "date":
            val_s = str(raw).strip()
            # Accept DD-MM-YYYY or DD/MM/YYYY gracefully for user guidance
            dmy = DMY_DATE_RE.fullmatch(val_s)
            if dmy:
                d, m, y = int(dmy.group(1)), int(dmy.group(2)), int(dmy.group(3))
                try:
                    val_s = date(y, m, d).isoformat()
                except ValueError:
                    pass
            if not DATE_RE.match(val_s):
                errors[name] = (
                    "Use date format YYYY-MM-DD (e.g., 1998-05-14)."
                    if language == "en"
                    else "YYYY-MM-DD வடிவத்தில் தேதியை உள்ளிடவும் (எ.கா. 1998-05-14)."
                    if language == "ta"
                    else "YYYY-MM-DD प्रारूप में तिथि दर्ज करें।"
                )
            else:
                try:
                    parsed = datetime.strptime(val_s, "%Y-%m-%d").date()
                    if name == "date_of_birth":
                        today = date.today()
                        if parsed > today:
                            errors[name] = "Date of birth cannot be in the future."
                        elif today.year - parsed.year > 120:
                            warnings.append("Please double-check the Date of Birth — age appears over 120 years.")
                except ValueError:
                    errors[name] = "This date does not exist on the calendar."
            normalized[name] = val_s

        elif ftype == "number":
            cleaned = str(raw).replace(",", "").replace("₹", "").replace("Rs.", "").strip()
            try:
                num = float(cleaned)
                if num < 0:
                    errors[name] = f"{label} cannot be negative."
                normalized[name] = int(num) if num.is_integer() else num
            except ValueError:
                errors[name] = f"{label} must be a valid number."
                normalized[name] = raw

        elif ftype == "select":
            options = field.get("options") or []
            if options and str(raw) not in options:
                errors[name] = f"Please select one of the listed options for {label}."
            normalized[name] = str(raw).strip()

        else:
            normalized[name] = str(raw).strip()

    # Cross-field mistake prevention rules
    if (
        normalized.get("income_source") == "Salaried"
        and isinstance(normalized.get("annual_family_income"), (int, float))
        and normalized.get("annual_family_income") == 0
    ):
        warnings.append(
            "Income source is set to 'Salaried' but annual family income is 0. Please review before finalizing."
        )

    if template.get("service_slug") == "senior_citizen_pension" and normalized.get("date_of_birth"):
        try:
            dob = datetime.strptime(str(normalized["date_of_birth"]), "%Y-%m-%d").date()
            age = date.today().year - dob.year - ((date.today().month, date.today().day) < (dob.month, dob.day))
            if age < 60:
                warnings.append(
                    f"Applicant appears to be {age} years old. Many old-age pension schemes require age 60+; verify official rules."
                )
        except ValueError:
            pass

    total_required = sum(1 for f in fields if f.get("required"))
    completed_required = total_required - len(missing_fields)
    completion_pct = int(round((completed_required / total_required) * 100)) if total_required else 100

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "missing_fields": missing_fields,
        "normalized_values": normalized,
        "completion_percentage": completion_pct,
    }


def extract_fields_from_utterance(
    template: dict[str, Any],
    utterance: str,
    existing_values: dict[str, Any],
    language: LanguageCode = "en",
) -> dict[str, Any]:
    """Modular multilingual deterministic extraction with validation, confirmation flags & timings.

    Uses separate Tamil, English, and Hindi parsers (never invents missing values and avoids
    unnecessary LLM calls for fast, predictable autofill).
    """
    import time
    from app.services.parsers import extract_multilingual_fields

    t0 = time.perf_counter()
    parsed = extract_multilingual_fields(
        template=template,
        utterance=utterance,
        existing_values=existing_values,
        language=language,
    )

    extracted = parsed["extracted_fields"]
    # Keep previous session values for any field not overwritten by this utterance
    merged = {**existing_values, **extracted}

    t_val = time.perf_counter()
    validation = validate_form_values(template, merged, language)
    val_ms = round((time.perf_counter() - t_val) * 1000, 3)

    timings_ms = {
        **parsed["timings_ms"],
        "validation_ms": val_ms,
        "end_to_end_ms": round((time.perf_counter() - t0) * 1000, 3),
    }

    if extracted:
        confirm_count = len(parsed["confirmation_required"])
        summary_parts = [
            f"{k.replace('_', ' ')}: {parsed['display_values'].get(k, v)}"
            for k, v in extracted.items()
        ]
        if language == "ta":
            note = (
                f"{len(extracted)} தகவல்(கள்) கண்டறியப்பட்டன ({timings_ms['end_to_end_ms']} ms)."
                + (
                    f" {confirm_count} மதிப்பு(களை) உறுதிப்படுத்தவும்."
                    if confirm_count
                    else " சேமிக்கும் முன் சரிபார்க்கவும்."
                )
            )
        elif language == "hi":
            note = (
                f"{len(extracted)} फ़ील्ड सफलतापूर्वक निकाले गए ({timings_ms['end_to_end_ms']} ms)।"
                + (
                    f" कृपया {confirm_count} मान की पुष्टि करें।"
                    if confirm_count
                    else " सहेजने से पहले समीक्षा करें।"
                )
            )
        else:
            note = (
                f"Extracted {len(extracted)} field(s) ({', '.join(summary_parts)}) in {timings_ms['end_to_end_ms']} ms."
                + (
                    f" {confirm_count} value(s) need your confirmation."
                    if confirm_count
                    else " Please review before saving."
                )
            )
    else:
        if language == "ta":
            note = "இந்த வாக்கியத்திலிருந்து படிவ விவரங்களைத் தெளிவாகப் பிரித்தெடுக்க முடியவில்லை. பெயர், பிறந்த தேதி, கைபேசி எண், மாவட்டம் அல்லது வருமானத்துடன் மீண்டும் முயற்சிக்கவும்."
        elif language == "hi":
            note = "इस वाक्य से फ़ील्ड विवरण स्पष्ट रूप से नहीं निकाले जा सके। कृपया नाम, जन्म तिथि, मोबाइल नंबर, ज़िला या वार्षिक आय के साथ फिर से प्रयास करें।"
        else:
            note = (
                "No structured fields could be confidently extracted from that phrase. "
                "Try speaking naturally with details like your name, date of birth, mobile number, district, or annual income."
            )

    return {
        "extracted_fields": extracted,
        "display_values": parsed["display_values"],
        "field_metadata": parsed["field_metadata"],
        "confirmation_required": parsed["confirmation_required"],
        "detected_languages": parsed["detected_languages"],
        "is_correction": parsed["is_correction"],
        "merged_values": merged,
        "validation": validation,
        "llm_used": parsed["llm_used"],
        "timings_ms": timings_ms,
        "note": note,
    }
