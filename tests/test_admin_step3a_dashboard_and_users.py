"""
================================================================================
ADMIN STEP 3A: DASHBOARD SQL AGGREGATES & USERS MANAGEMENT TEST SUITE
================================================================================

Tests:
1. Every admin endpoint rejects unauthenticated (401) and non-admin (403) callers on the server.
2. Dashboard KPIs & all 6 SQL aggregate charts match exact MySQL SQL queries on a
   controlled isolated dataset (and return empty arrays on an empty date range).
3. 60-second server cache hit & refresh bypass behavior.
4. Users server-side pagination, search, role/status filters, detail view (profile,
   resume skills, session history, avg score), activate/deactivate enforcement on login/JWT,
   soft delete with deleted_at, and audit_log entries recorded for every action.
"""

import os
import sys
import uuid
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.main import app
from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.auth import create_access_token, get_password_hash
from backend.app.api.admin import invalidate_admin_dashboard_cache

client = TestClient(app)


@pytest.fixture
def admin_dataset_fixture():
    invalidate_admin_dashboard_cache()
    suffix = uuid.uuid4().hex[:8]
    with SessionLocal() as db:
        admin_u = models.User(
            email=f"step3a_admin_{suffix}@example.com",
            hashed_password=get_password_hash("AdminPass#2026"),
            full_name="Step3a Admin",
            is_admin=True,
            is_active=True,
        )
        cand_u1 = models.User(
            email=f"step3a_alice_{suffix}@customcorp.org",
            hashed_password=get_password_hash("AlicePass#2026"),
            full_name="Alice Quantum",
            is_admin=False,
            is_active=True,
        )
        cand_u2 = models.User(
            email=f"step3a_bob_{suffix}@customcorp.org",
            hashed_password=get_password_hash("BobPass#2026"),
            full_name="Bob Neural",
            is_admin=False,
            is_active=True,
        )
        db.add_all([admin_u, cand_u1, cand_u2])
        db.commit()
        for u in (admin_u, cand_u1, cand_u2):
            db.refresh(u)

        prof1 = models.UserProfile(
            user_id=cand_u1.id,
            name="Alice Quantum",
            target_role="Backend Developer",
            experience_type="Mid Level",
            skills="Python, Django, MySQL",
            resume_filename="alice_cv.pdf",
            parsed_resume={"skills": ["Python", "Django", "MySQL"], "detected_role": "Backend Developer"},
        )
        db.add(prof1)

        # Controlled isolated date window 2030-06-10 .. 2030-06-11
        day1 = datetime(2030, 6, 10, 10, 0, 0)
        day2 = datetime(2030, 6, 11, 14, 0, 0)

        inv1 = models.Interview(
            user_id=cand_u1.id,
            target_role="Backend Developer",
            experience_level="Mid",
            interview_type="Technical",
            difficulty="Medium",
            created_at=day1,
            completed_at=day1 + timedelta(minutes=15),
            duration_seconds=900.0,
            overall_score=80.0,
            technical_score=80.0,
            questions_answered=3,
            questions_skipped=0,
        )
        inv2 = models.Interview(
            user_id=cand_u1.id,
            target_role="Backend Developer",
            experience_level="Mid",
            interview_type="Mixed",
            difficulty="Hard",
            created_at=day2,
            completed_at=day2 + timedelta(minutes=20),
            duration_seconds=1200.0,
            overall_score=60.0,
            technical_score=60.0,
            questions_answered=5,
            questions_skipped=0,
        )
        inv3 = models.Interview(
            user_id=cand_u2.id,
            target_role="Frontend Developer",
            experience_level="Entry",
            interview_type="Behavioral",
            difficulty="Beginner",
            created_at=day2,
            completed_at=None,
            duration_seconds=120.0,
            overall_score=None,
            questions_answered=0,
            questions_skipped=2,
        )
        db.add_all([inv1, inv2, inv3])

        # Pick 2 active DB questions with distinct skills for weakest_skills SQL check
        q_rows = (
            db.query(models.Question)
            .filter(models.Question.is_active == 1, models.Question.skill.isnot(None))
            .limit(25)
            .all()
        )
        q_skill_a = q_rows[0]
        q_skill_b = next((q for q in q_rows if q.skill != q_skill_a.skill), q_rows[1])

        hist1 = models.UserQuestionHistory(
            user_id=cand_u1.id,
            question_id=q_skill_a.id,
            session_id=f"s3a-1-{suffix}",
            asked_at=day1,
            score=40.0,
        )
        hist2 = models.UserQuestionHistory(
            user_id=cand_u2.id,
            question_id=q_skill_b.id,
            session_id=f"s3a-2-{suffix}",
            asked_at=day2,
            score=90.0,
        )
        db.add_all([hist1, hist2])
        db.commit()

        data = {
            "admin_id": admin_u.id,
            "admin_email": admin_u.email,
            "admin_token": create_access_token({"sub": str(admin_u.id)}),
            "cand1_id": cand_u1.id,
            "cand1_email": cand_u1.email,
            "cand1_token": create_access_token({"sub": str(cand_u1.id)}),
            "cand2_id": cand_u2.id,
            "cand2_email": cand_u2.email,
            "cand2_token": create_access_token({"sub": str(cand_u2.id)}),
            "skill_a": q_skill_a.skill,
            "skill_b": q_skill_b.skill,
            "suffix": suffix,
        }

    try:
        yield data
    finally:
        invalidate_admin_dashboard_cache()
        with SessionLocal() as cleanup:
            uids = [data["admin_id"], data["cand1_id"], data["cand2_id"]]
            cleanup.query(models.AuditLog).filter(models.AuditLog.admin_user_id.in_(uids)).delete(synchronize_session=False)
            cleanup.query(models.AuditLog).filter(models.AuditLog.target_id.in_([str(x) for x in uids])).delete(synchronize_session=False)
            cleanup.query(models.UserQuestionHistory).filter(models.UserQuestionHistory.user_id.in_(uids)).delete(synchronize_session=False)
            inv_ids = [r[0] for r in cleanup.query(models.Interview.id).filter(models.Interview.user_id.in_(uids)).all()]
            if inv_ids:
                cleanup.query(models.QuestionResult).filter(models.QuestionResult.interview_id.in_(inv_ids)).delete(synchronize_session=False)
            cleanup.query(models.Interview).filter(models.Interview.user_id.in_(uids)).delete(synchronize_session=False)
            cleanup.query(models.UserProfile).filter(models.UserProfile.user_id.in_(uids)).delete(synchronize_session=False)
            cleanup.query(models.User).filter(models.User.id.in_(uids)).delete(synchronize_session=False)
            cleanup.commit()


