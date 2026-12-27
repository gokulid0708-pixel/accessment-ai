"""Human Assistance & Feedback routes (consent-based internal workflow)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.schemas import FeedbackCreateRequest, SupportRequestCreate
from app.security import get_current_user, get_optional_user, utc_now_iso

router = APIRouter(prefix="/support", tags=["Support & Feedback"])


@router.post("/requests", status_code=status.HTTP_201_CREATED)
async def create_support_request(
    payload: SupportRequestCreate,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    shared_docs: list[str] = []
    if payload.consent_share_document_ids:
        if not payload.share_consent_given:
            raise HTTPException(
                status_code=400,
                detail="Explicit user consent is required before sharing any document with a support request.",
            )
        for doc_id in payload.consent_share_document_ids:
            owned = await repo.find_one("documents", {"id": doc_id, "user_id": user["id"], "deleted_at": None})
            if not owned:
                raise HTTPException(status_code=403, detail=f"Document {doc_id} not owned by your account.")
            shared_docs.append(doc_id)

    req_doc = await repo.insert_one(
        "support_requests",
        {
            "user_id": user["id"],
            "subject": payload.subject,
            "description": payload.description,
            "preferred_language": payload.preferred_language,
            "contact_preference": payload.contact_preference,
            "contact_value": payload.contact_value or user.get("email"),
            "service_id": payload.service_id,
            "shared_document_ids": shared_docs,
            "share_consent_given": bool(shared_docs),
            "status": "received_internal_queue",
            "note": "Stored in the internal prototype support queue (no external call centre connected).",
        },
    )
    await repo.insert_one(
        "notifications",
        {
            "user_id": user["id"],
            "title": "Human assistance request recorded",
            "message": f"Your request '{payload.subject}' is queued internally for review.",
            "category": "support",
            "is_read": False,
        },
    )
    return {"support_request": req_doc}


@router.get("/requests")
async def list_support_requests(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    items = await repo.find_many("support_requests", {"user_id": user["id"]}, limit=50)
    return {"requests": items}


@router.post("/feedback", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    payload: FeedbackCreateRequest,
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    item = await repo.insert_one(
        "feedback",
        {
            "user_id": user["id"] if user else None,
            "category": payload.category,
            "rating": payload.rating,
            "comment": payload.comment,
            "page": payload.page,
            "submitted_at": utc_now_iso(),
        },
    )
    return {"feedback": item}
