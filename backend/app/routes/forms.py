"""Smart Form Filling, Validation, Drafts, and PDF generation routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status

from app.schemas import (
    FormDraftCreate,
    FormDraftUpdate,
    FormExtractRequest,
    FormGeneratePdfRequest,
    FormValidateRequest,
)
from app.security import get_current_user, get_optional_user, sanitize_filename
from app.services.form_service import extract_fields_from_utterance, validate_form_values
from app.services.pdf_service import generate_application_pdf

router = APIRouter(prefix="/forms", tags=["Smart Forms"])


@router.get("/templates")
async def list_templates(
    request: Request,
    service_id: str | None = Query(default=None),
) -> dict[str, Any]:
    repo = request.app.state.repo
    templates = await repo.find_many("form_templates", {"deleted_at": None}, limit=50)
    if service_id:
        templates = [
            t for t in templates if t.get("service_id") == service_id or t.get("service_slug") == service_id
        ]
    return {"templates": templates}


@router.post("/extract")
async def extract_from_utterance(
    payload: FormExtractRequest,
    request: Request,
) -> dict[str, Any]:
    repo = request.app.state.repo
    template = await repo.find_one("form_templates", {"id": payload.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Form template not found.")
    return extract_fields_from_utterance(
        template,
        payload.utterance,
        payload.existing_values,
        payload.language,
    )


@router.post("/validate")
async def validate_form(
    payload: FormValidateRequest,
    request: Request,
) -> dict[str, Any]:
    repo = request.app.state.repo
    template = await repo.find_one("form_templates", {"id": payload.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Form template not found.")
    return validate_form_values(template, payload.values, payload.language)


@router.get("/drafts")
async def list_drafts(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    drafts = await repo.find_many("form_drafts", {"user_id": user["id"], "deleted_at": None}, limit=50)
    return {"drafts": drafts}


@router.post("/draft", status_code=status.HTTP_201_CREATED)
async def create_draft(
    payload: FormDraftCreate,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    template = await repo.find_one("form_templates", {"id": payload.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Form template not found.")

    # Duplicate detection check for same user & service
    existing_drafts = await repo.find_many("form_drafts", {"user_id": user["id"], "deleted_at": None}, limit=50)
    duplicate_warning = any(
        d.get("template_id") == payload.template_id and d.get("status") == "draft" and not payload.is_practice_mode
        for d in existing_drafts
    )

    validation = validate_form_values(template, payload.values, payload.language)
    draft = await repo.insert_one(
        "form_drafts",
        {
            "user_id": user["id"],
            "service_id": payload.service_id,
            "template_id": payload.template_id,
            "values": payload.values,
            "language": payload.language,
            "is_practice_mode": payload.is_practice_mode,
            "current_step": 0,
            "status": "draft",
            "user_confirmed_review": False,
            "completion_percentage": validation["completion_percentage"],
        },
    )
    return {"draft": draft, "validation": validation, "duplicate_draft_exists": duplicate_warning}


@router.patch("/draft/{draft_id}")
async def update_draft(
    draft_id: str,
    payload: FormDraftUpdate,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    existing = await repo.find_one("form_drafts", {"id": draft_id, "user_id": user["id"], "deleted_at": None})
    if not existing:
        raise HTTPException(status_code=404, detail="Draft not found.")
    template = await repo.find_one("form_templates", {"id": existing["template_id"]})
    merged_values = {**(existing.get("values") or {}), **(payload.values or {})}
    validation = validate_form_values(template or {}, merged_values, existing.get("language", "en"))

    updates: dict[str, Any] = {
        "values": merged_values,
        "completion_percentage": validation["completion_percentage"],
    }
    if payload.current_step is not None:
        updates["current_step"] = payload.current_step
    if payload.status is not None:
        updates["status"] = payload.status
    if payload.user_confirmed_review is not None:
        updates["user_confirmed_review"] = payload.user_confirmed_review

    updated = await repo.update_one("form_drafts", {"id": draft_id, "user_id": user["id"]}, updates)
    return {"draft": updated, "validation": validation}


@router.post("/generate-pdf")
async def generate_pdf(
    payload: FormGeneratePdfRequest,
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> Response:
    if not payload.user_approved:
        raise HTTPException(
            status_code=400,
            detail="Please review your information and confirm user approval before generating the PDF.",
        )

    repo = request.app.state.repo
    template = await repo.find_one("form_templates", {"id": payload.template_id})
    if not template:
        raise HTTPException(status_code=404, detail="Form template not found.")
    service = await repo.find_one("services", {"id": template["service_id"]})
    if not service:
        raise HTTPException(status_code=404, detail="Associated service not found.")

    validation = validate_form_values(template, payload.values, payload.language)
    if not validation["is_valid"]:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Please fix form errors before generating the PDF.",
                "errors": validation["errors"],
            },
        )

    pdf_bytes = generate_application_pdf(
        service=service,
        template=template,
        values=validation["normalized_values"],
        is_practice_mode=payload.is_practice_mode,
        place=payload.place,
        declaration_date=payload.declaration_date,
        signature_data_url=payload.signature_data_url,
    )

    if user and payload.draft_id:
        await repo.update_one(
            "form_drafts",
            {"id": payload.draft_id, "user_id": user["id"]},
            {"status": "prepared", "user_confirmed_review": True, "values": validation["normalized_values"]},
        )
        await repo.insert_one(
            "audit_logs",
            {
                "user_id": user["id"],
                "action": "generate_pdf",
                "resource": f"template:{template['id']}",
            },
        )

    filename = sanitize_filename(f"accessmate-{template['service_slug']}-prepared-draft.pdf")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Document-Status": "PREPARED-DRAFT-NOT-OFFICIAL",
        },
    )