def test_all_admin_endpoints_reject_non_admin_403_and_unauth_401(admin_dataset_fixture):
    cand_headers = {"Authorization": f"Bearer {admin_dataset_fixture['cand1_token']}"}
    cid = admin_dataset_fixture["cand2_id"]

    endpoints = [
        ("GET", "/api/admin/dashboard"),
        ("GET", "/api/admin/stats"),
        ("GET", "/api/admin/users"),
        ("GET", f"/api/admin/users/{cid}"),
        ("PUT", f"/api/admin/users/{cid}/status", {"is_active": False}),
        ("PUT", f"/api/admin/users/{cid}/role", {"is_admin": True}),
        ("DELETE", f"/api/admin/users/{cid}"),
        ("GET", "/api/admin/interviews"),
        ("GET", "/api/admin/questions"),
        ("GET", "/api/admin/ml-models"),
        ("GET", "/api/admin/audit-logs"),
    ]
    for item in endpoints:
        method, path = item[0], item[1]
        body = item[2] if len(item) > 2 else None
        r_unauth = client.request(method, path, json=body)
        assert r_unauth.status_code == 401, f"{method} {path} returned {r_unauth.status_code} unauth"

        r_cand = client.request(method, path, headers=cand_headers, json=body)
        assert r_cand.status_code == 403, f"{method} {path} returned {r_cand.status_code} for non-admin"


def test_dashboard_matches_exact_sql_counts_and_60s_cache(admin_dataset_fixture):
    admin_headers = {"Authorization": f"Bearer {admin_dataset_fixture['admin_token']}"}

    # Verify exact SQL global counts first
    with SessionLocal() as db:
        sql_total_users = db.execute(text("SELECT COUNT(*) FROM users WHERE deleted_at IS NULL")).scalar()
        sql_active_qs = db.execute(text("SELECT COUNT(*) FROM questions WHERE is_active = 1")).scalar()

    res1 = client.get("/api/admin/dashboard?start_date=2030-06-10&end_date=2030-06-11", headers=admin_headers)
    assert res1.status_code == 200, res1.text
    d1 = res1.json()
    assert d1["cache"]["hit"] is False
    assert d1["cache"]["ttl_seconds"] == 60

    k = d1["kpis"]
    assert k["total_users"] == sql_total_users
    assert k["total_questions"] == sql_active_qs
    assert k["total_sessions"] == 3
    assert k["completed_sessions"] == 2
    assert k["scored_sessions"] == 2
    assert k["average_score"] == 70.0  # (80.0 + 60.0) / 2
    assert k["active_users_30d"] >= 0

    ch = d1["charts"]
    assert ch["sessions_per_day"] == [
        {"date": "2030-06-10", "count": 1},
        {"date": "2030-06-11", "count": 2},
    ]
    assert ch["avg_score_trend"] == [
        {"date": "2030-06-10", "avg_score": 80.0, "scored_count": 1},
        {"date": "2030-06-11", "avg_score": 60.0, "scored_count": 1},
    ]
    by_type = {r["label"]: r["count"] for r in ch["sessions_by_type"]}
    assert by_type == {"Technical": 1, "Mixed": 1, "Behavioral": 1}

    by_diff = {r["label"]: r["count"] for r in ch["sessions_by_difficulty"]}
    assert by_diff == {"Medium": 1, "Hard": 1, "Beginner": 1}

    top_roles = {r["label"]: r["count"] for r in ch["top_roles"]}
    assert top_roles == {"Backend Developer": 2, "Frontend Developer": 1}

    weak = ch["weakest_skills"]
    assert len(weak) == 2
    assert weak[0]["skill"] == admin_dataset_fixture["skill_a"] and weak[0]["avg_score"] == 40.0
    assert weak[1]["skill"] == admin_dataset_fixture["skill_b"] and weak[1]["avg_score"] == 90.0

    # Second call within 60s uses cache
    res2 = client.get("/api/admin/dashboard?start_date=2030-06-10&end_date=2030-06-11", headers=admin_headers)
    assert res2.status_code == 200
    assert res2.json()["cache"]["hit"] is True

    # refresh=true bypasses cache
    res3 = client.get("/api/admin/dashboard?start_date=2030-06-10&end_date=2030-06-11&refresh=true", headers=admin_headers)
    assert res3.status_code == 200
    assert res3.json()["cache"]["hit"] is False

    # Empty date window returns zero counts and empty chart arrays (zero dummy data)
    res_empty = client.get("/api/admin/dashboard?start_date=2032-01-01&end_date=2032-01-05", headers=admin_headers)
    assert res_empty.status_code == 200
    de = res_empty.json()
    assert de["kpis"]["total_sessions"] == 0
    assert de["kpis"]["completed_sessions"] == 0
    assert de["kpis"]["average_score"] is None
    assert de["charts"]["sessions_per_day"] == []
    assert de["charts"]["top_roles"] == []


