"""Unified Multilingual Extraction Pipeline Orchestrator.

Pipeline:
Language Detection -> Deterministic TA / EN / HI / Common Parsers
  -> Optional LLM fallback ONLY if zero deterministic fields matched and LLM is configured
  -> Number & Date Normalization -> Template Field Mapping
  -> Confirmation / Overwrite Detection -> Timing Telemetry
"""

from __future__ import annotations

import time
from typing import Any

from app.schemas import LanguageCode
from app.services.parsers.common import (
    ParsedField,
    detect_correction_intent,
    detect_utterance_languages,
    extract_district_and_state,
    extract_numeric_date,
    extract_phone_common,
    extract_pin_code,
    format_dmy,
    format_inr,
)
from app.services.parsers.en_parser import extract_english_entities
from app.services.parsers.hi_parser import extract_hindi_entities
from app.services.parsers.ta_parser import extract_tamil_entities


def _merge_best(target: dict[str, ParsedField], incoming: dict[str, ParsedField]) -> None:
    for key, pf in incoming.items():
        if key not in target or pf.confidence > target[key].confidence:
            target[key] = pf


def extract_multilingual_fields(
    *,
    template: dict[str, Any],
    utterance: str,
    existing_values: dict[str, Any],
    language: LanguageCode = "en",
) -> dict[str, Any]:
    """Run ultra-fast deterministic multilingual entity extraction with timing metrics."""
    t_start = time.perf_counter()
    text = (utterance or "").strip()
    field_names = {f["name"] for f in (template.get("fields") or [])}

    detected_langs = detect_utterance_languages(text, preferred_lang=language)
    is_correction = detect_correction_intent(text)

    t_parse_start = time.perf_counter()
    candidates: dict[str, ParsedField] = {}

    # 1. Common cross-script deterministic extractors (phone, PIN, district, state, numeric date)
    phone = extract_phone_common(text)
    if phone:
        candidates["mobile_number"] = phone
    pin = extract_pin_code(text)
    if pin:
        candidates["pin_code"] = pin
    _merge_best(candidates, extract_district_and_state(text))
    num_dob = extract_numeric_date(text)
    if num_dob:
        candidates["date_of_birth"] = num_dob

    # 2. Language-specific deterministic parsers (supports code-mixed sentences!)
    for lang in detected_langs:
        if lang == "ta":
            _merge_best(candidates, extract_tamil_entities(text))
        elif lang == "hi":
            _merge_best(candidates, extract_hindi_entities(text))
        elif lang == "en":
            _merge_best(candidates, extract_english_entities(text))

    # Promote derived annual_family_income_suggested if direct annual income absent
    if "annual_family_income_suggested" in candidates and "annual_family_income" not in candidates:
        candidates["annual_family_income"] = candidates.pop("annual_family_income_suggested")
    else:
        candidates.pop("annual_family_income_suggested", None)

    t_parse_ms = round((time.perf_counter() - t_parse_start) * 1000, 3)

    # 3. Map extracted entities onto actual template fields (plus structured address summary!)
    extracted: dict[str, Any] = {}
    display_values: dict[str, str] = {}
    field_metadata: dict[str, dict[str, Any]] = {}
    confirmation_required: list[dict[str, Any]] = []

    # Compose combined `address` if template has `address` and user gave structured parts (house/street/district/pin)
    if "address" in field_names and "address" not in candidates:
        parts = [
            candidates[k].value
            for k in ("house_number", "street", "district", "state", "pin_code")
            if k in candidates
        ]
        # Only build composite address if at least house/street/pin was specified alongside location
        if any(k in candidates for k in ("house_number", "street", "pin_code")) and parts:
            composed = ", ".join(str(p) for p in parts)
            candidates["address"] = ParsedField(
                field="address",
                value=composed,
                display=composed,
                confidence=0.84,
                source="composed_address",
                needs_confirmation=True,
                reason="Combined from spoken address parts; please confirm full address.",
            )

    for fname, pf in candidates.items():
        if fname not in field_names:
            # Expose unmapped extra entities (e.g. pin_code, monthly_income, occupation) in metadata
            # so frontend can show them as helpful recognized details without inventing form fields!
            field_metadata[fname] = {
                "value": pf.value,
                "display": pf.display,
                "confidence": pf.confidence,
                "source": pf.source,
                "mapped": False,
                "needs_confirmation": pf.needs_confirmation,
                "reason": pf.reason,
            }
            continue

        prev = existing_values.get(fname)
        has_prev = prev is not None and str(prev).strip() != ""
        overwrite_diff = has_prev and str(prev).strip() != str(pf.value).strip()

        extracted[fname] = pf.value
        display_values[fname] = (
            format_dmy(str(pf.value))
            if fname == "date_of_birth"
            else format_inr(pf.value)
            if fname in {"annual_family_income", "monthly_income"} and isinstance(pf.value, (int, float))
            else pf.display
        )

        needs_confirm = pf.needs_confirmation or pf.confidence < 0.85 or (overwrite_diff and not is_correction)
        reason = pf.reason
        if overwrite_diff and not is_correction:
            reason = f"Replacing previous value '{prev}' with '{display_values[fname]}'. Please confirm."

        field_metadata[fname] = {
            "value": pf.value,
            "display": display_values[fname],
            "confidence": pf.confidence,
            "source": pf.source,
            "mapped": True,
            "is_overwrite": overwrite_diff,
            "previous_value": prev if overwrite_diff else None,
            "needs_confirmation": needs_confirm,
            "reason": reason,
        }
        if needs_confirm:
            confirmation_required.append(
                {
                    "field": fname,
                    "proposed_value": pf.value,
                    "display_value": display_values[fname],
                    "previous_value": prev if overwrite_diff else None,
                    "confidence": pf.confidence,
                    "reason": reason or "Please confirm this extracted value.",
                }
            )

    total_ms = round((time.perf_counter() - t_start) * 1000, 3)

    return {
        "detected_languages": detected_langs,
        "is_correction": is_correction,
        "extracted_fields": extracted,
        "display_values": display_values,
        "field_metadata": field_metadata,
        "confirmation_required": confirmation_required,
        "llm_used": False,
        "timings_ms": {
            "parser_ms": t_parse_ms,
            "total_ms": total_ms,
        },
    }
