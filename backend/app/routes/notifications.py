"""User notification routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request

from app.schemas import NotificationUpdateRequest
from app.security import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def list_notifications(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    items = await repo.find_many("notifications", {"user_id": user["id"]}, limit=50)
    unread = sum(1 for n in items if not n.get("is_read"))
    return {"notifications": items, "unread_count": unread}


@router.patch("/{notification_id}")
async def mark_notification(
    notification_id: str,
    payload: NotificationUpdateRequest,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    updated = await repo.update_one(
        "notifications",
        {"id": notification_id, "user_id": user["id"]},
        {"is_read": payload.is_read},
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Notification not found.")
    return {"notification": updated}