def test_users_crud_detail_status_soft_delete_and_audit_log(admin_dataset_fixture):
    admin_headers = {"Authorization": f"Bearer {admin_dataset_fixture['admin_token']}"}
    cid1 = admin_dataset_fixture["cand1_id"]
    cid2 = admin_dataset_fixture["cand2_id"]
    c2_email = admin_dataset_fixture["cand2_email"]
    c2_token = admin_dataset_fixture["cand2_token"]

    # 1. Server-side search + role_filter + hide_test
    res_search = client.get(
        f"/api/admin/users?page=1&page_size=5&search=Alice&role_filter=candidate&status_filter=active&hide_test=true",
        headers=admin_headers,
    )
    assert res_search.status_code == 200
    u_list = res_search.json()["users"]
    assert any(u["id"] == cid1 and u["interview_count"] == 2 and u["avg_score"] == 70.0 for u in u_list)

    # 2. User detail endpoint (profile, resume skills, session history, avg score)
    res_det = client.get(f"/api/admin/users/{cid1}", headers=admin_headers)
    assert res_det.status_code == 200
    det = res_det.json()
    assert det["user"]["email"] == admin_dataset_fixture["cand1_email"]
    assert det["profile"]["resume_skills"] == ["Python", "Django", "MySQL"]
    assert det["stats"]["total_sessions"] == 2
    assert det["stats"]["completed_sessions"] == 2
    assert det["stats"]["avg_score"] == 70.0
    assert len(det["interviews"]) == 2

    # 3. Deactivate user2 -> login & JWT fail with 403
    res_deact = client.put(f"/api/admin/users/{cid2}/status", headers=admin_headers, json={"is_active": False})
    assert res_deact.status_code == 200
    assert res_deact.json()["is_active"] is False

    r_me_blocked = client.get("/api/auth/me", headers={"Authorization": f"Bearer {c2_token}"})
    assert r_me_blocked.status_code == 403
    r_login_blocked = client.post("/api/auth/login", json={"email": c2_email, "password": "BobPass#2026"})
    assert r_login_blocked.status_code == 403

    # Reactivate user2 -> login works again
    res_act = client.put(f"/api/admin/users/{cid2}/status", headers=admin_headers, json={"is_active": True})
    assert res_act.status_code == 200
    r_login_ok = client.post("/api/auth/login", json={"email": c2_email, "password": "BobPass#2026"})
    assert r_login_ok.status_code == 200

    # 4. Soft-delete user2 -> hidden from active list, visible in deleted filter, login rejected
    res_del = client.delete(f"/api/admin/users/{cid2}", headers=admin_headers)
    assert res_del.status_code == 200

    res_active_check = client.get(f"/api/admin/users?search={c2_email}&status_filter=all", headers=admin_headers)
    assert all(u["id"] != cid2 for u in res_active_check.json()["users"])

    res_deleted_check = client.get(f"/api/admin/users?search={c2_email}&status_filter=deleted", headers=admin_headers)
    assert any(u["id"] == cid2 and u["deleted_at"] is not None for u in res_deleted_check.json()["users"])

    r_login_deleted = client.post("/api/auth/login", json={"email": c2_email, "password": "BobPass#2026"})
    assert r_login_deleted.status_code == 401

    # 5. Audit log contains all recorded actions
    with SessionLocal() as db:
        actions = {
            r[0]
            for r in db.query(models.AuditLog.action)
            .filter(models.AuditLog.admin_user_id == admin_dataset_fixture["admin_id"])
            .all()
        }
        assert "ADMIN_USERS_LIST" in actions
        assert "ADMIN_USER_DETAIL_VIEW" in actions
        assert "USER_DEACTIVATE" in actions
        assert "USER_ACTIVATE" in actions
        assert "USER_SOFT_DELETE" in actions
