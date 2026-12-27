"""Authentication routes: register, login, logout, me, forgot-password, admin login."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.config import settings
from app.schemas import ForgotPasswordRequest, LoginRequest, RegisterRequest
from app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    utc_now_iso,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _safe_user(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": doc["id"],
        "full_name": doc["full_name"],
        "email": doc["email"],
        "phone": doc.get("phone"),
        "role": doc.get("role", "user"),
        "is_admin": doc.get("role") in {"admin", "superadmin"} or bool(doc.get("is_admin")),
        "preferred_language": doc.get("preferred_language", "en"),
        "saved_services": doc.get("saved_services", []),
        "recently_viewed": doc.get("recently_viewed", []),
        "onboarding_completed": bool(doc.get("onboarding_completed", False)),
        "created_at": doc.get("created_at"),
    }


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="accessmate_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        max_age=settings.jwt_expire_minutes * 60,
        path="/",
    )


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, request: Request, response: Response) -> dict[str, Any]:
    repo = request.app.state.repo
    existing = await repo.get_user_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user_id = str(uuid.uuid4())
    user_doc = await repo.insert_one(
        "users",
        {
            "id": user_id,
            "full_name": payload.full_name.strip(),
            "email": payload.email,
            "phone": payload.phone,
            "password_hash": hash_password(payload.password),
            "role": "user",
            "preferred_language": payload.preferred_language,
            "saved_services": [],
            "recently_viewed": [],
            "onboarding_completed": False,
        },
    )

    # Create default accessibility profile
    await repo.insert_one(
        "accessibility_profiles",
        {
            "user_id": user_id,
            "language": payload.preferred_language,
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

    await repo.insert_one(
        "notifications",
        {
            "user_id": user_id,
            "title": "Welcome to ACCESSMATE AI",
            "message": "Your private account is ready. Remember: we never ask for government portal passwords or OTPs.",
            "category": "info",
            "is_read": False,
        },
    )

    await repo.insert_one(
        "audit_logs",
        {
            "user_id": user_id,
            "action": "user_register",
            "resource": "users",
            "timestamp": utc_now_iso(),
        },
    )

    token = create_access_token(user_id, user_doc["email"], "user")
    _set_auth_cookie(response, token)
    return {"access_token": token, "token_type": "bearer", "user": _safe_user(user_doc)}


@router.post("/login")
async def login(payload: LoginRequest, request: Request, response: Response) -> dict[str, Any]:
    repo = request.app.state.repo
    user = await repo.get_user_by_email(payload.email)
    if not user or user.get("deleted_at") or not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    role = user.get("role", "user")
    token = create_access_token(user["id"], user["email"], role)
    _set_auth_cookie(response, token)
    await repo.insert_one(
        "audit_logs",
        {"user_id": user["id"], "action": "user_login", "resource": "auth", "timestamp": utc_now_iso()},
    )
    return {"access_token": token, "token_type": "bearer", "user": _safe_user(user)}


@router.post("/admin/login")
async def admin_login(payload: LoginRequest, request: Request, response: Response) -> dict[str, Any]:
    repo = request.app.state.repo
    admin = await repo.get_admin_by_email(payload.email)
    if admin and admin.get("is_active", True) and verify_password(payload.password, admin.get("password_hash", "")):
        token = create_access_token(admin["id"], admin["email"], "admin")
        _set_auth_cookie(response, token)
        await repo.insert_one(
            "audit_logs",
            {"user_id": admin["id"], "action": "admin_login", "resource": "admin_auth", "timestamp": utc_now_iso()},
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": admin["id"],
                "full_name": admin["full_name"],
                "email": admin["email"],
                "role": admin.get("role", "admin"),
                "is_admin": True,
                "preferred_language": "en",
            },
        }

    # Also allow regular user explicitly assigned role=admin in DB
    user = await repo.get_user_by_email(payload.email)
    if user and user.get("role") == "admin" and verify_password(payload.password, user.get("password_hash", "")):
        token = create_access_token(user["id"], user["email"], "admin")
        _set_auth_cookie(response, token)
        return {"access_token": token, "token_type": "bearer", "user": _safe_user({**user, "is_admin": True})}

    raise HTTPException(
        status_code=401,
        detail="Invalid administrator credentials. Configure BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD in backend .env if initializing a new deployment.",
    )


@router.post("/logout")
async def logout(response: Response) -> dict[str, str]:
    response.delete_cookie("accessmate_token", path="/")
    return {"message": "Signed out successfully."}


@router.get("/me")
async def me(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    return {"user": _safe_user(user)}


@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordRequest) -> dict[str, str]:
    # Honest prototype behavior: never leak whether an email exists, never fake an email send.
    return {
        "message": (
            "Password reset email delivery is not configured in this local environment. "
            "If you forgot your password, contact your deployment administrator or configure SMTP in production."
        )
    }
