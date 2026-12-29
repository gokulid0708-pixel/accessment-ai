"""Pydantic v2 schemas for ACCESSMATE AI REST APIs and structured AI outputs."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

LanguageCode = Literal["en", "ta", "hi"]
GuidanceMode = Literal["simple", "detailed", "visual", "voice"]
EligibilityOutcome = Literal["criteria_satisfied", "additional_info_required", "criteria_unmet"]


# ---------------------------------------------------------------------------
# Auth & User Schemas
# ---------------------------------------------------------------------------
class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=8, max_length=128)
    preferred_language: LanguageCode = "en"
    phone: str | None = Field(default=None, max_length=20)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Please provide a valid email address.")
        return v


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=5, max_length=160)


class UserProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=20)
    preferred_language: LanguageCode | None = None
    saved_services: list[str] | None = None
    recently_viewed: list[str] | None = None
    onboarding_completed: bool | None = None


class AccessibilityProfileUpdate(BaseModel):
    language: LanguageCode | None = None
    interaction_mode: Literal["voice", "text", "both"] | None = None
    text_scale: float | None = Field(default=None, ge=0.85, le=1.75)
    high_contrast: bool | None = None
    reduced_motion: bool | None = None
    voice_enabled: bool | None = None
    speech_rate: float | None = Field(default=None, ge=0.5, le=1.75)
    simplified_ui: bool | None = None
    guidance_mode: GuidanceMode | None = None
    captions_enabled: bool | None = None
    screen_reader_hints: bool | None = None


# ---------------------------------------------------------------------------
# Service & Source Schemas
# ---------------------------------------------------------------------------
class LocalizedText(BaseModel):
    en: str
    ta: str | None = None
    hi: str | None = None


class ServiceCreateUpdate(BaseModel):
    slug: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=60)
    title: dict[str, str]
    description: dict[str, str]
    who_can_apply: dict[str, list[str]] = Field(default_factory=dict)
    eligibility_criteria: list[dict[str, Any]] = Field(default_factory=list)
    required_documents: list[dict[str, Any]] = Field(default_factory=list)
    application_steps: list[dict[str, Any]] = Field(default_factory=list)
    fees_verified: str | None = None
    processing_time_verified: str | None = None
    official_website: str | None = None
    source_references: list[dict[str, str]] = Field(default_factory=list)
    verification_status: Literal["verified_reference", "sample_demo", "unverified"] = "sample_demo"
    last_verified_date: str | None = None
    is_popular: bool = False


class SourceCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    url: str = Field(min_length=5, max_length=500)
    authority: str = Field(min_length=2, max_length=160)
    category: str = Field(default="general", max_length=80)
    last_verified_date: str | None = None
    verification_status: Literal["verified_reference", "sample_demo", "unverified"] = "verified_reference"
    notes: str | None = Field(default=None, max_length=1000)


# ---------------------------------------------------------------------------
# Structured AI & Assistant Schemas
# ---------------------------------------------------------------------------
class StructuredIntent(BaseModel):
    """Validated structured intent output from the AI orchestration layer."""

    model_config = ConfigDict(extra="ignore")

    intent: Literal[
        "find_service",
        "explain_service",
        "check_eligibility",
        "explain_document",
        "translate_text",
        "fill_form",
        "required_documents",
        "application_steps",
        "track_application",
        "request_human_help",
        "greeting",
        "unknown",
    ]
    service_slug: str | None = None
    language: LanguageCode = "en"
    detected_input_style: Literal["tamil", "tanglish", "english", "hindi", "hinglish", "mixed"] = "english"
    action: Literal[
        "show_guidance",
        "open_service",
        "start_eligibility",
        "start_form",
        "open_documents",
        "open_applications",
        "open_support",
        "provide_translation",
        "ask_clarification",
        "cannot_verify",
    ] = "show_guidance"
    confidence: float = Field(ge=0.0, le=1.0)
    missing_info: list[str] = Field(default_factory=list)


class SourceCitation(BaseModel):
    title: str
    url: str | None = None
    last_verified_date: str | None = None
    verification_status: str = "verified_reference"
    excerpt: str = ""


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=3000)
    language: LanguageCode = "en"
    conversation_id: str | None = None
    guidance_mode: GuidanceMode = "simple"
    context_service_slug: str | None = None


class AssistantVoiceRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=3000)
    language: LanguageCode = "en"
    conversation_id: str | None = None
    audio_source: Literal["browser_stt", "bhashini", "whisper", "manual_text"] = "browser_stt"
    guidance_mode: GuidanceMode = "voice"


# ---------------------------------------------------------------------------
# Eligibility Schemas
# ---------------------------------------------------------------------------
class EligibilityCheckRequest(BaseModel):
    service_id: str
    answers: dict[str, Any] = Field(default_factory=dict)
    language: LanguageCode = "en"
    save_result: bool = False


class EligibilityRuleResult(BaseModel):
    rule_id: str
    label: str
    status: Literal["met", "unmet", "missing"]
    explanation: str


class EligibilityCheckResponse(BaseModel):
    service_id: str
    service_title: str
    outcome: EligibilityOutcome
    outcome_label: str
    disclaimer: str
    rule_results: list[EligibilityRuleResult]
    missing_questions: list[dict[str, Any]]
    document_checklist: list[dict[str, Any]]
    source_references: list[dict[str, str]]
    saved_record_id: str | None = None


# ---------------------------------------------------------------------------
# Form Filling & PDF Schemas
# ---------------------------------------------------------------------------
class FormDraftCreate(BaseModel):
    service_id: str
    template_id: str
    values: dict[str, Any] = Field(default_factory=dict)
    language: LanguageCode = "en"
    is_practice_mode: bool = False


class FormDraftUpdate(BaseModel):
    values: dict[str, Any] = Field(default_factory=dict)
    current_step: int | None = Field(default=None, ge=0, le=50)
    status: Literal["draft", "reviewed", "prepared"] | None = None
    user_confirmed_review: bool | None = None


class FormExtractRequest(BaseModel):
    template_id: str
    utterance: str = Field(min_length=1, max_length=2000)
    existing_values: dict[str, Any] = Field(default_factory=dict)
    language: LanguageCode = "en"


class FormValidateRequest(BaseModel):
    template_id: str
    values: dict[str, Any] = Field(default_factory=dict)
    language: LanguageCode = "en"


class FormGeneratePdfRequest(BaseModel):
    template_id: str
    draft_id: str | None = None
    values: dict[str, Any] = Field(default_factory=dict)
    language: LanguageCode = "en"
    user_approved: bool = False
    is_practice_mode: bool = False
    place: str | None = Field(default=None, max_length=120)
    declaration_date: str | None = Field(default=None, max_length=20)
    signature_data_url: str | None = Field(default=None, max_length=350_000)

    @field_validator("signature_data_url")
    @classmethod
    def validate_signature(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return None
        if not v.startswith("data:image/png;base64,"):
            raise ValueError("Signature must be a valid PNG data URL.")
        return v


# ---------------------------------------------------------------------------
# Document Intelligence Schemas
# ---------------------------------------------------------------------------
class DocumentOcrRequest(BaseModel):
    document_id: str
    manual_text_override: str | None = Field(default=None, max_length=20000)
    language: LanguageCode = "en"


class DocumentExplainRequest(BaseModel):
    document_id: str
    question: str | None = Field(default=None, max_length=1000)
    language: LanguageCode = "en"
    mode: Literal["summary", "qa", "rejection_explain", "visual_guide"] = "summary"


# ---------------------------------------------------------------------------
# Applications, Notifications, Support & Feedback Schemas
# ---------------------------------------------------------------------------
class ApplicationCreateRequest(BaseModel):
    service_id: str
    draft_id: str | None = None
    title: str | None = Field(default=None, max_length=200)
    form_values: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=1000)
    user_approved: bool = False
    is_practice_mode: bool = False


class NotificationUpdateRequest(BaseModel):
    is_read: bool = True


class SupportRequestCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=2000)
    preferred_language: LanguageCode = "en"
    contact_preference: Literal["in_app", "email", "phone"] = "in_app"
    contact_value: str | None = Field(default=None, max_length=160)
    service_id: str | None = None
    consent_share_document_ids: list[str] = Field(default_factory=list)
    share_consent_given: bool = False


class FeedbackCreateRequest(BaseModel):
    category: Literal["bug", "accessibility", "translation", "service_info", "general"] = "general"
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=3, max_length=1500)
    page: str | None = Field(default=None, max_length=120)
