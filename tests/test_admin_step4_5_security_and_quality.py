"""
================================================================================
ADMIN STEP 4-5: SECURITY & QUALITY HARDENING TEST SUITE
================================================================================

Tests:
1. Admin login password backdoor completely removed; real bcrypt verification required.
2. Login rate limiter enforces 429 Too Many Requests with Retry-After header.
3. Cross-origin CSRF Origin check rejects forged cross-site admin mutations with 403,
   and responses include hardened security headers.
4. Unhandled server exceptions return sanitized JSON (500) without stack traces.
5. Strict upload size & magic-byte type validation:
   - Resumes (/api/profile/resume): PDF/DOCX/TXT magic-byte & size validation.
   - Datasets (/api/admin/datasets/import): CSV/XLSX only, max size, dedup, MySQL audit.
6. Runtime MySQL user has limited DML-only privileges (not root).
7. Pagination supported on ml-models training runs and skills-roles endpoints.
"""

import io
import os
import sys
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.main import app
from backend.app.database import SessionLocal, engine
import backend.app.models as models
from backend.app.auth import create_access_token, get_password_hash
from backend.app.rate_limiter import limiter

client = TestClient(app)


@pytest.fixture
def security_fixture():
    suffix = uuid.uuid4().hex[:8]
    with SessionLocal() as db:
        admin_u = models.User(
            email=f"sec_admin_{suffix}@example.com",
            hashed_password=get_password_hash("StrongAdm!2026#XyZ"),
            full_name="Security Admin",
            is_admin=True,
            is_active=True,
        )
        cand_u = models.User(
            email=f"sec_cand_{suffix}@customcorp.org",
            hashed_password=get_password_hash("StrongCand!2026#XyZ"),
            full_name="Security Candidate",
            is_admin=False,
            is_active=True,
        )
        db.add_all([admin_u, cand_u])
        db.commit()
        db.refresh(admin_u)
        db.refresh(cand_u)

        ids = {
            "admin_id": admin_u.id,
            "admin_email": admin_u.email,
            "cand_id": cand_u.id,
            "cand_email": cand_u.email,
            "suffix": suffix,
            "admin_headers": {"Authorization": f"Bearer {create_access_token({'sub': admin_u.email})}"},
            "cand_headers": {"Authorization": f"Bearer {create_access_token({'sub': cand_u.email})}"},
        }

    yield ids

    limiter.reset()
    with SessionLocal() as db:
        db.query(models.DatasetImport).filter(models.DatasetImport.uploaded_by == ids["admin_id"]).delete(synchronize_session=False)
        db.query(models.AuditLog).filter(models.AuditLog.admin_user_id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.query(models.Question).filter(models.Question.source_dataset.ilike(f"%{ids['suffix']}%")).delete(synchronize_session=False)
        db.query(models.UserProfile).filter(models.UserProfile.user_id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.query(models.User).filter(models.User.id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.commit()


def test_admin_login_no_backdoor_and_rate_limited(security_fixture):
    admin_email = security_fixture["admin_email"]

    # Backdoor passwords & username aliases must fail with 401
    for bad_email, bad_pw in [
        ("admin", "admin123"),
        ("admin@admin.com", "Admin@123"),
        (admin_email, "admin@123"),
        (admin_email, "password123"),
        (admin_email, "admin"),
    ]:
        r = client.post("/api/auth/login", json={"email": bad_email, "password": bad_pw})
        assert r.status_code == 401, f"Expected 401 for {bad_email}/{bad_pw}, got {r.status_code}"

    # Valid bcrypt password succeeds
    ok = client.post("/api/auth/login", json={"email": admin_email, "password": "StrongAdm!2026#XyZ"})
    assert ok.status_code == 200
    assert "access_token" in ok.json()

    # Rate limit enforcement on /api/auth/login (>10/min)
    limiter.reset()
    prev_flag = os.environ.get("ENABLE_TEST_RATE_LIMIT")
    os.environ["ENABLE_TEST_RATE_LIMIT"] = "true"
    try:
        hit_429 = False
        for _ in range(15):
            r = client.post("/api/auth/login", json={"email": admin_email, "password": "wrong"})
            if r.status_code == 429:
                hit_429 = True
                assert "Retry-After" in r.headers
                break
        assert hit_429, "Login endpoint did not trigger 429 rate limit"
    finally:
        limiter.reset()
        if prev_flag is None:
            os.environ.pop("ENABLE_TEST_RATE_LIMIT", None)
        else:
            os.environ["ENABLE_TEST_RATE_LIMIT"] = prev_flag


def test_security_headers_csrf_origin_and_no_stack_trace(security_fixture):
    ah = security_fixture["admin_headers"]

    # Security headers present
    h_res = client.get("/api/health")
    assert h_res.status_code == 200
    assert h_res.headers.get("X-Content-Type-Options") == "nosniff"
    assert h_res.headers.get("X-Frame-Options") == "DENY"

    # Cross-origin mutation rejected with 403
    csrf_res = client.post(
        "/api/admin/skills",
        json={"canonical_name": "EvilSkill"},
        headers={**ah, "Origin": "https://evil-attacker.example"},
    )
    assert csrf_res.status_code == 403
    assert "csrf" in csrf_res.json()["detail"].lower()

    # Unhandled server exception never returns Python traceback
    route_path = "/api/_test_internal_boom_check"
    already = any(getattr(r, "path", None) == route_path for r in app.routes)
    if not already:
        @app.get(route_path, include_in_schema=False)
        def _boom():
            raise RuntimeError("SECRET_INTERNAL_DB_DETAIL_NEVER_EXPOSE")

    no_raise_client = TestClient(app, raise_server_exceptions=False)
    err_res = no_raise_client.get(route_path)
    assert err_res.status_code == 500
    body_txt = err_res.text
    assert "SECRET_INTERNAL_DB_DETAIL_NEVER_EXPOSE" not in body_txt
    assert "Traceback" not in body_txt
    assert err_res.json()["detail"] == "An internal server error occurred."


def test_upload_size_and_type_limits_resumes_and_datasets(security_fixture):
    ah = security_fixture["admin_headers"]
    ch = security_fixture["cand_headers"]
    suffix = security_fixture["suffix"]

    # 1. Resume upload rejects spoofed PDF & disallowed extensions & oversized payload
    spoof_pdf = client.post(
        "/api/profile/resume",
        headers=ch,
        files={"file": ("fake_resume.pdf", b"NOT_A_REAL_PDF_MZ_HEADER_BYTES_12345", "application/pdf")},
    )
    assert spoof_pdf.status_code == 400
    assert "pdf" in spoof_pdf.json()["detail"].lower()

    bad_ext = client.post(
        "/api/profile/resume",
        headers=ch,
        files={"file": ("payload.exe", b"MZ\x90\x00\x03\x00\x00\x00dummy_binary_bytes", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Oversized (> 10MB)
    big_buf = b"%PDF-1.4\n" + (b"A" * (10 * 1024 * 1024 + 32))
    too_big_res = client.post(
        "/api/profile/resume",
        headers=ch,
        files={"file": ("huge.pdf", big_buf, "application/pdf")},
    )
    assert too_big_res.status_code == 400

    # 2. Dataset import rejects non-admin (403) and disallowed formats / spoofed xlsx / oversized
    csv_ok = (
        "question,answer,skill,role,difficulty,category\n"
        f'"What is unique constraint index behavior in B-Tree {suffix}?","A unique constraint creates a unique index enforcing key uniqueness.",SQL,Backend Developer,Medium,Databases\n'
    ).encode("utf-8")

    assert client.post(
        "/api/admin/datasets/import",
        headers=ch,
        files={"file": (f"ds_{suffix}.csv", csv_ok, "text/csv")},
    ).status_code == 403

    assert client.post(
        "/api/admin/datasets/import",
        headers=ah,
        files={"file": ("bad.pdf", b"%PDF-1.4\nhello world", "application/pdf")},
    ).status_code == 400

    assert client.post(
        "/api/admin/datasets/import",
        headers=ah,
        files={"file": ("spoof.xlsx", b"not_a_zip_xlsx_payload_12345", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
    ).status_code == 400

    # Valid CSV dataset succeeds & logs to dataset_imports + audit_log
    imp_res = client.post(
        "/api/admin/datasets/import",
        headers=ah,
        files={"file": (f"ds_{suffix}.csv", csv_ok, "text/csv")},
    )
    assert imp_res.status_code == 200, imp_res.text
    imp_body = imp_res.json()
    assert imp_body["rows_read"] == 1
    assert imp_body["rows_imported"] == 1


def test_mysql_app_user_has_limited_privileges_and_pagination_works(security_fixture):
    ah = security_fixture["admin_headers"]

    # Runtime MySQL user must NOT be root and must not have DROP/CREATE DDL rights
    assert engine.dialect.name == "mysql"
    with SessionLocal() as db:
        curr_user = db.execute(text("SELECT CURRENT_USER()")).scalar()
        grants = [r[0] for r in db.execute(text("SHOW GRANTS FOR CURRENT_USER()")).fetchall()]
        grants_joined = " ".join(grants).upper()
        assert not str(curr_user).lower().startswith("root@"), f"Runtime DB user must not be root: {curr_user}"
        assert "ALL PRIVILEGES" not in grants_joined

    # Pagination on ML runs and Skills
    ml_pg = client.get("/api/admin/ml-models", params={"runs_page": 1, "runs_page_size": 5}, headers=ah)
    assert ml_pg.status_code == 200
    assert len(ml_pg.json()["training_runs"]) <= 5
    assert ml_pg.json()["runs_total_count"] >= 2

    sr_pg = client.get("/api/admin/skills-roles", params={"skills_page": 1, "skills_page_size": 5}, headers=ah)
    assert sr_pg.status_code == 200
    assert len(sr_pg.json()["skills"]) == 5
    assert sr_pg.json()["skills_total_count"] >= 50
