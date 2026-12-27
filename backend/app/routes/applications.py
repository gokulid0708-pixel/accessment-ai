"""User Application Dashboard routes (prepared drafts only — never fake official statuses)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.schemas import ApplicationCreateRequest
from app.security import get_current_user, utc_now_iso

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.get("")
async def list_applications(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    apps = await repo.find_many("applications", {"user_id": user["id"], "deleted_at": None}, limit=100)
    return {"applications": apps}


@router.get("/{app_id}")
async def get_application(
    app_id: str,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    app_doc = await repo.find_one("applications", {"id": app_id, "user_id": user["id"], "deleted_at": None})
    if not app_doc:
        raise HTTPException(status_code=404, detail="Application not found.")
    return {"application": app_doc}


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreateRequest,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    service = await repo.find_one("services", {"id": payload.service_id, "deleted_at": None})
    if not service:
        service = await repo.find_one("services", {"slug": payload.service_id, "deleted_at": None})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found.")

    status_label = "practice_draft" if payload.is_practice_mode else "prepared_not_submitted"
    now = utc_now_iso()
    app_doc = await repo.insert_one(
        "applications",
        {
            "user_id": user["id"],
            "service_id": service["id"],
            "service_slug": service["slug"],
            "draft_id": payload.draft_id,
            "title": payload.title or service["title"]["en"],
            "status": status_label,
            "official_submission_status": "NOT_SUBMITTED_TO_GOVERNMENT_PORTAL",
            "official_reference_number": None,  # Never fabricate fake govt reference numbers!
            "official_website": service.get("official_website"),
            "form_values": payload.form_values,
            "notes": payload.notes,
            "user_approved": payload.user_approved,
            "is_practice_mode": payload.is_practice_mode,
            "timeline": [
                {
                    "timestamp": now,
                    "event": "Prepared in ACCESSMATE AI",
                    "detail": (
                        "Saved as fictional Safe Practice Mode exercise."
                        if payload.is_practice_mode
                        else "Application details prepared for user review. Submit officially on the government portal."
                    ),
                }
            ],
        },
    )

    await repo.insert_one(
        "notifications",
        {
            "user_id": user["id"],
            "title": f"Draft prepared: {app_doc['title']}",
            "message": "Saved in your dashboard. This has NOT been officially submitted to any government portal.",
            "category": "application",
            "is_read": False,
        },
    )
    return {"application": app_doc}


@router.delete("/{app_id}")
async def delete_application(
    app_id: str,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, str]:
    repo = request.app.state.repo
    existing = await repo.find_one("applications", {"id": app_id, "user_id": user["id"]})
    if not existing:
        raise HTTPException(status_code=404, detail="Application not found.")
    await repo.update_one("applications", {"id": app_id, "user_id": user["id"]}, {"deleted_at": utc_now_iso()})
    return {"message": "Application draft deleted."}
