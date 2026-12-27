"""AI Conversational Assistant Orchestration Layer.

Follows modular pipeline:
1. Language & code-mixed script detection (ta / tanglish / en / hi)
2. Structured intent recognition (validated by Pydantic `StructuredIntent`)
3. Knowledge retrieval via local verified RAG engine
4. Response generation (optional LLM adapter or verified multilingual templates)
5. Action suggestion (requires explicit user confirmation — never auto-executes!)
"""

from __future__ import annotations

import re
from typing import Any

from app.schemas import GuidanceMode, LanguageCode, SourceCitation, StructuredIntent
from app.services.ai_adapters import bhashini_adapter, llm_adapter
from app.services.rag_engine import rag_engine

SERVICE_KEYWORDS: dict[str, list[str]] = {
    "income_certificate": ["income certificate", "income", "வருமான", "varumana", "வரமானம்", "आय प्रमाण", "आय"],
    "community_certificate": ["community certificate", "caste", "community", "சாதி", "ஜாதி", "जाति", "समुदाय"],
    "aadhaar_address_update": ["aadhaar", "aadhar", "uidai", "address update", "ஆதார்", "முகவரி", "आधार"],
    "post_matric_scholarship": ["scholarship", "nsp", "student", "education", "உதவித்தொகை", "கல்வி", "छात्रवृत्ति"],
    "employment_exchange": ["employment", "job exchange", "velaivaaippu", "வேலைவாய்ப்பு", "வேலை", "रोजगार"],
    "pm_kisan": ["pm-kisan", "pm kisan", "farmer", "agriculture", "விவசாய", "விவசாயி", "किसान"],
    "senior_citizen_pension": ["pension", "old age", "senior citizen", "ஓய்வூதியம்", "முதியோர்", "पेंशन", "वृद्धावस्था"],
    "public_health_insurance": ["cmchis", "health insurance", "hospital", "medical", "மருத்துவ", "காப்பீடு", "स्वास्थ्य"],
    "basic_savings_account": ["bank", "savings account", "bsbda", "dbt", "வங்கி", "बैंक"],
}

TANGLISH_MARKERS = {"enakku", "enaku", "venum", "pannanum", "panna", "eppadi", "epdi", "irukku", "enna", "sollunga", "udavi"}


def detect_input_style(text: str) -> tuple[LanguageCode, str]:
    lower = (text or "").lower()
    tamil_chars = sum(1 for c in text if "\u0B80" <= c <= "\u0BFF")
    hi_chars = sum(1 for c in text if "\u0900" <= c <= "\u097F")
    latin_chars = sum(1 for c in text if "a" <= c.lower() <= "z")
    words = set(re.findall(r"[a-z]+", lower))

    if tamil_chars > 0 and latin_chars > 0:
        return "ta", "mixed"
    if tamil_chars > 0:
        return "ta", "tamil"
    if hi_chars > 0 and latin_chars > 0:
        return "hi", "mixed"
    if hi_chars > 0:
        return "hi", "hindi"
    if words & TANGLISH_MARKERS:
        return "ta", "tanglish"
    return "en", "english"


