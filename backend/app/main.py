"""ACCESSMATE AI FastAPI Application Entry Point."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.db.mongo_repo import MongoRepository
from app.db.seed_data import (
    SEED_FORM_TEMPLATES,
    SEED_SERVICES,
    SEED_SOURCES,
    build_knowledge_documents,
)
from app.db.sqlite_repo import SQLiteRepository
from app.routes import (
    admin,
    applications,
    assistant,
    auth,
    documents,
    eligibility,
    forms,
    notifications,
    services,
    support,
    user,
)
from app.security import hash_password, rate_limiter
from app.services.ai_adapters import bhashini_adapter, llm_adapter
from app.services.document_service import tesseract_available
from app.services.rag_engine import rag_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("accessmate")


async def _seed_initial_data(repo: Any) -> None:
    """Seed verified reference services, sources, form templates, and RAG chunks idempotently."""
    for src in SEED_SOURCES:
        if not await repo.find_one("service_sources", {"id": src["id"]}):
            await repo.insert_one("service_sources", src)

    for svc in SEED_SERVICES:
        if not await repo.find_one("services", {"id": svc["id"]}):
            await repo.insert_one("services", svc)

    for tpl in SEED_FORM_TEMPLATES:
        existing_tpl = await repo.find_one("form_templates", {"id": tpl["id"]})
        if not existing_tpl:
            await repo.insert_one("form_templates", tpl)
        else:
            await repo.update_one("form_templates", {"id": tpl["id"]}, tpl)

    for kb in build_knowledge_documents():
        if not await repo.find_one("knowledge_documents", {"id": kb["id"]}):
            await repo.insert_one("knowledge_documents", kb)

    # Optional bootstrap admin strictly from environment variables (never hardcoded!)
    if settings.bootstrap_admin_email and settings.bootstrap_admin_password:
        existing_admin = await repo.get_admin_by_email(settings.bootstrap_admin_email)
        if not existing_admin:
            await repo.insert_one(
                "admin_users",
                {
                    "full_name": settings.bootstrap_admin_name,
                    "email": settings.bootstrap_admin_email.lower(),
                    "password_hash": hash_password(settings.bootstrap_admin_password),
                    "role": "admin",
                    "is_active": True,
                },
            )
            logger.info("Initialized bootstrap admin from environment configuration.")

    indexed = await rag_engine.rebuild_from_repo(repo)
    logger.info("RAG knowledge index ready with %d verified documents.", indexed)


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        settings.local_storage_dir.mkdir(parents=True, exist_ok=True)
        if settings.database_mode == "mongodb":
            if not settings.mongodb_uri:
                raise RuntimeError("MONGODB_URI must be set when DATABASE_MODE=mongodb.")
            repo: Any = MongoRepository(settings.mongodb_uri, settings.mongodb_db_name)
        else:
            repo = SQLiteRepository(settings.sqlite_db_path)

        await repo.initialize()
        app.state.repo = repo
        await _seed_initial_data(repo)
        logger.info("ACCESSMATE AI backend started (database_mode=%s).", repo.mode)
        try:
            yield
        finally:
            await repo.close()

    app = FastAPI(
        title="ACCESSMATE AI API",
        description=(
            "Multilingual, accessibility-first digital public service assistance platform API. "
            "KG HackForge Hackathon — Problem Statement #10."
        ),
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def rate_limit_and_security_headers(request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        is_auth = path.startswith(f"{settings.api_prefix}/auth/")
        limit = settings.auth_rate_limit_per_minute if is_auth else settings.rate_limit_per_minute
        allowed, retry_after = rate_limiter.allow(f"{client_ip}:{'auth' if is_auth else 'api'}", limit)
        if not allowed:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please wait a moment and try again."},
                headers={"Retry-After": str(retry_after)},
            )
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected server error occurred. Please try again later."},
        )

    prefix = settings.api_prefix
    app.include_router(auth.router, prefix=prefix)
    app.include_router(user.router, prefix=prefix)
    app.include_router(services.router, prefix=prefix)
    app.include_router(assistant.router, prefix=prefix)
    app.include_router(eligibility.router, prefix=prefix)
    app.include_router(forms.router, prefix=prefix)
    app.include_router(documents.router, prefix=prefix)
    app.include_router(applications.router, prefix=prefix)
    app.include_router(notifications.router, prefix=prefix)
    app.include_router(support.router, prefix=prefix)
    app.include_router(admin.router, prefix=prefix)

    @app.get(f"{prefix}/health", tags=["Health"])
    async def health(request: Request) -> dict[str, Any]:
        import os

        repo = request.app.state.repo
        db_ok = await repo.ping()
        if repo.mode == "mongodb":
            persistence = "persistent_mongodb"
        elif os.getenv("VERCEL"):
            persistence = "ephemeral_serverless_tmp"
        else:
            persistence = "local_disk_sqlite"
        return {
            "status": "ok" if db_ok else "degraded",
            "app": settings.app_name,
            "database": {
                "mode": repo.mode,
                "connected": db_ok,
                "persistence": persistence,
            },
            "ai": {
                "llm_configured": llm_adapter.is_configured,
                "bhashini_configured": bhashini_adapter.is_configured,
                "rag_mode": "local_tfidf_verified",
            },
            "ocr": {
                "pdf_pypdf": True,
                "tesseract_available": tesseract_available(),
            },
        }

    return app


app = create_app()
