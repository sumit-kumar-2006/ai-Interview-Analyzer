"""
STAGE 3: User & Admin End-to-End Edge-Case & Negative Security Tests.
"""

import uuid
from fastapi.testclient import TestClient

from backend.app.auth import create_access_token, get_password_hash
from backend.app.database import SessionLocal
from backend.app.evaluator import AnswerEvaluator
from backend.app.main import app
from backend.app import models

client = TestClient(app)


def test_negative_auth_and_non_admin_403_across_admin_endpoints():
    email = f"qa_stage3_{uuid.uuid4().hex[:8]}@example.com"
    with SessionLocal() as db:
        u = models.User(email=email, hashed_password=get_password_hash("CorrectPass123!"), full_name="QA Stage3 User", is_admin=False)
        db.add(u)
        db.commit()
        db.refresh(u)
        uid = u.id

    try:
        # 1. Wrong password -> 401
        bad_login = client.post("/api/auth/login", json={"email": email, "password": "WrongPassword!"})
        assert bad_login.status_code == 401

        # 2. Invalid/expired JWT token -> 401
        bad_tok = client.get("/api/admin/dashboard", headers={"Authorization": "Bearer invalid.jwt.token"})
        assert bad_tok.status_code == 401

        # 3. Valid candidate token gets 403 on every Admin endpoint
        tok = create_access_token({"sub": str(uid)})
        ch = {"Authorization": f"Bearer {tok}"}
        for ep in (
            "/api/admin/dashboard",
            "/api/admin/users",
            "/api/admin/interviews",
            "/api/admin/questions",
            "/api/admin/ml-models",
            "/api/admin/settings",
            "/api/admin/audit-logs",
        ):
            r = client.get(ep, headers=ch)
            assert r.status_code == 403, f"Expected 403 for {ep}, got {r.status_code}"

        # 4. Empty resume upload -> 400
        r_empty = client.post("/api/profile/resume", headers=ch, files={"file": ("empty.txt", b"", "text/plain")})
        assert r_empty.status_code in (400, 422)
    finally:
        with SessionLocal() as db:
            db.query(models.UserProfile).filter(models.UserProfile.user_id == uid).delete(synchronize_session=False)
            db.query(models.User).filter(models.User.id == uid).delete(synchronize_session=False)
            db.commit()


def test_evaluator_special_chars_and_very_long_padded_answer():
    ev = AnswerEvaluator()
    q = "What is SQL injection?"
    ref = "SQL injection occurs when untrusted input alters SQL query structure; parameterized queries prevent it."

    # Special chars / XSS payload safely handled
    res_spec = ev.evaluate(q, "<script>alert('xss')</script> ; DROP TABLE users; --", ref)
    assert res_spec["final_score"] <= 20.0

    # Very long padded answer penalized (*0.70)
    padded = (ref + " ") + ("extra filler words padding explanation " * 45)
    res_pad = ev.evaluate(q, padded, ref)
    assert res_pad["final_score"] < 80.0