def recognize_intent(message: str, selected_language: LanguageCode, context_service_slug: str | None = None) -> StructuredIntent:
    detected_lang, style = detect_input_style(message)
    lang: LanguageCode = detected_lang if style in {"tamil", "tanglish", "hindi", "mixed"} else selected_language
    lower = (message or "").lower().strip()

    # Detect mentioned service
    matched_slug = context_service_slug
    for slug, keywords in SERVICE_KEYWORDS.items():
        if any(k in lower for k in keywords):
            matched_slug = slug
            break

    # Intent matching
    if any(w in lower for w in ["hi", "hello", "hey", "vanakkam", "வணக்கம்", "नमस्ते"]) and len(lower.split()) <= 4:
        return StructuredIntent(intent="greeting", language=lang, detected_input_style=style, action="show_guidance", confidence=0.95)  # type: ignore[arg-type]

    if any(w in lower for w in ["human", "help me", "call support", "officer", "மனித உதவி", "உதவி வேண்டும்", "सहायता"]):
        return StructuredIntent(intent="request_human_help", service_slug=matched_slug, language=lang, detected_input_style=style, action="open_support", confidence=0.9)  # type: ignore[arg-type]

    if any(w in lower for w in ["track", "status", "draft", "my application", "நிலை", "विवरण"]):
        return StructuredIntent(intent="track_application", service_slug=matched_slug, language=lang, detected_input_style=style, action="open_applications", confidence=0.88)  # type: ignore[arg-type]

    if any(w in lower for w in ["document explain", "notice", "pdf", "rejection", "இதுல என்ன", "read this", "explain document"]):
        return StructuredIntent(intent="explain_document", service_slug=matched_slug, language=lang, detected_input_style=style, action="open_documents", confidence=0.9)  # type: ignore[arg-type]

    if any(w in lower for w in ["translate", "மொழிபெயர்", "अनुवाद"]):
        return StructuredIntent(intent="translate_text", service_slug=matched_slug, language=lang, detected_input_style=style, action="provide_translation", confidence=0.86)  # type: ignore[arg-type]

    if any(w in lower for w in ["fill form", "form", "படிவம்", "நிரப்பு", "फॉर्म"]):
        return StructuredIntent(intent="fill_form", service_slug=matched_slug, language=lang, detected_input_style=style, action="start_form", confidence=0.9)  # type: ignore[arg-type]

    if any(w in lower for w in ["eligible", "eligibility", "qualify", "தகுதி", "पात्रता"]):
        return StructuredIntent(intent="check_eligibility", service_slug=matched_slug, language=lang, detected_input_style=style, action="start_eligibility", confidence=0.91)  # type: ignore[arg-type]

    if any(w in lower for w in ["required document", "documents needed", "what documents", "ஆவணங்கள்", "ஆவணம்", "दस्तावेज़"]):
        return StructuredIntent(intent="required_documents", service_slug=matched_slug, language=lang, detected_input_style=style, action="open_service", confidence=0.9)  # type: ignore[arg-type]

    if any(w in lower for w in ["step", "how to apply", "apply", "பண்ணணும்", "விண்ணப்பிக்க", "எப்படி", "आवेदन"]):
        return StructuredIntent(
            intent="application_steps" if matched_slug else "find_service",
            service_slug=matched_slug,
            language=lang,
            detected_input_style=style,  # type: ignore[arg-type]
            action="open_service" if matched_slug else "ask_clarification",
            confidence=0.92 if matched_slug else 0.72,
        )

    if matched_slug:
        return StructuredIntent(
            intent="explain_service",
            service_slug=matched_slug,
            language=lang,
            detected_input_style=style,  # type: ignore[arg-type]
            action="open_service",
            confidence=0.89,
        )

    return StructuredIntent(
        intent="unknown",
        language=lang,
        detected_input_style=style,  # type: ignore[arg-type]
        action="cannot_verify",
        confidence=0.35,
    )


def _pick(obj: dict[str, Any] | str | None, lang: str) -> str:
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return ""
    return str(obj.get(lang) or obj.get("en") or "")


