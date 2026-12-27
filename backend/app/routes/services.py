"""Public service directory & search routes."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request

from app.db.seed_data import SERVICE_CATEGORIES

router = APIRouter(prefix="/services", tags=["Services"])


@router.get("/categories")
async def list_categories() -> dict[str, Any]:
    return {"categories": SERVICE_CATEGORIES}


@router.get("/search")
async def search_services(
    request: Request,
    q: str = Query(default="", max_length=200),
    category: str | None = Query(default=None),
    limit: int = Query(default=25, ge=1, le=100),
) -> dict[str, Any]:
    repo = request.app.state.repo
    all_services = await repo.find_many("services", {"deleted_at": None}, limit=200)
    query = q.strip().lower()

    results = []
    for svc in all_services:
        if category and category != "all" and svc.get("category") != category:
            continue
        if query:
            haystack = " ".join(
                [
                    str(svc.get("slug", "")),
                    str(svc.get("category", "")),
                    " ".join(str(v) for v in (svc.get("title") or {}).values()),
                    " ".join(str(v) for v in (svc.get("description") or {}).values()),
                ]
            ).lower()
            if query not in haystack:
                continue
        results.append(svc)

    return {"items": results[:limit], "total": len(results), "query": q}


@router.get("")
async def list_services(
    request: Request,
    category: str | None = Query(default=None),
    popular: bool | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    repo = request.app.state.repo
    filters: dict[str, Any] = {"deleted_at": None}
    if category and category != "all":
        filters["category"] = category
    docs = await repo.find_many("services", filters, limit=200)
    if popular is True:
        docs = [d for d in docs if d.get("is_popular")]
    total = len(docs)
    return {
        "items": docs[offset : offset + limit],
        "total": total,
        "categories": SERVICE_CATEGORIES,
    }


@router.get("/{service_id}")
async def get_service(service_id: str, request: Request) -> dict[str, Any]:
    repo = request.app.state.repo
    svc = await repo.find_one("services", {"id": service_id, "deleted_at": None})
    if not svc:
        svc = await repo.find_one("services", {"slug": service_id, "deleted_at": None})
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found.")
    templates = await repo.find_many("form_templates", {"deleted_at": None}, limit=50)
    matching_templates = [t for t in templates if t.get("service_id") == svc["id"]]
    return {"service": svc, "form_templates": matching_templates}
