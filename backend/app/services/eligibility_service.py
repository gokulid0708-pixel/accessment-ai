"""Rules-based eligibility engine.

Strictly returns one of three outcomes:
- criteria_satisfied
- additional_info_required
- criteria_unmet

Never guarantees official approval or government eligibility.
"""

from __future__ import annotations

from typing import Any

from app.schemas import EligibilityCheckResponse, EligibilityRuleResult, LanguageCode

OUTCOME_LABELS: dict[str, dict[str, str]] = {
    "criteria_satisfied": {
        "en": "Criteria appear satisfied",
        "ta": "தகுதி நிபந்தனைகள் பூர்த்தியானதாகத் தெரிகிறது",
        "hi": "मानदंड पूर्ण प्रतीत होते हैं",
    },
    "additional_info_required": {
        "en": "Additional information required",
        "ta": "கூடுதல் தகவல் தேவைப்படுகிறது",
        "hi": "अतिरिक्त जानकारी आवश्यक है",
    },
    "criteria_unmet": {
        "en": "One or more criteria appear unmet",
        "ta": "ஒன்று அல்லது அதற்கு மேற்பட்ட நிபந்தனைகள் பூர்த்தியாகவில்லை",
        "hi": "एक या अधिक मानदंड पूर्ण नहीं प्रतीत होते",
    },
}

DISCLAIMERS: dict[str, str] = {
    "en": "This is an informational screening only and does NOT guarantee official eligibility or approval. Always confirm final rules on the official portal.",
    "ta": "இது தகவல் சரிபார்ப்பு மட்டுமே; அதிகாரப்பூர்வ தகுதி அல்லது ஒப்புதலுக்கான உத்தரவாதம் அல்ல. அதிகாரப்பூர்வ இணையதளத்தில் இறுதி விதிகளை சரிபார்க்கவும்.",
    "hi": "यह केवल सूचनात्मक जांच है और आधिकारिक पात्रता या स्वीकृति की गारंटी नहीं देती। अंतिम नियम आधिकारिक पोर्टल पर जांचें।",
}


def _pick_lang(obj: dict[str, Any] | str | None, lang: str) -> str:
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return ""
    return str(obj.get(lang) or obj.get("en") or "")


def evaluate_eligibility(
    service: dict[str, Any],
    answers: dict[str, Any],
    language: LanguageCode = "en",
) -> EligibilityCheckResponse:
    criteria = service.get("eligibility_criteria") or []
    rule_results: list[EligibilityRuleResult] = []
    missing_questions: list[dict[str, Any]] = []

    has_unmet = False
    has_missing = False

    for rule in criteria:
        rid = str(rule.get("id"))
        rtype = rule.get("type", "boolean")
        expected = rule.get("expected")
        label = _pick_lang(rule.get("label"), language)
        explanation = _pick_lang(rule.get("explanation"), language)

        raw = answers.get(rid)
        if raw is None or raw == "":
            has_missing = True
            rule_results.append(
                EligibilityRuleResult(
                    rule_id=rid,
                    label=label,
                    status="missing",
                    explanation=explanation,
                )
            )
            missing_questions.append({"id": rid, "type": rtype, "label": label})
            continue

        if rtype == "boolean":
            if isinstance(raw, str):
                val = raw.strip().lower() in {"true", "yes", "1", "ஆம்", "हां"}
            else:
                val = bool(raw)
            if val == bool(expected):
                status = "met"
            else:
                status = "unmet"
                has_unmet = True
        elif rtype == "min_number":
            try:
                num = float(raw)
                if num >= float(expected):
                    status = "met"
                else:
                    status = "unmet"
                    has_unmet = True
            except ValueError:
                status = "missing"
                has_missing = True
        elif rtype == "max_number":
            try:
                num = float(raw)
                if num <= float(expected):
                    status = "met"
                else:
                    status = "unmet"
                    has_unmet = True
            except ValueError:
                status = "missing"
                has_missing = True
        else:
            status = "met" if str(raw).strip() else "missing"
            if status == "missing":
                has_missing = True

        rule_results.append(
            EligibilityRuleResult(
                rule_id=rid,
                label=label,
                status=status,  # type: ignore[arg-type]
                explanation=explanation,
            )
        )

    if has_unmet:
        outcome = "criteria_unmet"
    elif has_missing:
        outcome = "additional_info_required"
    else:
        outcome = "criteria_satisfied"

    checklist = [
        {
            "id": d.get("id"),
            "name": _pick_lang(d.get("name"), language),
            "required": bool(d.get("required", True)),
        }
        for d in (service.get("required_documents") or [])
    ]

    return EligibilityCheckResponse(
        service_id=service["id"],
        service_title=_pick_lang(service.get("title"), language),
        outcome=outcome,  # type: ignore[arg-type]
        outcome_label=OUTCOME_LABELS[outcome][language],
        disclaimer=DISCLAIMERS[language],
        rule_results=rule_results,
        missing_questions=missing_questions,
        document_checklist=checklist,
        source_references=service.get("source_references") or [],
    )