async def process_assistant_message(
    *,
    repo: Any,
    message: str,
    language: LanguageCode,
    guidance_mode: GuidanceMode = "simple",
    context_service_slug: str | None = None,
) -> dict[str, Any]:
    """Run full modular assistant pipeline and return verified reply + citations + suggested actions."""
    intent = recognize_intent(message, language, context_service_slug)
    reply_lang: LanguageCode = intent.language

    # Check greeting quickly
    if intent.intent == "greeting":
        greetings = {
            "en": "Hello! I am ACCESSMATE AI. You can ask me in English, Tamil, or Hindi to find a public service, check eligibility, explain a document, or prepare a form step by step.",
            "ta": "வணக்கம்! நான் ACCESSMATE AI. தமிழ், ஆங்கிலம் அல்லது இந்தியில் கேட்டு பொது சேவைகளை அறியவும், தகுதியை சரிபார்க்கவும், ஆவணங்களை புரிந்துகொள்ளவும், படிவங்களை தயாரிக்கவும் நான் உதவுவேன்.",
            "hi": "नमस्ते! मैं ACCESSMATE AI हूँ। आप तमिल, अंग्रेज़ी या हिंदी में सरकारी सेवा खोजने, पात्रता जांचने, दस्तावेज़ समझने या फॉर्म तैयार करने में मेरी मदद ले सकते हैं।",
        }
        return {
            "reply": greetings[reply_lang],
            "intent": intent.model_dump(),
            "citations": [],
            "suggested_actions": [
                {"label": {"en": "Explore Services", "ta": "சேவைகளை பார்க்கவும்", "hi": "सेवाएँ देखें"}[reply_lang], "route": "/services"},
                {"label": {"en": "Explain a Document", "ta": "ஆவணத்தை விளக்கவும்", "hi": "दस्तावेज़ समझाएं"}[reply_lang], "route": "/documents/upload"},
            ],
            "needs_confirmation": False,
            "verified": True,
            "llm_used": False,
        }

    # Direct workflow shortcuts
    if intent.intent == "request_human_help":
        text = {
            "en": "Of course. I can help you open our Human Assistance request form where you can describe your difficulty in your preferred language and choose whether to share any document with your consent.",
            "ta": "நிச்சயமாக. உங்கள் மொழியில் உதவிக் கோரிக்கையை அனுப்ப 'மனித உதவி' பக்கத்தை திறக்கலாம். உங்கள் சம்மதத்துடன் மட்டுமே ஆவணங்கள் பகிரப்படும்.",
            "hi": "बिल्कुल। आप हमारी मानव सहायता पृष्ठ पर अपनी भाषा में मदद का अनुरोध भेज सकते हैं। दस्तावेज़ केवल आपकी सहमति से साझा होंगे।",
        }[reply_lang]
        return {
            "reply": text,
            "intent": intent.model_dump(),
            "citations": [],
            "suggested_actions": [{"label": "Open Support Request", "route": "/support/request"}],
            "needs_confirmation": True,
            "verified": True,
            "llm_used": False,
        }

    if intent.intent == "explain_document":
        text = {
            "en": "Please upload your PDF or image notice in the Document Intelligence section. I will extract the text and explain the summary, important dates, and required actions in simple words.",
            "ta": "உங்கள் PDF அல்லது பட ஆவணத்தை 'ஆவண அறிவு' பகுதியில் பதிவேற்றவும். அதில் உள்ள முக்கிய தகவல்கள், தேதிகள் மற்றும் செய்ய வேண்டியவற்றை எளிமையாக விளக்குகிறேன்.",
            "hi": "कृपया अपना PDF या चित्र दस्तावेज़ अपलोड करें। मैं उसका सरल सारांश, महत्वपूर्ण तिथियाँ और आवश्यक कदम बताऊँगा।",
        }[reply_lang]
        return {
            "reply": text,
            "intent": intent.model_dump(),
            "citations": [],
            "suggested_actions": [{"label": "Open Document Upload", "route": "/documents/upload"}],
            "needs_confirmation": True,
            "verified": True,
            "llm_used": False,
        }

    if intent.intent == "track_application":
        text = {
            "en": "You can view all saved drafts and prepared PDF sheets in your Applications dashboard. Remember: ACCESSMATE AI only tracks prepared drafts and never invents official government statuses.",
            "ta": "நீங்கள் சேமித்த வரைவுகளையும் தயாரித்த PDF படிவங்களையும் 'விண்ணப்பங்கள்' பக்கத்தில் பார்க்கலாம். அதிகாரப்பூர்வ அரசு நிலைகள் இங்கே உருவாக்கப்பட மாட்டாது.",
            "hi": "आप अपने सभी सहेजे गए ड्राफ्ट और तैयार PDF आवेदन डैशबोर्ड में देख सकते हैं।",
        }[reply_lang]
        return {
            "reply": text,
            "intent": intent.model_dump(),
            "citations": [],
            "suggested_actions": [{"label": "View My Applications", "route": "/applications"}],
            "needs_confirmation": True,
            "verified": True,
            "llm_used": False,
        }

    # Retrieve verified service record & RAG chunks
    service = None
    if intent.service_slug:
        service = await repo.find_one("services", {"slug": intent.service_slug, "deleted_at": None})

    rag_hits = rag_engine.retrieve(message if not service else f"{intent.service_slug} {message}", top_k=3)
    citations: list[SourceCitation] = rag_engine.to_citations(rag_hits)

    # If no service matched directly, try top RAG hit if score is decent
    if not service and rag_hits and rag_hits[0][1] >= 0.18:
        slug = rag_hits[0][0].get("service_slug")
        if slug:
            service = await repo.find_one("services", {"slug": slug, "deleted_at": None})
            intent.service_slug = slug

    # Translation intent fallback via BHASHINI adapter
    if intent.intent == "translate_text":
        translated = await bhashini_adapter.translate(message, "en", reply_lang)
        if translated:
            return {
                "reply": translated,
                "intent": intent.model_dump(),
                "citations": [c.model_dump() for c in citations],
                "suggested_actions": [],
                "needs_confirmation": False,
                "verified": True,
                "llm_used": False,
            }

    # Honest unverifiable response if no reliable source found
    if not service and not citations:
        unverified = {
            "en": "I could not verify reliable information for that specific request in our current service knowledge base. Please check our Service Explorer or request Human Assistance so we never guess official rules.",
            "ta": "இந்தக் கோரிக்கைக்கு எங்கள் சரிபார்க்கப்பட்ட தரவுத்தளத்தில் நம்பகமான தகவல் கிடைக்கவில்லை. தவறான தகவலை தவிர்க்க, சேவை பட்டியலைப் பார்க்கவும் அல்லது மனித உதவியை கோரவும்.",
            "hi": "हमारे सत्यापित ज्ञान आधार में इस विषय पर विश्वसनीय जानकारी नहीं मिली। गलत जानकारी से बचने के लिए कृपया सेवा एक्सप्लोरर देखें या मानव सहायता मांगें।",
        }[reply_lang]
        return {
            "reply": unverified,
            "intent": intent.model_dump(),
            "citations": [],
            "suggested_actions": [
                {"label": "Browse Services", "route": "/services"},
                {"label": "Request Human Assistance", "route": "/support/request"},
            ],
            "needs_confirmation": False,
            "verified": False,
            "llm_used": False,
        }

    # Optional external LLM grounded synthesis
    llm_used = False
    reply_text = ""
    if service and llm_adapter.is_configured:
        context_block = "\n".join(f"- {c.title}: {c.excerpt} (Source: {c.url}, verified {c.last_verified_date})" for c in citations)
        lang_label = {"en": "English", "ta": "simple Tamil", "hi": "simple Hindi"}[reply_lang]
        sys_prompt = (
            "You are ACCESSMATE AI, a helpful accessibility assistant for public digital services. "
            f"Respond in {lang_label} using simple, respectful language ({guidance_mode} mode). "
            "Use ONLY facts from the verified service context below. Never invent fees, deadlines, "
            "or official approval guarantees. Ask one helpful follow-up question at the end."
        )
        llm_reply = await llm_adapter.generate_grounded_reply(
            system_prompt=sys_prompt,
            user_prompt=f"User question: {message}\n\nVerified context:\n{context_block}",
        )
        if llm_reply:
            reply_text = llm_reply
            llm_used = True

    if not reply_text and service:
        title = _pick(service.get("title"), reply_lang)
        desc = _pick(service.get("description"), reply_lang)
        docs = ", ".join(_pick(d.get("name"), reply_lang) for d in (service.get("required_documents") or []))
        steps = "\n".join(
            f"{s['step']}. {_pick(s.get('title'), reply_lang)} — {_pick(s.get('detail'), reply_lang)}"
            for s in (service.get("application_steps") or [])[:4]
        )
        portal = service.get("official_website") or ""
        verified_date = service.get("last_verified_date") or "Unverified"

        if reply_lang == "ta":
            reply_text = (
                f"**{title}**\n{desc}\n\n"
                f"**தேவையான ஆவணங்கள்:** {docs}\n\n"
                f"**விண்ணப்ப படிகள்:**\n{steps}\n\n"
                f"**அதிகாரப்பூர்வ இணையதளம்:** {portal} (கடைசியாக சரிபார்க்கப்பட்டது: {verified_date})\n\n"
                "முதலில் உங்கள் தகுதியை சரிபார்க்கவா அல்லது தயாரிப்பு படிவத்தை தொடங்கவா?"
            )
        elif reply_lang == "hi":
            reply_text = (
                f"**{title}**\n{desc}\n\n"
                f"**आवश्यक दस्तावेज़:** {docs}\n\n"
                f"**आवेदन चरण:**\n{steps}\n\n"
                f"**आधिकारिक वेबसाइट:** {portal} (अंतिम सत्यापन: {verified_date})\n\n"
                "क्या मैं पहले आपकी पात्रता जांचने या फॉर्म तैयारी शुरू करने में मदद करूँ?"
            )
        else:
            reply_text = (
                f"**{title}**\n{desc}\n\n"
                f"**Required documents:** {docs}\n\n"
                f"**Step-by-step guidance:**\n{steps}\n\n"
                f"**Official portal:** {portal} (Last verified reference: {verified_date})\n\n"
                "Would you like to check eligibility first or open the Smart Form Wizard to prepare a draft?"
            )

        # Ensure primary service citation is always present
        if not citations and service.get("source_references"):
            sr = service["source_references"][0]
            citations.append(
                SourceCitation(
                    title=sr.get("title", title),
                    url=sr.get("url") or portal,
                    last_verified_date=sr.get("last_verified_date") or verified_date,
                    verification_status=sr.get("verification_status", service.get("verification_status", "sample_demo")),
                    excerpt=desc[:200],
                )
            )
    elif not reply_text:
        reply_text = citations[0].excerpt

    suggested_actions: list[dict[str, str]] = []
    if service:
        sid = service["id"]
        suggested_actions = [
            {"label": {"en": "View Service Details", "ta": "சேவை விவரங்களை பார்க்கவும்", "hi": "सेवा विवरण देखें"}[reply_lang], "route": f"/services/{sid}"},
            {"label": {"en": "Check Eligibility", "ta": "தகுதியை சரிபார்க்கவும்", "hi": "पात्रता जांचें"}[reply_lang], "route": f"/eligibility?service={sid}"},
            {"label": {"en": "Start Smart Form", "ta": "ஸ்மார்ட் படிவத்தை தொடங்கவும்", "hi": "स्मार्ट फॉर्म शुरू करें"}[reply_lang], "route": f"/forms/wizard?service={sid}"},
        ]

    return {
        "reply": reply_text,
        "intent": intent.model_dump(),
        "citations": [c.model_dump() for c in citations],
        "suggested_actions": suggested_actions,
        "needs_confirmation": bool(suggested_actions),
        "verified": True,
        "llm_used": llm_used,
    }
