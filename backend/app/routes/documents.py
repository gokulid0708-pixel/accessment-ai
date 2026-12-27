"""Private Document Intelligence routes: upload, OCR extraction, Talk to Your Document, deletion."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status

from app.config import settings
from app.schemas import DocumentExplainRequest, DocumentOcrRequest
from app.security import get_current_user, sanitize_filename, utc_now_iso, validate_upload_file
from app.services.document_service import (
    analyze_document_text,
    explain_document,
    extract_text_from_file,
    tesseract_available,
)

router = APIRouter(prefix="/documents", tags=["Documents"])


def _safe_doc(doc: dict[str, Any]) -> dict[str, Any]:
    # Never expose internal disk paths to clients!
    return {k: v for k, v in doc.items() if k != "storage_path"}


@router.get("/engine-status")
async def ocr_engine_status() -> dict[str, Any]:
    return {
        "pdf_text_extraction": "pypdf (available)",
        "image_ocr_tesseract": tesseract_available(),
        "ocr_languages": settings.ocr_languages,
        "max_upload_mb": settings.max_upload_mb,
        "allowed_formats": ["pdf", "jpg", "jpeg", "png"],
        "note": (
            "Tesseract OCR is available for image text extraction."
            if tesseract_available()
            else "Digital PDF text extraction is active. Tesseract binary is not installed on this server; image uploads support manual text entry fallback."
        ),
    }


@router.get("")
async def list_documents(
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    docs = await repo.find_many("documents", {"user_id": user["id"], "deleted_at": None}, limit=50)
    return {"documents": [_safe_doc(d) for d in docs]}


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    request: Request,
    file: UploadFile = File(...),
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    content = await file.read()
    ext = validate_upload_file(file.filename or "upload", file.content_type, content)
    safe_name = sanitize_filename(file.filename or f"document{ext}")
    doc_id = str(uuid.uuid4())

    user_dir = settings.local_storage_dir / user["id"]
    user_dir.mkdir(parents=True, exist_ok=True)
    storage_path = user_dir / f"{doc_id}{ext}"
    storage_path.write_bytes(content)

    # Immediately attempt extraction so user gets fast feedback
    extraction = extract_text_from_file(storage_path, ext)
    analysis = analyze_document_text(extraction["extracted_text"])

    repo = request.app.state.repo
    doc = await repo.insert_one(
        "documents",
        {
            "id": doc_id,
            "user_id": user["id"],
            "original_filename": safe_name,
            "file_ext": ext,
            "content_type": file.content_type or "application/octet-stream",
            "size_bytes": len(content),
            "storage_path": str(storage_path),
            "extracted_text": extraction["extracted_text"],
            "ocr_engine": extraction["engine"],
            "ocr_confidence": extraction["confidence"],
            "uncertain_sections": extraction["uncertain_sections"],
            "needs_manual_entry": extraction["needs_manual_entry"],
            "pages": extraction["pages"],
            "analysis": analysis,
            "extraction_message": extraction["message"],
            "uploaded_at": utc_now_iso(),
        },
    )
    await repo.insert_one(
        "audit_logs",
        {"user_id": user["id"], "action": "document_upload", "resource": f"document:{doc_id}"},
    )
    return {"document": _safe_doc(doc)}


@router.post("/ocr")
async def run_ocr(
    payload: DocumentOcrRequest,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    doc = await repo.find_one("documents", {"id": payload.document_id, "user_id": user["id"], "deleted_at": None})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if payload.manual_text_override is not None:
        text = payload.manual_text_override.strip()
        analysis = analyze_document_text(text)
        updated = await repo.update_one(
            "documents",
            {"id": doc["id"], "user_id": user["id"]},
            {
                "extracted_text": text,
                "ocr_engine": "user_verified_text",
                "ocr_confidence": "user_corrected",
                "needs_manual_entry": False,
                "uncertain_sections": [],
                "analysis": analysis,
                "extraction_message": "Text updated and saved by user.",
            },
        )
        return {"document": _safe_doc(updated or doc)}

    storage_path = Path(doc.get("storage_path", ""))
    if not storage_path.exists():
        raise HTTPException(status_code=404, detail="Stored file is no longer available.")
    extraction = extract_text_from_file(storage_path, doc.get("file_ext", ".pdf"))
    analysis = analyze_document_text(extraction["extracted_text"])
    updated = await repo.update_one(
        "documents",
        {"id": doc["id"], "user_id": user["id"]},
        {
            "extracted_text": extraction["extracted_text"],
            "ocr_engine": extraction["engine"],
            "ocr_confidence": extraction["confidence"],
            "uncertain_sections": extraction["uncertain_sections"],
            "needs_manual_entry": extraction["needs_manual_entry"],
            "pages": extraction["pages"],
            "analysis": analysis,
            "extraction_message": extraction["message"],
        },
    )
    return {"document": _safe_doc(updated or doc)}


@router.post("/explain")
async def explain(
    payload: DocumentExplainRequest,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    repo = request.app.state.repo
    doc = await repo.find_one("documents", {"id": payload.document_id, "user_id": user["id"], "deleted_at": None})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    explanation = await explain_document(
        filename=doc["original_filename"],
        extracted_text=doc.get("extracted_text", ""),
        question=payload.question,
        language=payload.language,
        mode=payload.mode,
    )
    return {"document_id": doc["id"], "filename": doc["original_filename"], **explanation}


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    request: Request,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, str]:
    repo = request.app.state.repo
    doc = await repo.find_one("documents", {"id": document_id, "user_id": user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    storage_path = Path(doc.get("storage_path", ""))
    if storage_path.exists():
        try:
            storage_path.unlink()
        except OSError:
            pass

    await repo.delete_one("documents", {"id": document_id, "user_id": user["id"]})
    await repo.insert_one(
        "audit_logs",
        {"user_id": user["id"], "action": "document_delete", "resource": f"document:{document_id}"},
    )
    return {"message": "Document permanently deleted."}
