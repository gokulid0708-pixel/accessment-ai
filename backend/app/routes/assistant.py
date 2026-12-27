"""AI Conversational & Voice Assistant routes."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Request

from app.schemas import AssistantChatRequest, AssistantVoiceRequest
from app.security import get_optional_user, utc_now_iso
from app.services.ai_adapters import bhashini_adapter, llm_adapter, whisper_adapter
from app.services.assistant_service import process_assistant_message

router = APIRouter(prefix="/assistant", tags=["Assistant"])


@router.get("/capabilities")
async def capabilities() -> dict[str, Any]:
    return {
        "llm": llm_adapter.status(),
        "bhashini": bhashini_adapter.status(),
        "whisper": whisper_adapter.status(),
        "languages": ["en", "ta", "hi"],
        "browser_voice_supported_hint": "SpeechRecognition & SpeechSynthesis work in Chrome/Edge with text fallback everywhere.",
    }


async def _persist_turn(
    repo: Any,
    user: dict[str, Any] | None,
    conversation_id: str | None,
    user_text: str,
    assistant_result: dict[str, Any],
    language: str,
    channel: str,
) -> str:
    conv_id = conversation_id or str(uuid.uuid4())
    if not user:
        return conv_id
    existing = await repo.find_one("conversations", {"id": conv_id, "user_id": user["id"]})
    if not existing:
        await repo.insert_one(
            "conversations",
            {
                "id": conv_id,
                "user_id": user["id"],
                "title": user_text[:60] + ("…" if len(user_text) > 60 else ""),
                "language": language,
                "channel": channel,
            },
        )
    await repo.insert_one(
        "messages",
        {
            "conversation_id": conv_id,
            "user_id": user["id"],
            "role": "user",
            "content": user_text,
            "language": language,
            "channel": channel,
            "timestamp": utc_now_iso(),
        },
    )
    await repo.insert_one(
        "messages",
        {
            "conversation_id": conv_id,
            "user_id": user["id"],
            "role": "assistant",
            "content": assistant_result["reply"],
            "language": assistant_result["intent"]["language"],
            "citations": assistant_result["citations"],
            "intent": assistant_result["intent"],
            "timestamp": utc_now_iso(),
        },
    )
    return conv_id


@router.post("/chat")
async def chat(
    payload: AssistantChatRequest,
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    result = await process_assistant_message(
        repo=repo,
        message=payload.message,
        language=payload.language,
        guidance_mode=payload.guidance_mode,
        context_service_slug=payload.context_service_slug,
    )
    conv_id = await _persist_turn(
        repo,
        user,
        payload.conversation_id,
        payload.message,
        result,
        payload.language,
        "text",
    )
    return {"conversation_id": conv_id, **result}


@router.post("/voice")
async def voice(
    payload: AssistantVoiceRequest,
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    result = await process_assistant_message(
        repo=repo,
        message=payload.transcript,
        language=payload.language,
        guidance_mode=payload.guidance_mode,
    )
    conv_id = await _persist_turn(
        repo,
        user,
        payload.conversation_id,
        payload.transcript,
        result,
        payload.language,
        payload.audio_source,
    )
    return {
        "conversation_id": conv_id,
        "audio_source": payload.audio_source,
        "bhashini_configured": bhashini_adapter.is_configured,
        **result,
    }


@router.get("/history")
async def history(
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    if not user:
        return {"conversations": [], "messages": [], "note": "Sign in to persist conversation history."}
    repo = request.app.state.repo
    conversations = await repo.find_many("conversations", {"user_id": user["id"]}, limit=30)
    messages = await repo.find_many("messages", {"user_id": user["id"]}, sort_by="created_at", descending=False, limit=200)
    return {"conversations": conversations, "messages": messages}
