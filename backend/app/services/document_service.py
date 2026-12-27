"""Document Intelligence service: PDF/image text extraction, OCR adapter, and explanation.

Honesty rules:
- Uses `pypdf` (BSD-3) for digital PDF text extraction out-of-the-box.
- Uses `pytesseract` when installed AND the Tesseract binary is available.
- When Tesseract is unavailable on the host machine, reports status honestly and
  supports manual text entry / paste so the user can still explain any notice.
- Never claims legal authenticity of a document from OCR alone.
"""

from __future__ import annotations

import io
import re
import shutil
from pathlib import Path
from typing import Any

from PIL import Image
from pypdf import PdfReader

from app.config import settings
from app.schemas import LanguageCode
from app.services.ai_adapters import llm_adapter

DATE_PATTERN = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b",
    re.IGNORECASE,
)
AMOUNT_PATTERN = re.compile(r"(?:₹|Rs\.?|INR)\s*[\d,]+(?:\.\d{1,2})?", re.IGNORECASE)
REQUIREMENT_KEYWORDS = ("required", "must", "submit", "attach", "bring", "upload", "original", "copy", "தேவை", "சமர்ப்பிக்க", "आवश्यक", "जमा")
REJECTION_KEYWORDS = ("reject", "rejected", "returned", "incomplete", "mismatch", "missing", "invalid", "not eligible", "denied", "நிராகரி", "अस्वीकृत")


def tesseract_available() -> bool:
    if settings.tesseract_cmd and Path(settings.tesseract_cmd).exists():
        return True
    return shutil.which("tesseract") is not None


def detect_script_language(text: str) -> str:
    if not text:
        return "unknown"
    tamil_chars = sum(1 for c in text if "\u0B80" <= c <= "\u0BFF")
    devanagari_chars = sum(1 for c in text if "\u0900" <= c <= "\u097F")
    latin_chars = sum(1 for c in text if "a" <= c.lower() <= "z")
    total = max(1, tamil_chars + devanagari_chars + latin_chars)
    if tamil_chars / total > 0.2:
        return "ta"
    if devanagari_chars / total > 0.2:
        return "hi"
    if latin_chars / total > 0.2:
        return "en"
    return "mixed"


def extract_text_from_file(file_path: Path, ext: str) -> dict[str, Any]:
    """Extract text from PDF or image with honest OCR engine metadata."""
    ext = ext.lower()
    if ext == ".pdf":
        try:
            reader = PdfReader(str(file_path))
            pages_text: list[dict[str, Any]] = []
            full_parts: list[str] = []
            for idx, page in enumerate(reader.pages, start=1):
                txt = (page.extract_text() or "").strip()
                pages_text.append({"page": idx, "text": txt, "char_count": len(txt)})
                if txt:
                    full_parts.append(f"[Page {idx}]\n{txt}")
            combined = "\n\n".join(full_parts).strip()
            if combined:
                return {
                    "extracted_text": combined,
                    "pages": pages_text,
                    "engine": "pypdf_text_layer",
                    "confidence": "high_digital_text",
                    "uncertain_sections": [],
                    "needs_manual_entry": False,
                    "message": f"Extracted embedded text from {len(reader.pages)} PDF page(s). Please review for accuracy.",
                }
            return {
                "extracted_text": "",
                "pages": pages_text,
                "engine": "pypdf_no_text_layer",
                "confidence": "none",
                "uncertain_sections": ["Scanned PDF detected with no embedded text layer."],
                "needs_manual_entry": True,
                "message": (
                    "This PDF appears to be a scanned image with no selectable text. "
                    + (
                        "OCR fallback was unavailable."
                        if not tesseract_available()
                        else "Try uploading a clearer page image for OCR."
                    )
                    + " You can also paste or type the text below for explanation."
                ),
            }
        except Exception as exc:
            return {
                "extracted_text": "",
                "pages": [],
                "engine": "pdf_error",
                "confidence": "none",
                "uncertain_sections": [f"PDF read error: {exc}"],
                "needs_manual_entry": True,
                "message": "Could not read text from this PDF. Please upload a clearer PDF or enter the text manually.",
            }

    # Image files (.jpg, .jpeg, .png)
    try:
        with Image.open(file_path) as img:
            width, height = img.size
            if tesseract_available():
                try:
                    import pytesseract  # type: ignore

                    if settings.tesseract_cmd:
                        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
                    raw_text = pytesseract.image_to_string(img, lang=settings.ocr_languages) or ""
                    cleaned = raw_text.strip()
                    return {
                        "extracted_text": cleaned,
                        "pages": [{"page": 1, "text": cleaned, "char_count": len(cleaned)}],
                        "engine": f"tesseract ({settings.ocr_languages})",
                        "confidence": "ocr_review_recommended" if cleaned else "low",
                        "uncertain_sections": (
                            ["OCR output may contain recognition errors — please verify dates, numbers, and names."]
                            if cleaned
                            else ["No readable text detected by OCR."]
                        ),
                        "needs_manual_entry": not bool(cleaned),
                        "message": (
                            f"Image OCR completed ({width}×{height}px). Please review and correct any errors."
                            if cleaned
                            else "OCR could not find readable text. Please upload a brighter image or enter text manually."
                        ),
                    }
                except Exception as exc:
                    return {
                        "extracted_text": "",
                        "pages": [],
                        "engine": "tesseract_error",
                        "confidence": "none",
                        "uncertain_sections": [f"OCR error: {exc}"],
                        "needs_manual_entry": True,
                        "message": "OCR processing failed. Please paste or type the text manually below.",
                    }

            # Honest fallback when Tesseract binary is NOT installed on the host
            return {
                "extracted_text": "",
                "pages": [],
                "engine": "ocr_unavailable_manual_fallback",
                "confidence": "none",
                "uncertain_sections": [
                    f"Image uploaded successfully ({width}×{height}px). Server Tesseract OCR binary is not installed in this environment."
                ],
                "needs_manual_entry": True,
                "message": (
                    "Image received safely, but Tesseract OCR is not installed on this server. "
                    "Type or paste the text from the image below to run Talk to Your Document, "
                    "or install Tesseract (eng+tam+hin) for automatic image OCR."
                ),
            }
    except Exception:
        return {
            "extracted_text": "",
            "pages": [],
            "engine": "image_error",
            "confidence": "none",
            "uncertain_sections": ["Uploaded image could not be opened."],
            "needs_manual_entry": True,
            "message": "The uploaded image could not be decoded. Please upload a valid JPG or PNG file.",
        }


