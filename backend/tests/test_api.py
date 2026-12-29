"""Comprehensive integration tests for ACCESSMATE AI FastAPI backend."""

from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas


def _make_sample_pdf(text: str) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 750
    for line in text.splitlines():
        c.drawString(50, y, line)
        y -= 20
    c.save()
    return buf.getvalue()


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_accessmate.db"
    upload_dir = tmp_path / "uploads"
    monkeypatch.setenv("DATABASE_MODE", "sqlite")
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("JWT_SECRET", "test-secret-key-at-least-32-chars-long-xyz")
    monkeypatch.setenv("BOOTSTRAP_ADMIN_EMAIL", "admin@test.local")
    monkeypatch.setenv("BOOTSTRAP_ADMIN_PASSWORD", "AdminSecure123!")

    from app import config as cfg_mod
    from app import main as main_mod

    test_settings = cfg_mod.Settings(
        app_env="testing",
        jwt_secret="test-secret-key-at-least-32-chars-long-xyz",
        database_mode="sqlite",
        sqlite_db_path=db_file,
        local_storage_dir=upload_dir,
        bootstrap_admin_email="admin@test.local",
        bootstrap_admin_password="AdminSecure123!",
        rate_limit_per_minute=1000,
        auth_rate_limit_per_minute=1000,
    )
    monkeypatch.setattr(cfg_mod, "settings", test_settings)
    monkeypatch.setattr(main_mod, "settings", test_settings)
    from app.routes import auth as auth_mod, documents as docs_mod

    monkeypatch.setattr(auth_mod, "settings", test_settings)
    monkeypatch.setattr(docs_mod, "settings", test_settings)

    app = main_mod.create_app()
    with TestClient(app) as c:
        yield c


def _register_and_headers(client: TestClient, email: str = "kavitha@example.com", password: str = "StrongPass123!") -> tuple[dict[str, str], dict]:
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Kavitha Demo",
            "email": email,
            "password": password,
            "preferred_language": "ta",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data["user"]


