"""User profile & accessibility preference routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Request

from app.routes.auth import _safe_user
from app.schemas import AccessibilityProfileUpdate, UserProfileUpdate
from app.security import get_current_user

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/profile")
async def get_profile(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    return {"profile": _safe_user(user)}


@router.patch("/profile")
async def update_profile(
    payload: UserProfileUpdate,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    updates = payload.model_dump(exclude_none=True)
    if not updates:
        return {"profile": _safe_user(user)}
    updated = await repo.update_one("users", {"id": user["id"]}, updates)
    return {"profile": _safe_user(updated or user)}


@router.get("/accessibility")
async def get_accessibility(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    profile = await repo.find_one("accessibility_profiles", {"user_id": user["id"]})
    if not profile:
        profile = await repo.insert_one(
            "accessibility_profiles",
            {
                "user_id": user["id"],
                "language": user.get("preferred_language", "en"),
                "interaction_mode": "both",
                "text_scale": 1.0,
                "high_contrast": False,
                "reduced_motion": False,
                "voice_enabled": True,
                "speech_rate": 1.0,
                "simplified_ui": False,
                "guidance_mode": "simple",
                "captions_enabled": True,
                "screen_reader_hints": True,
            },
        )
    return {"accessibility": profile}


@router.patch("/accessibility")
async def update_accessibility(
    payload: AccessibilityProfileUpdate,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    updates = payload.model_dump(exclude_none=True)
    existing = await repo.find_one("accessibility_profiles", {"user_id": user["id"]})
    if not existing:
        created = await repo.insert_one(
            "accessibility_profiles",
            {"user_id": user["id"], **updates},
        )
        return {"accessibility": created}
    updated = await repo.update_one("accessibility_profiles", {"user_id": user["id"]}, updates)
    if "language" in updates:
        await repo.update_one("users", {"id": user["id"]}, {"preferred_language": updates["language"]})
    return {"accessibility": updated}