def analyze_document_text(text: str) -> dict[str, Any]:
    """Extract factual dates, amounts, requirement lines, and potential rejection reasons from text."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    dates = sorted(set(DATE_PATTERN.findall(text or "")))
    amounts = sorted(set(AMOUNT_PATTERN.findall(text or "")))
    requirements = [ln for ln in lines if any(k in ln.lower() for k in REQUIREMENT_KEYWORDS)][:6]
    rejection_lines = [ln for ln in lines if any(k in ln.lower() for k in REJECTION_KEYWORDS)][:6]
    detected_lang = detect_script_language(text)
    return {
        "detected_language": detected_lang,
        "important_dates": dates,
        "amounts": amounts,
        "identified_requirements": requirements,
        "rejection_indicators": rejection_lines,
        "line_count": len(lines),
        "char_count": len(text or ""),
    }


async def explain_document(
    *,
    filename: str,
    extracted_text: str,
    question: str | None,
    language: LanguageCode,
    mode: str = "summary",
) -> dict[str, Any]:
    """Generate a grounded, plain-language explanation separating original text vs AI interpretation."""
    if not extracted_text.strip():
        return {
            "summary": "No text is available yet for this document. Please run text extraction or enter the document text manually first.",
            "answer": None,
            "interpretation_label": "No source text available",
            "disclaimer": "ACCESSMATE AI does not invent contents for unread documents.",
            "analysis": analyze_document_text(""),
            "source_text_preview": "",
            "used_llm": False,
        }

    analysis = analyze_document_text(extracted_text)

    # Try external LLM adapter if configured
    llm_reply = None
    if llm_adapter.is_configured:
        lang_name = {"en": "English", "ta": "Tamil (simple everyday Tamil)", "hi": "Hindi (simple everyday Hindi)"}[language]
        system = (
            "You are ACCESSMATE AI, an accessibility assistant explaining a user's document. "
            f"Respond in {lang_name}. ONLY use facts explicitly present in the provided document text. "
            "Never invent reasons, legal conclusions, or claim the document is authentic or legally valid. "
            "Separate quoted facts from simple explanation."
        )
        task = f"User question: {question}" if question else f"Mode: {mode}. Explain the document simply."
        llm_reply = await llm_adapter.generate_grounded_reply(
            system_prompt=system,
            user_prompt=f"{task}\n\nDocument ({filename}):\n{extracted_text[:6000]}",
        )

    if llm_reply:
        return {
            "summary": llm_reply,
            "answer": llm_reply if question else None,
            "interpretation_label": "AI-generated plain-language interpretation (grounded on extracted text)",
            "disclaimer": "Always check the original document. OCR/AI cannot verify legal validity or authenticity.",
            "analysis": analysis,
            "source_text_preview": extracted_text[:1200],
            "used_llm": True,
        }

    # Honest deterministic grounded explanation when no LLM key is configured
    dates_str = ", ".join(analysis["important_dates"]) or "None clearly detected"
    amounts_str = ", ".join(analysis["amounts"]) or "None clearly detected"

    if mode == "rejection_explain":
        if analysis["rejection_indicators"]:
            reasons = "\n".join(f"• {ln}" for ln in analysis["rejection_indicators"])
            if language == "ta":
                summary = (
                    f"இந்த ஆவணத்தில் ({filename}) நிராகரிப்பு / திருத்தம் தொடர்பாக பின்வரும் வரிகள் காணப்பட்டன:\n{reasons}\n\n"
                    f"முக்கிய தேதிகள்: {dates_str}. தொகைகள்: {amounts_str}. "
                    "குறிப்பு: ஆவணத்தில் உள்ள வரிகள் மட்டுமே காட்டப்படுகின்றன. அதிகாரப்பூர்வ சட்ட முடிவுகள் இதில் சேர்க்கப்படவில்லை."
                )
            elif language == "hi":
                summary = (
                    f"इस दस्तावेज़ ({filename}) में अस्वीकृति / कमी से संबंधित ये पंक्तियाँ मिलीं:\n{reasons}\n\n"
                    f"महत्वपूर्ण तिथियाँ: {dates_str}। राशियाँ: {amounts_str}।"
                )
            else:
                summary = (
                    f"The following lines in '{filename}' appear to state reasons for rejection or missing items:\n{reasons}\n\n"
                    f"Important dates found: {dates_str}. Amounts found: {amounts_str}.\n"
                    "Next step: Verify these exact items against your original notice and official portal. No legal conclusion is made here."
                )
        else:
            summary = (
                f"No clear rejection keywords were found in '{filename}'. "
                "Please double-check whether the full notice text was extracted or highlight the specific line you want explained."
            )
    elif question:
        q_words = [w for w in re.findall(r"[\w\u0B80-\u0BFF\u0900-\u097F]+", question.lower()) if len(w) > 2]
        matching_lines = [
            ln for ln in extracted_text.splitlines() if ln.strip() and any(w in ln.lower() for w in q_words)
        ][:5]
        matched_block = "\n".join(f"• {ln.strip()}" for ln in matching_lines)
        if language == "ta":
            summary = (
                f"உங்கள் கேள்வி: \"{question}\"\n"
                + (
                    f"ஆவணத்தில் தொடர்புடைய வரிகள்:\n{matched_block}"
                    if matched_block
                    else f"ஆவண சுருக்கம் (முக்கிய தேதிகள்: {dates_str}, தொகைகள்: {amounts_str}):\n{extracted_text[:450]}"
                )
            )
        elif language == "hi":
            summary = (
                f"आपका प्रश्न: \"{question}\"\n"
                + (
                    f"दस्तावेज़ से संबंधित पंक्तियाँ:\n{matched_block}"
                    if matched_block
                    else f"दस्तावेज़ सारांश (तिथियाँ: {dates_str}, राशियाँ: {amounts_str}):\n{extracted_text[:450]}"
                )
            )
        else:
            summary = (
                f"Based strictly on '{filename}' regarding \"{question}\":\n"
                + (
                    f"Relevant lines from the document:\n{matched_block}"
                    if matched_block
                    else f"No exact keyword match was found. Here is what the document states first:\n{extracted_text[:450]}"
                )
                + f"\n\nDates found: {dates_str} | Amounts found: {amounts_str}"
            )
    else:
        req_block = "\n".join(f"• {ln}" for ln in analysis["identified_requirements"]) or "• Review the extracted source text below for required actions."
        if language == "ta":
            summary = (
                f"ஆவண சுருக்கம் — {filename}\n"
                f"• கண்டறியப்பட்ட மொழி: {analysis['detected_language']}\n"
                f"• முக்கிய தேதிகள்: {dates_str}\n"
                f"• தொகைகள்: {amounts_str}\n\n"
                f"முக்கிய தேவைகள் / நடவடிக்கைகள்:\n{req_block}"
            )
        elif language == "hi":
            summary = (
                f"दस्तावेज़ सारांश — {filename}\n"
                f"• पहचानी गई भाषा: {analysis['detected_language']}\n"
                f"• महत्वपूर्ण तिथियाँ: {dates_str}\n"
                f"• राशियाँ: {amounts_str}\n\n"
                f"प्रमुख आवश्यकताएँ / कार्रवाई:\n{req_block}"
            )
        else:
            summary = (
                f"Plain-language summary of '{filename}' ({analysis['line_count']} non-empty lines):\n"
                f"• Detected script: {analysis['detected_language']}\n"
                f"• Important dates: {dates_str}\n"
                f"• Amounts mentioned: {amounts_str}\n\n"
                f"Possible requirements / actions stated in the text:\n{req_block}"
            )

    return {
        "summary": summary,
        "answer": summary if question else None,
        "interpretation_label": "Structured extraction summary (no external LLM configured)",
        "disclaimer": (
            "Original document text is shown separately below. ACCESSMATE AI cannot confirm document authenticity "
            "or legal validity from text extraction alone."
        ),
        "analysis": analysis,
        "source_text_preview": extracted_text[:1500],
        "used_llm": False,
    }
