"""Pluggable provider adapters for LLM, BHASHINI speech/translation, and Whisper.

No external provider is hardcoded. When API keys are absent, adapters return
explicit availability metadata so callers cleanly fall back to verified local
RAG responses, browser Web Speech API, or manual text input.
"""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class LLMProviderAdapter:
    """Adapter supporting OpenAI-compatible or Gemini REST APIs, or 'none' fallback."""

    def __init__(self) -> None:
        self.provider = settings.llm_provider
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.base_url = settings.llm_base_url

    @property
    def is_configured(self) -> bool:
        return self.provider in {"openai", "gemini"} and bool(self.api_key)

    def status(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "configured": self.is_configured,
            "fallback_active": not self.is_configured,
            "note": (
                "Connected to external LLM adapter"
                if self.is_configured
                else "Using verified local RAG templates (no LLM_API_KEY configured)."
            ),
        }

    async def generate_grounded_reply(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str | None:
        if not self.is_configured:
            return None

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                if self.provider == "openai":
                    base = (self.base_url or "https://api.openai.com/v1").rstrip("/")
                    model = self.model or "gpt-4o-mini"
                    resp = await client.post(
                        f"{base}/chat/completions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": model,
                            "temperature": temperature,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    return data["choices"][0]["message"]["content"].strip()

                if self.provider == "gemini":
                    model = self.model or "gemini-2.0-flash"
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                    resp = await client.post(
                        url,
                        params={"key": self.api_key},
                        json={
                            "system_instruction": {"parts": [{"text": system_prompt}]},
                            "contents": [{"parts": [{"text": user_prompt}]}],
                            "generationConfig": {"temperature": temperature},
                        },
                    )
                    resp.raise_for_status()
                    data = resp.json()
                    candidates = data.get("candidates") or []
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts") or []
                        if parts:
                            return str(parts[0].get("text", "")).strip()
        except Exception as exc:
            logger.warning("LLM provider call failed (%s); falling back to verified local RAG.", exc)
        return None


class BhashiniAdapter:
    """Adapter for BHASHINI Indian-language translation / ASR / TTS pipeline."""

    def __init__(self) -> None:
        self.api_key = settings.bhashini_api_key
        self.user_id = settings.bhashini_user_id
        self.pipeline_url = settings.bhashini_pipeline_url

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.user_id)

    def status(self) -> dict[str, Any]:
        return {
            "provider": "bhashini",
            "configured": self.is_configured,
            "fallback": "browser_web_speech_and_text",
            "note": (
                "BHASHINI credentials configured."
                if self.is_configured
                else "BHASHINI not configured; browser Web Speech API and text mode are active."
            ),
        }

    async def translate(self, text: str, source_lang: str, target_lang: str) -> str | None:
        if not self.is_configured or source_lang == target_lang:
            return None
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                payload = {
                    "pipelineTasks": [
                        {
                            "taskType": "translation",
                            "config": {
                                "language": {
                                    "sourceLanguage": source_lang,
                                    "targetLanguage": target_lang,
                                }
                            },
                        }
                    ],
                    "inputData": {"input": [{"source": text}]},
                }
                resp = await client.post(
                    self.pipeline_url,
                    headers={"Authorization": self.api_key, "userID": self.user_id},
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                outputs = data.get("pipelineResponse", [{}])[0].get("output", [])
                if outputs:
                    return str(outputs[0].get("target", "")).strip() or None
        except Exception as exc:
            logger.warning("BHASHINI translation failed: %s", exc)
        return None


class WhisperAdapter:
    """Optional local Whisper fallback status adapter."""

    def status(self) -> dict[str, Any]:
        configured = settings.whisper_provider != "none" and bool(settings.whisper_model_path)
        return {
            "provider": settings.whisper_provider,
            "configured": configured,
            "note": (
                "Whisper fallback configured."
                if configured
                else "Local Whisper not enabled; using browser speech recognition with text fallback."
            ),
        }


llm_adapter = LLMProviderAdapter()
bhashini_adapter = BhashiniAdapter()
whisper_adapter = WhisperAdapter()
