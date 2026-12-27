"""Protected Admin Dashboard routes (strict server-side RBAC)."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.schemas import ServiceCreateUpdate, SourceCreateRequest
from app.security import require_admin, utc_now_iso
from app.services.rag_engine import rag_engine

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
async def admin_dashboard(
    request: Request,
    admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    return {
        "admin": {"id": admin["id"], "email": admin["email"], "full_name": admin["full_name"]},
        "database_mode": repo.mode,
        "counts": {
            "users": await repo.count("users", {"deleted_at": None}),
            "services": await repo.count("services", {"deleted_at": None}),
            "sources": await repo.count("service_sources"),
            "applications": await repo.count("applications", {"deleted_at": None}),
            "form_drafts": await repo.count("form_drafts", {"deleted_at": None}),
            "support_requests": await repo.count("support_requests"),
            "feedback": await repo.count("feedback"),
            "knowledge_documents": await repo.count("knowledge_documents", {"deleted_at": None}),
            "audit_logs": await repo.count("audit_logs"),
        },
        "recent_audit_logs": await repo.find_many("audit_logs", limit=15),
        "recent_feedback": await repo.find_many("feedback", limit=10),
        "recent_support_requests": await repo.find_many("support_requests", limit=10),
    }


@router.get("/services")
async def admin_list_services(
    request: Request,
    _admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    items = await repo.find_many("services", {"deleted_at": None}, limit=200)
    return {"services": items}


@router.post("/services", status_code=status.HTTP_201_CREATED)
async def admin_create_service(
    payload: ServiceCreateUpdate,
    request: Request,
    admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    existing = await repo.find_one("services", {"slug": payload.slug, "deleted_at": None})
    if existing:
        raise HTTPException(status_code=409, detail="A service with this slug already exists.")

    svc_id = f"svc-{payload.slug.replace('_', '-')}-{str(uuid.uuid4())[:6]}"
    doc = await repo.insert_one("services", {"id": svc_id, **payload.model_dump()})
    await repo.insert_one(
        "service_versions",
        {"service_id": svc_id, "version": 1, "snapshot": doc, "updated_by": admin["id"]},
    )
    # Keep RAG knowledge index synchronized
    await repo.insert_one(
        "knowledge_documents",
        {
            "id": f"kb-{payload.slug}",
            "service_slug": payload.slug,
            "title": payload.title.get("en", payload.slug),
            "category": payload.category,
            "content": f"Service: {payload.title.get('en', '')}. {payload.description.get('en', '')} Official website: {payload.official_website or ''}.",
            "url": payload.official_website,
            "last_verified_date": payload.last_verified_date,
            "verification_status": payload.verification_status,
        },
    )
    await rag_engine.rebuild_from_repo(repo)
    await repo.insert_one(
        "audit_logs",
        {"user_id": admin["id"], "action": "admin_create_service", "resource": f"service:{svc_id}"},
    )
    return {"service": doc}


@router.patch("/services/{service_id}")
async def admin_update_service(
    service_id: str,
    payload: ServiceCreateUpdate,
    request: Request,
    admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    existing = await repo.find_one("services", {"id": service_id, "deleted_at": None})
    if not existing:
        raise HTTPException(status_code=404, detail="Service not found.")
    updated = await repo.update_one("services", {"id": service_id}, payload.model_dump())
    await repo.insert_one(
        "service_versions",
        {"service_id": service_id, "snapshot": updated, "updated_by": admin["id"]},
    )
    await rag_engine.rebuild_from_repo(repo)
    await repo.insert_one(
        "audit_logs",
        {"user_id": admin["id"], "action": "admin_update_service", "resource": f"service:{service_id}"},
    )
    return {"service": updated}


@router.delete("/services/{service_id}")
async def admin_delete_service(
    service_id: str,
    request: Request,
    admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, str]:
    repo = request.app.state.repo
    existing = await repo.find_one("services", {"id": service_id, "deleted_at": None})
    if not existing:
        raise HTTPException(status_code=404, detail="Service not found.")
    await repo.update_one("services", {"id": service_id}, {"deleted_at": utc_now_iso()})
    await rag_engine.rebuild_from_repo(repo)
    await repo.insert_one(
        "audit_logs",
        {"user_id": admin["id"], "action": "admin_delete_service", "resource": f"service:{service_id}"},
    )
    return {"message": "Service soft-deleted."}


@router.get("/sources")
async def admin_list_sources(
    request: Request,
    _admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    sources = await repo.find_many("service_sources", limit=200)
    return {"sources": sources}


@router.post("/sources", status_code=status.HTTP_201_CREATED)
async def admin_create_source(
    payload: SourceCreateRequest,
    request: Request,
    admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    doc = await repo.insert_one("service_sources", payload.model_dump())
    await repo.insert_one(
        "audit_logs",
        {"user_id": admin["id"], "action": "admin_create_source", "resource": f"source:{doc['id']}"},
    )
    return {"source": doc}


@router.get("/analytics")
async def admin_analytics(
    request: Request,
    _admin: dict[str, Any] = Depends(require_admin),
) -> dict[str, Any]:
    repo = request.app.state.repo
    services = await repo.find_many("services", {"deleted_at": None}, limit=200)
    category_counts: dict[str, int] = {}
    for s in services:
        cat = str(s.get("category", "other"))
        category_counts[cat] = category_counts.get(cat, 0) + 1

    logs = await repo.find_many("audit_logs", limit=200)
    action_counts: dict[str, int] = {}
    for log in logs:
        act = str(log.get("action", "unknown"))
        action_counts[act] = action_counts.get(act, 0) + 1

    messages = await repo.find_many("messages", limit=500)
    lang_counts: dict[str, int] = {}
    for m in messages:
        lg = str(m.get("language", "en"))
        lang_counts[lg] = lang_counts.get(lg, 0) + 1

    return {
        "services_by_category": category_counts,
        "audit_actions": action_counts,
        "messages_by_language": lang_counts,
        "total_messages": len(messages),
        "total_documents_stored": await repo.count("documents", {"deleted_at": None}),
        "total_applications_prepared": await repo.count("applications", {"deleted_at": None}),
        "note": "Aggregate usage analytics only — private document contents are never exposed in admin analytics.",
    }
