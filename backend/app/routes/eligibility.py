"""Rules-based eligibility check routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request

from app.schemas import EligibilityCheckRequest
from app.security import get_optional_user
from app.services.eligibility_service import evaluate_eligibility

router = APIRouter(prefix="/eligibility", tags=["Eligibility"])


@router.post("/check")
async def check_eligibility(
    payload: EligibilityCheckRequest,
    request: Request,
    user: dict[str, Any] | None = Depends(get_optional_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    service = await repo.find_one("services", {"id": payload.service_id, "deleted_at": None})
    if not service:
        service = await repo.find_one("services", {"slug": payload.service_id, "deleted_at": None})
    if not service:
        raise HTTPException(status_code=404, detail="Service not found.")

    result = evaluate_eligibility(service, payload.answers, payload.language)
    saved_id = None
    if payload.save_result and user:
        doc = await repo.insert_one(
            "eligibility_results",
            {
                "user_id": user["id"],
                "service_id": service["id"],
                "service_title": result.service_title,
                "outcome": result.outcome,
                "answers": payload.answers,
                "rule_results": [r.model_dump() for r in result.rule_results],
            },
        )
        saved_id = doc["id"]
    data = result.model_dump()
    data["saved_record_id"] = saved_id
    return data