def test_health_and_capabilities(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["database"]["connected"] is True
    assert body["database"]["mode"] == "sqlite"

    caps = client.get("/api/assistant/capabilities")
    assert caps.status_code == 200
    assert "ta" in caps.json()["languages"]


def test_auth_and_accessibility_persistence(client: TestClient):
    headers, user = _register_and_headers(client)
    assert user["preferred_language"] == "ta"

    # Duplicate email rejected
    dup = client.post(
        "/api/auth/register",
        json={"full_name": "Dup", "email": "kavitha@example.com", "password": "StrongPass123!"},
    )
    assert dup.status_code == 409

    # /me works
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "kavitha@example.com"

    # Update accessibility preferences
    upd = client.patch(
        "/api/user/accessibility",
        headers=headers,
        json={"high_contrast": True, "text_scale": 1.25, "speech_rate": 0.9, "simplified_ui": True},
    )
    assert upd.status_code == 200
    acc = upd.json()["accessibility"]
    assert acc["high_contrast"] is True
    assert acc["text_scale"] == 1.25


def test_services_search_and_detail(client: TestClient):
    res = client.get("/api/services")
    assert res.status_code == 200
    items = res.json()["items"]
    assert len(items) >= 8

    search = client.get("/api/services/search?q=income")
    assert search.status_code == 200
    assert any(s["slug"] == "income_certificate" for s in search.json()["items"])

    detail = client.get("/api/services/svc-income-certificate")
    assert detail.status_code == 200
    assert detail.json()["service"]["official_website"] == "https://www.tnesevai.tn.gov.in/"
    assert len(detail.json()["form_templates"]) >= 1


def test_multilingual_assistant_and_honest_unverified_fallback(client: TestClient):
    # Tamil/Tanglish mixed query from spec!
    r_ta = client.post(
        "/api/assistant/chat",
        json={"message": "எனக்கு income certificate apply பண்ணணும்.", "language": "ta"},
    )
    assert r_ta.status_code == 200
    body = r_ta.json()
    assert body["verified"] is True
    assert body["intent"]["service_slug"] == "income_certificate"
    assert len(body["citations"]) >= 1

    # Unrelated query must NOT fabricate government facts
    r_unk = client.post(
        "/api/assistant/chat",
        json={"message": "mars space passport renewal fees 2099", "language": "en"},
    )
    assert r_unk.status_code == 200
    assert r_unk.json()["verified"] is False


def test_eligibility_three_outcomes(client: TestClient):
    # Missing info -> additional_info_required
    r1 = client.post(
        "/api/eligibility/check",
        json={"service_id": "svc-income-certificate", "answers": {}, "language": "en"},
    )
    assert r1.status_code == 200
    assert r1.json()["outcome"] == "additional_info_required"

    # All met -> criteria_satisfied
    r2 = client.post(
        "/api/eligibility/check",
        json={
            "service_id": "svc-income-certificate",
            "answers": {"residency_tn": True, "has_address_proof": True, "has_income_proof": True},
            "language": "en",
        },
    )
    assert r2.status_code == 200
    assert r2.json()["outcome"] == "criteria_satisfied"

    # Unmet rule -> criteria_unmet
    r3 = client.post(
        "/api/eligibility/check",
        json={
            "service_id": "svc-income-certificate",
            "answers": {"residency_tn": False, "has_address_proof": True, "has_income_proof": True},
            "language": "en",
        },
    )
    assert r3.status_code == 200
    assert r3.json()["outcome"] == "criteria_unmet"


def test_smart_form_extract_validate_draft_and_pdf(client: TestClient):
    headers, _ = _register_and_headers(client, email="arun@example.com")

    ext = client.post(
        "/api/forms/extract",
        json={
            "template_id": "tpl-income-certificate",
            "utterance": "My name is Arun Kumar, mobile 9876543210, Coimbatore, annual income 120000 for scholarship",
            "existing_values": {},
            "language": "en",
        },
    )
    assert ext.status_code == 200
    extracted = ext.json()["extracted_fields"]
    assert extracted["applicant_name"] == "Arun Kumar"
    assert extracted["mobile_number"] == "9876543210"
    assert extracted["district"] == "Coimbatore"
    assert extracted["annual_family_income"] == 120000

    valid_vals = {
        "applicant_name": "Arun Kumar",
        "parent_or_spouse_name": "Meenakshi Kumar",
        "date_of_birth": "2002-05-14",
        "gender": "Male",
        "mobile_number": "9876543210",
        "district": "Coimbatore",
        "address": "12 Sample Road, Coimbatore 641001",
        "annual_family_income": 120000,
        "income_source": "Agriculture",
        "purpose": "College Scholarship",
    }

    # Draft creation
    draft_resp = client.post(
        "/api/forms/draft",
        headers=headers,
        json={
            "service_id": "svc-income-certificate",
            "template_id": "tpl-income-certificate",
            "values": valid_vals,
            "language": "en",
        },
    )
    assert draft_resp.status_code == 201
    draft_id = draft_resp.json()["draft"]["id"]

    # PDF requires explicit user approval
    blocked = client.post(
        "/api/forms/generate-pdf",
        headers=headers,
        json={"template_id": "tpl-income-certificate", "values": valid_vals, "user_approved": False},
    )
    assert blocked.status_code == 400

    # With approval + signature + place/date -> valid PDF bytes
    sample_sig = (
        "data:image/png;base64,"
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    pdf_resp = client.post(
        "/api/forms/generate-pdf",
        headers=headers,
        json={
            "template_id": "tpl-income-certificate",
            "draft_id": draft_id,
            "values": valid_vals,
            "user_approved": True,
            "place": "Coimbatore",
            "declaration_date": "29/12/2026",
            "signature_data_url": sample_sig,
        },
    )
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")

    # Reject non-PNG signature data URLs
    bad_sig = client.post(
        "/api/forms/generate-pdf",
        headers=headers,
        json={
            "template_id": "tpl-income-certificate",
            "values": valid_vals,
            "user_approved": True,
            "signature_data_url": "data:text/html,<script>alert(1)</script>",
        },
    )
    assert bad_sig.status_code == 422


def test_document_upload_explain_and_ownership_isolation(client: TestClient):
    headers_a, _ = _register_and_headers(client, email="usera@example.com")
    headers_b, _ = _register_and_headers(client, email="userb@example.com")

    sample_pdf = _make_sample_pdf(
        "Notice: Application Rejected due to missing Income Certificate.\n"
        "Please submit required documents by 2026-12-30.\n"
        "Fee required: Rs. 60.\n"
    )
    up = client.post(
        "/api/documents/upload",
        headers=headers_a,
        files={"file": ("notice.pdf", sample_pdf, "application/pdf")},
    )
    assert up.status_code == 201, up.text
    doc = up.json()["document"]
    assert "storage_path" not in doc
    assert "2026-12-30" in doc["analysis"]["important_dates"]
    assert len(doc["analysis"]["rejection_indicators"]) >= 1

    # Explain rejection
    exp = client.post(
        "/api/documents/explain",
        headers=headers_a,
        json={"document_id": doc["id"], "language": "en", "mode": "rejection_explain"},
    )
    assert exp.status_code == 200
    assert "missing Income Certificate" in exp.json()["summary"]

    # User B MUST NOT access or delete User A's document
    deny_exp = client.post(
        "/api/documents/explain",
        headers=headers_b,
        json={"document_id": doc["id"], "language": "en"},
    )
    assert deny_exp.status_code == 404
    deny_del = client.delete(f"/api/documents/{doc['id']}", headers=headers_b)
    assert deny_del.status_code == 404

    # User A deletes cleanly
    ok_del = client.delete(f"/api/documents/{doc['id']}", headers=headers_a)
    assert ok_del.status_code == 200


def test_support_consent_and_admin_rbac(client: TestClient):
    headers, _ = _register_and_headers(client, email="member@example.com")

    # Sharing docs without consent must be rejected
    bad_sup = client.post(
        "/api/support/requests",
        headers=headers,
        json={
            "subject": "Need help reading notice",
            "description": "Please help me understand my rejection notice in Tamil.",
            "consent_share_document_ids": ["fake-doc-id"],
            "share_consent_given": False,
        },
    )
    assert bad_sup.status_code == 400

    # Normal user blocked from admin dashboard
    unauth_admin = client.get("/api/admin/dashboard", headers=headers)
    assert unauth_admin.status_code == 403

    # Admin login succeeds using env-configured bootstrap admin
    adm_login = client.post(
        "/api/auth/admin/login",
        json={"email": "admin@test.local", "password": "AdminSecure123!"},
    )
    assert adm_login.status_code == 200
    adm_headers = {"Authorization": f"Bearer {adm_login.json()['access_token']}"}
    dash = client.get("/api/admin/dashboard", headers=adm_headers)
    assert dash.status_code == 200
    assert dash.json()["counts"]["services"] >= 8
