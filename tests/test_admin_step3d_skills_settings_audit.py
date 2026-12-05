"""
================================================================================
ADMIN STEP 3D: SKILLS & ROLES CRUD, SETTINGS (MIX & WEIGHTS), AUDIT LOG TESTS
================================================================================

Tests:
1. Non-admins receive 403 (unauth 401) across all Step 3d endpoints.
2. Skills, Synonyms, and Role Mapping CRUD updates MySQL and takes immediate effect
   in BOTH the Resume Parser (normalize + role auto-detect) and Question Selector.
3. Settings validation rejects invalid difficulty-mix rows (sum != 100) and invalid
   scoring weights (sum != 1.0); valid settings change the next generated interview
   session's difficulty distribution and heuristic scorer output.
4. Read-only Audit Log records every admin create/update/delete and filters cleanly
   by admin, action, entity, and date range.
"""

import copy
import os
import sys
import uuid
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.main import app
from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.auth import create_access_token, get_password_hash
from backend.app.services.resume_parser import parse_resume
from backend.app.evaluator import AnswerEvaluator
from ml.ml_pipeline.text_utils import invalidate_runtime_config_cache

client = TestClient(app)


@pytest.fixture
def step3d_auth_fixture():
    suffix = uuid.uuid4().hex[:8]
    with SessionLocal() as db:
        admin_u = models.User(
            email=f"step3d_admin_{suffix}@example.com",
            hashed_password=get_password_hash("AdminPass#2026"),
            full_name="Step3d Admin",
            is_admin=True,
            is_active=True,
        )
        cand_u = models.User(
            email=f"step3d_cand_{suffix}@customcorp.org",
            hashed_password=get_password_hash("CandPass#2026"),
            full_name="Step3d Candidate",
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
            "suffix": suffix,
            "admin_headers": {"Authorization": f"Bearer {create_access_token({'sub': admin_u.email})}"},
            "cand_headers": {"Authorization": f"Bearer {create_access_token({'sub': cand_u.email})}"},
        }

    yield ids

    invalidate_runtime_config_cache()
    with SessionLocal() as db:
        db.query(models.Interview).filter(models.Interview.user_id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.query(models.AuditLog).filter(models.AuditLog.admin_user_id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.query(models.User).filter(models.User.id.in_([ids["admin_id"], ids["cand_id"]])).delete(synchronize_session=False)
        db.commit()


def test_step3d_endpoints_require_server_admin_and_audit_is_readonly(step3d_auth_fixture):
    cand_h = step3d_auth_fixture["cand_headers"]
    admin_h = step3d_auth_fixture["admin_headers"]

    protected = [
        ("GET", "/api/admin/skills-roles"),
        ("POST", "/api/admin/skills"),
        ("POST", "/api/admin/roles"),
        ("GET", "/api/admin/settings"),
        ("PUT", "/api/admin/settings"),
        ("GET", "/api/admin/audit-logs"),
        ("GET", "/api/admin/skills-roles/export-yaml"),
        ("GET", "/api/admin/settings/export-yaml"),
    ]
    for method, path in protected:
        assert client.request(method, path).status_code == 401
        assert client.request(method, path, headers=cand_h).status_code == 403

    # Audit log is strictly read-only
    assert client.post("/api/admin/audit-logs", json={}, headers=admin_h).status_code == 405


def test_skills_synonyms_roles_crud_affects_resume_parser_selector_and_audit(step3d_auth_fixture):
    ah = step3d_auth_fixture["admin_headers"]
    ch = step3d_auth_fixture["cand_headers"]
    suffix = step3d_auth_fixture["suffix"]

    canon_skill = f"ZigLang_{suffix}"
    alias_v1 = f"ziggy_{suffix}"
    alias_v2 = f"ziglang_v2_{suffix}"
    role_name = f"Zig Systems Architect {suffix}"
    role_chip = f"ZigArch_{suffix}"

    created_skill_id = None
    created_role_id = None

    try:
        # 1. Create canonical skill + initial synonym
        r_sk = client.post(
            "/api/admin/skills",
            json={
                "canonical_name": canon_skill,
                "category": "Programming Languages",
                "min_target_questions": 15,
                "is_active": True,
                "aliases": [alias_v1],
            },
            headers=ah,
        )
        assert r_sk.status_code == 201, r_sk.text
        created_skill_id = r_sk.json()["skill"]["id"]

        # 2. Update skill metadata
        r_sk_upd = client.put(
            f"/api/admin/skills/{created_skill_id}",
            json={"min_target_questions": 25},
            headers=ah,
        )
        assert r_sk_upd.status_code == 200
        assert r_sk_upd.json()["skill"]["min_target_questions"] == 25

        # 3. Add a second synonym & edit it via CRUD
        r_syn = client.post(
            f"/api/admin/skills/{created_skill_id}/synonyms",
            json={"alias": alias_v2},
            headers=ah,
        )
        assert r_syn.status_code == 201, r_syn.text
        syn_id = r_syn.json()["synonym"]["id"]

        r_syn_upd = client.put(
            f"/api/admin/synonyms/{syn_id}",
            json={"alias": f"{alias_v2}_edited"},
            headers=ah,
        )
        assert r_syn_upd.status_code == 200

        # 4. Create role mapping pointing unique skill -> DevOps Engineer dataset pool
        r_role = client.post(
            "/api/admin/roles",
            json={
                "canonical_role": role_name,
                "ui_chip_label": role_chip,
                "dataset_roles": ["DevOps Engineer"],
                "fallback_roles": ["Software Engineer"],
                "keywords": [canon_skill],
                "is_active": True,
            },
            headers=ah,
        )
        assert r_role.status_code == 201, r_role.text
        created_role_id = r_role.json()["role"]["id"]

        # Update role keywords cleanly
        r_role_upd = client.put(
            f"/api/admin/roles/{created_role_id}",
            json={"keywords": [canon_skill, f"SecondKw_{suffix}"]},
            headers=ah,
        )
        assert r_role_upd.status_code == 200

        # 5. Resume Parser must immediately normalize DB alias -> canonical skill and auto-detect DB role!
        resume_txt = f"""
        Morgan Engineer
        Email: morgan_{suffix}@example.com
        Experience: 4 years designing distributed infrastructure.
        Skills: {alias_v1}, {alias_v2}_edited
        """.encode("utf-8")
        parsed = parse_resume(resume_txt, "cv.txt")
        assert canon_skill in parsed["skills"], f"Expected {canon_skill} from DB alias, got {parsed['skills']}"
        assert parsed["detected_role"] == role_name, f"Expected auto-detected DB role {role_name}, got {parsed['detected_role']}"

        # 6. Question Selector (via API /api/interview/generate) resolves newly added DB role!
        gen_res = client.post(
            "/api/interview/generate",
            json={
                "target_role": role_name,
                "experience_level": "Mid",
                "difficulty": "Medium",
                "interview_type": "Technical",
                "num_questions": 5,
                "skills": [canon_skill],
            },
            headers=ch,
        )
        assert gen_res.status_code == 200, gen_res.text
        gen_data = gen_res.json()
        assert len(gen_data["questions"]) == 5
        assert all(q.get("role") in ("DevOps Engineer", "Software Engineer") for q in gen_data["questions"])

        # 7. Delete synonym, role & skill cleanly
        assert client.delete(f"/api/admin/synonyms/{syn_id}", headers=ah).status_code == 200
        assert client.delete(f"/api/admin/roles/{created_role_id}", headers=ah).status_code == 200
        created_role_id = None
        assert client.delete(f"/api/admin/skills/{created_skill_id}", headers=ah).status_code == 200
        created_skill_id = None

        # 8. Verify Audit Log captured every CRUD operation & supports entity/action/admin/date filters
        today = datetime.utcnow().strftime("%Y-%m-%d")
        aud = client.get(
            "/api/admin/audit-logs",
            params={
                "admin": step3d_auth_fixture["admin_email"],
                "start_date": today,
                "end_date": today,
                "page_size": 50,
            },
            headers=ah,
        )
        assert aud.status_code == 200
        actions = {it["action"] for it in aud.json()["items"]}
        expected_actions = {
            "SKILL_CREATE",
            "SKILL_UPDATE",
            "SKILL_SYNONYM_CREATE",
            "SKILL_SYNONYM_UPDATE",
            "SKILL_SYNONYM_DELETE",
            "SKILL_DELETE",
            "ROLE_CREATE",
            "ROLE_UPDATE",
            "ROLE_DELETE",
        }
        assert expected_actions.issubset(actions), f"Missing audit actions: {expected_actions - actions}"

        # Verify entity filter narrows properly
        aud_role = client.get(
            "/api/admin/audit-logs",
            params={"admin": step3d_auth_fixture["admin_email"], "entity": "role"},
            headers=ah,
        )
        assert aud_role.status_code == 200
        assert len(aud_role.json()["items"]) == 3
        assert all(it["entity"] == "role" for it in aud_role.json()["items"])

    finally:
        if created_role_id is not None:
            client.delete(f"/api/admin/roles/{created_role_id}", headers=ah)
        if created_skill_id is not None:
            client.delete(f"/api/admin/skills/{created_skill_id}", headers=ah)
        invalidate_runtime_config_cache()


def test_settings_validation_and_live_selector_scorer_effects(step3d_auth_fixture):
    ah = step3d_auth_fixture["admin_headers"]
    ch = step3d_auth_fixture["cand_headers"]

    # Snapshot original DB settings before editing
    orig_resp = client.get("/api/admin/settings", headers=ah)
    assert orig_resp.status_code == 200, orig_resp.text
    orig_data = orig_resp.json()
    orig_mix = copy.deepcopy(orig_data["difficulty_mix"])
    orig_tech_w = copy.deepcopy(orig_data["technical_weights"])
    orig_beh_w = copy.deepcopy(orig_data["behavioral_weights"])

    try:
        # 1. Reject invalid difficulty mix (row sums to 105 != 100)
        bad_mix = copy.deepcopy(orig_mix)
        bad_mix["mid"]["medium"] = {"easy": 30, "medium": 50, "hard": 25}  # sum = 105
        res_bad_mix = client.put("/api/admin/settings", json={"difficulty_mix": bad_mix}, headers=ah)
        assert res_bad_mix.status_code == 422
        assert "sum to 100" in res_bad_mix.json()["detail"].lower()

        # 2. Reject invalid scoring weights (sum != 1.0)
        res_bad_tw = client.put(
            "/api/admin/settings",
            json={"technical_weights": {"tfidf_similarity": 0.5, "keyword_coverage": 0.5, "length_completeness": 0.2}},
            headers=ah,
        )
        assert res_bad_tw.status_code == 422
        assert "sum to 1.0" in res_bad_tw.json()["detail"].lower()

        res_bad_bw = client.put(
            "/api/admin/settings",
            json={"behavioral_weights": {"tfidf_similarity": 0.1, "keyword_coverage": 0.1, "length_completeness": 0.1, "star_structure": 0.1}},
            headers=ah,
        )
        assert res_bad_bw.status_code == 422

        # Confirm DB values did not change after rejected requests
        check_unchanged = client.get("/api/admin/settings", headers=ah).json()
        assert check_unchanged["difficulty_mix"]["mid"]["medium"] == orig_mix["mid"]["medium"]

        # 3. Save valid changed difficulty mix (Mid + Medium -> 100% Easy) & verify next session obeys DB!
        new_mix = copy.deepcopy(orig_mix)
        new_mix["mid"]["medium"] = {"easy": 100, "medium": 0, "hard": 0}
        res_ok_mix = client.put("/api/admin/settings", json={"difficulty_mix": new_mix}, headers=ah)
        assert res_ok_mix.status_code == 200, res_ok_mix.text

        gen_easy = client.post(
            "/api/interview/generate",
            json={
                "target_role": "Software Engineer",
                "experience_level": "Mid",
                "difficulty": "Medium",
                "interview_type": "Technical",
                "num_questions": 5,
            },
            headers=ch,
        )
        assert gen_easy.status_code == 200, gen_easy.text
        easy_body = gen_easy.json()
        assert easy_body["selection_meta"]["difficulty_mix_target"] == {"easy": 5, "medium": 0, "hard": 0}
        assert easy_body["counts"]["easy"] == 5

        # Now flip Mid + Medium -> 100% Hard & verify the very next session flips cleanly!
        new_mix["mid"]["medium"] = {"easy": 0, "medium": 0, "hard": 100}
        assert client.put("/api/admin/settings", json={"difficulty_mix": new_mix}, headers=ah).status_code == 200

        gen_hard = client.post(
            "/api/interview/generate",
            json={
                "target_role": "Software Engineer",
                "experience_level": "Mid",
                "difficulty": "Medium",
                "interview_type": "Technical",
                "num_questions": 5,
            },
            headers=ch,
        )
        assert gen_hard.status_code == 200, gen_hard.text
        hard_body = gen_hard.json()
        assert hard_body["selection_meta"]["difficulty_mix_target"] == {"easy": 0, "medium": 0, "hard": 5}
        assert hard_body["counts"]["hard"] == 5

        # 4. Change scoring weights in DB & confirm AnswerEvaluator reflects changed DB weights
        ev = AnswerEvaluator()
        q = "Explain Python GIL and multiprocessing."
        ref = "The Global Interpreter Lock allows one thread to execute Python bytecode at a time; multiprocessing uses separate processes for CPU-bound parallelism."
        ans = "Multiprocessing spawns separate processes to run CPU-bound workloads in parallel beyond the Global Interpreter Lock."

        import backend.app.evaluator as eval_mod
        orig_get_st = eval_mod._get_sentence_transformer
        eval_mod._get_sentence_transformer = lambda *a, **k: None
        try:
            assert client.put(
                "/api/admin/settings",
                json={"technical_weights": {"tfidf_similarity": 1.0, "keyword_coverage": 0.0, "length_completeness": 0.0}},
                headers=ah,
            ).status_code == 200
            score_tfidf_only = ev.evaluate(q, ans, ref, question_category="Technical")

            assert client.put(
                "/api/admin/settings",
                json={"technical_weights": {"tfidf_similarity": 0.0, "keyword_coverage": 1.0, "length_completeness": 0.0}},
                headers=ah,
            ).status_code == 200
            score_kw_only = ev.evaluate(q, ans, ref, question_category="Technical")
        finally:
            eval_mod._get_sentence_transformer = orig_get_st

        assert score_tfidf_only["final_score"] == pytest.approx(score_tfidf_only["sub_scores"]["tfidf_similarity"], abs=0.2)
        assert score_kw_only["final_score"] == pytest.approx(score_kw_only["sub_scores"]["keyword_coverage"], abs=0.2)

        # 5. Audit log recorded SETTINGS_UPDATE
        aud = client.get(
            "/api/admin/audit-logs",
            params={"admin": step3d_auth_fixture["admin_email"], "action": "SETTINGS_UPDATE"},
            headers=ah,
        )
        assert aud.status_code == 200
        assert aud.json()["total_count"] >= 4

    finally:
        client.put(
            "/api/admin/settings",
            json={
                "difficulty_mix": orig_mix,
                "technical_weights": orig_tech_w,
                "behavioral_weights": orig_beh_w,
            },
            headers=ah,
        )
        invalidate_runtime_config_cache()
