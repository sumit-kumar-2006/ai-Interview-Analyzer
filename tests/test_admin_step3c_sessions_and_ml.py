"""
================================================================================
ADMIN STEP 3C: INTERVIEW SESSIONS & ML MODELS TEST SUITE
================================================================================

Tests:
1. All Step 3c admin endpoints reject unauthenticated (401) and non-admin (403) callers.
2. Interview Sessions list filtering (user_id, search, role, interview_type, difficulty,
   status_filter, start_date, end_date) & detail view (question, candidate answer,
   heuristic score, sub_scores, matched/missing keywords, ideal answer) + audit_log.
3. GET /api/admin/ml-models reads real MySQL ml_models & ml_training_runs with
   weak-label and heuristic answer scoring disclosures.
4. Failed retrain (exception raised or below metric threshold) logs failure to
   ml_training_runs & audit_log and NEVER replaces the active model in ml_models or disk.
5. Passing retrain job updates ml_models (v1 -> v2), archives previous .joblib,
   inserts ml_training_runs + audit_log, and rollback restores v1 cleanly.
"""

import json
import os
import shutil
import sys
import uuid
from datetime import datetime, timedelta
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.main import app
from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.auth import create_access_token, get_password_hash
from backend.app.api.admin import execute_ml_retrain_job

client = TestClient(app)


@pytest.fixture
def step3c_sessions_fixture():
    suffix = uuid.uuid4().hex[:8]
    with SessionLocal() as db:
        admin_u = models.User(
            email=f"step3c_admin_{suffix}@example.com",
            hashed_password=get_password_hash("AdminPass#2026"),
            full_name="Step3c Admin",
            is_admin=True,
            is_active=True,
        )
        cand_u = models.User(
            email=f"step3c_cand_{suffix}@customcorp.org",
            hashed_password=get_password_hash("CandPass#2026"),
            full_name=f"Zara Candidate {suffix}",
            is_admin=False,
            is_active=True,
        )
        db.add_all([admin_u, cand_u])
        db.commit()
        db.refresh(admin_u)
        db.refresh(cand_u)

        d1 = datetime(2031, 4, 10, 9, 30, 0)
        d2 = datetime(2031, 4, 14, 15, 0, 0)

        inv_done = models.Interview(
            user_id=cand_u.id,
            target_role="Backend Developer",
            experience_level="Mid",
            interview_type="Mixed",
            difficulty="Easy",
            created_at=d1,
            completed_at=d1 + timedelta(minutes=12),
            duration_seconds=720.0,
            overall_score=78.5,
            technical_score=76.0,
            communication_score=81.0,
            questions_answered=1,
            questions_skipped=0,
        )
        inv_pending = models.Interview(
            user_id=cand_u.id,
            target_role="DevOps Engineer",
            experience_level="Senior",
            interview_type="Technical",
            difficulty="Hard",
            created_at=d2,
            completed_at=None,
            duration_seconds=0.0,
            overall_score=0.0,
            questions_answered=0,
            questions_skipped=0,
        )
        db.add_all([inv_done, inv_pending])
        db.commit()
        db.refresh(inv_done)
        db.refresh(inv_pending)

        qr1 = models.QuestionResult(
            interview_id=inv_done.id,
            question_number=1,
            question="Explain database indexing and B-Tree lookup complexity.",
            reference_answer="Indexes speed up SELECT lookups using balanced B-Tree structures in O(log n) time.",
            transcript="B-Tree indexes speed up SELECT queries with logarithmic O(log n) lookups, though writes update the index.",
            final_score=78.5,
            semantic_similarity=61.0,
            relevance_score=82.0,
            concept_coverage=72.0,
            completeness=88.0,
            communication_score=74.0,
            correct_concepts=["b-tree", "select", "index"],
            missing_concepts=["logarithmic", "write overhead"],
            rubric_scores={
                "tfidf_similarity": 0.61,
                "keyword_coverage": 0.72,
                "length_completeness": 0.88,
                "score_type": "heuristic score",
            },
        )
        db.add(qr1)
        db.commit()
        db.refresh(qr1)

        admin_token = create_access_token({"sub": admin_u.email})
        cand_token = create_access_token({"sub": cand_u.email})

        ids = {
            "admin_id": admin_u.id,
            "admin_email": admin_u.email,
            "cand_id": cand_u.id,
            "cand_email": cand_u.email,
            "cand_name": cand_u.full_name,
            "inv_done_id": inv_done.id,
            "inv_pending_id": inv_pending.id,
            "suffix": suffix,
        }

    yield {
        "admin_headers": {"Authorization": f"Bearer {admin_token}"},
        "cand_headers": {"Authorization": f"Bearer {cand_token}"},
        **ids,
    }

    with SessionLocal() as db:
        db.query(models.AuditLog).filter(
            models.AuditLog.admin_user_id.in_([ids["admin_id"], ids["cand_id"]])
        ).delete(synchronize_session=False)
        db.query(models.QuestionResult).filter(
            models.QuestionResult.interview_id.in_([ids["inv_done_id"], ids["inv_pending_id"]])
        ).delete(synchronize_session=False)
        db.query(models.Interview).filter(
            models.Interview.id.in_([ids["inv_done_id"], ids["inv_pending_id"]])
        ).delete(synchronize_session=False)
        db.query(models.User).filter(
            models.User.id.in_([ids["admin_id"], ids["cand_id"]])
        ).delete(synchronize_session=False)
        db.commit()


def test_step3c_endpoints_require_server_admin_role(step3c_sessions_fixture):
    cand_h = step3c_sessions_fixture["cand_headers"]
    inv_id = step3c_sessions_fixture["inv_done_id"]

    endpoints = [
        ("GET", "/api/admin/interviews"),
        ("GET", f"/api/admin/interviews/{inv_id}/details"),
        ("GET", "/api/admin/ml-models"),
        ("POST", "/api/admin/ml-models/retrain"),
        ("GET", "/api/admin/ml-models/jobs/nonexistent_job"),
        ("POST", "/api/admin/ml-models/difficulty_classifier/rollback"),
    ]
    for method, path in endpoints:
        r_unauth = client.request(method, path)
        assert r_unauth.status_code == 401, f"{method} {path} must reject unauth with 401, got {r_unauth.status_code}"

        r_cand = client.request(method, path, headers=cand_h)
        assert r_cand.status_code == 403, f"{method} {path} must reject non-admin with 403, got {r_cand.status_code}"


def test_admin_sessions_filters_detail_and_audit(step3c_sessions_fixture):
    ah = step3c_sessions_fixture["admin_headers"]
    cand_id = step3c_sessions_fixture["cand_id"]
    inv_done_id = step3c_sessions_fixture["inv_done_id"]

    # 1. Filter by user_id + interview_type + difficulty + status + date window
    res = client.get(
        "/api/admin/interviews",
        params={
            "user_id": cand_id,
            "interview_type": "Mixed",
            "difficulty": "Easy",
            "status_filter": "completed",
            "start_date": "2031-04-09",
            "end_date": "2031-04-11",
        },
        headers=ah,
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["total_count"] == 1
    assert len(body["interviews"]) == 1
    row = body["interviews"][0]
    assert row["id"] == inv_done_id
    assert row["interview_type"] == "Mixed"
    assert row["difficulty"] == "Easy"
    assert row["status"] == "completed"
    assert row["overall_score"] == 78.5

    # 2. Filter for incomplete session by role & search (also verify in_progress alias)
    res_pend = client.get(
        "/api/admin/interviews",
        params={
            "search": step3c_sessions_fixture["suffix"],
            "role": "DevOps Engineer",
            "status_filter": "incomplete",
        },
        headers=ah,
    )
    assert res_pend.status_code == 200
    assert res_pend.json()["total_count"] == 1
    assert res_pend.json()["interviews"][0]["id"] == step3c_sessions_fixture["inv_pending_id"]
    assert res_pend.json()["interviews"][0]["status"] == "incomplete"

    # 3. Detail view checks heuristic score, sub_scores, matched/missing keywords, ideal answer
    det = client.get(f"/api/admin/interviews/{inv_done_id}/details", headers=ah)
    assert det.status_code == 200, det.text
    d = det.json()
    assert d["score_type"] == "sentence_transformer"
    inv = d["interview"]
    assert inv["id"] == inv_done_id
    assert inv["score_type"] == "sentence_transformer"
    assert len(inv["question_results"]) == 1
    q = inv["question_results"][0]
    assert q["score_type"] == "sentence_transformer"
    assert "B-Tree" in q["question"]
    assert "logarithmic" in q["transcript"]
    assert q["final_score"] == 78.5
    assert q["sub_scores"]["tfidf_similarity"] == 0.61
    assert q["sub_scores"]["keyword_coverage"] == 0.72
    assert q["sub_scores"]["length_completeness"] == 0.88
    assert q["matched_keywords"] == ["b-tree", "select", "index"]
    assert q["missing_keywords"] == ["logarithmic", "write overhead"]
    assert "O(log n)" in q["ideal_answer"]

    # 4. Audit log recorded both list & detail view
    with SessionLocal() as db:
        actions = [
            a.action
            for a in db.query(models.AuditLog)
            .filter(models.AuditLog.admin_user_id == step3c_sessions_fixture["admin_id"])
            .all()
        ]
    assert "ADMIN_INTERVIEWS_LIST" in actions
    assert "ADMIN_INTERVIEW_DETAIL_VIEW" in actions


def test_admin_ml_models_endpoint_returns_mysql_artifacts_and_disclosures(step3c_sessions_fixture):
    ah = step3c_sessions_fixture["admin_headers"]
    res = client.get("/api/admin/ml-models", headers=ah)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["status"] == "success"
    assert len(data["models"]) == 1
    keys = {m["model_key"] for m in data["models"]}
    assert keys == {"difficulty_classifier"}
    for m in data["models"]:
        assert m["version"]
        assert m["n_train"] > 0
        assert m["test_accuracy"] is not None
        assert m["confusion_matrix"]
    assert len(data["training_runs"]) >= 2
    disc_joined = " ".join(data["disclosures"]).lower()
    assert "weak" in disc_joined
    assert "heuristic" in disc_joined


def test_ml_retrain_failure_and_threshold_rejection_preserve_active_model(step3c_sessions_fixture):
    admin_id = step3c_sessions_fixture["admin_id"]
    admin_email = step3c_sessions_fixture["admin_email"]
    ah = step3c_sessions_fixture["admin_headers"]

    tracked = [
        os.path.join("models", "difficulty_classifier.joblib"),
        os.path.join("ml", "evaluation", "stage4_model_comparison.json"),
    ]
    pre_bytes = {p: open(p, "rb").read() for p in tracked if os.path.exists(p)}
    with SessionLocal() as db:
        pre_diff = db.query(models.MLModel).filter(models.MLModel.model_key == "difficulty_classifier").first()
        pre_snapshot = (pre_diff.version, pre_diff.model_name, pre_diff.test_accuracy, pre_diff.test_f1_macro)

    created_job_ids = []
    try:
        # Case A: Runner raises RuntimeError -> active model unchanged, failure persisted
        def _failing_runner():
            raise RuntimeError("Simulated training failure on fold 3")

        with patch("ml.ml_pipeline.stage4_train_classifiers.main", side_effect=_failing_runner):
            resp_q = client.post("/api/admin/ml-models/retrain", json={}, headers=ah)
        assert resp_q.status_code == 202, resp_q.text
        job_a = resp_q.json()["job_id"]
        created_job_ids.append(job_a)

        job_status = client.get(f"/api/admin/ml-models/jobs/{job_a}", headers=ah)
        assert job_status.status_code == 200
        js = job_status.json()
        assert js["status"] == "failed"
        assert js["activated"] is False
        assert "Simulated training failure" in (js.get("error") or "")

        # Case B: Runner completes but metrics fall below threshold -> rejected, active model unchanged
        job_b = f"retrain_testlow_{uuid.uuid4().hex[:8]}"
        created_job_ids.append(job_b)
        low_comp = {
            "difficulty_summary": {
                "best_model": "DummyWeak",
                "is_weak_label": True,
                "test_metrics": {"accuracy": 0.41, "f1_macro": 0.35},
            },
            "category_summary": {
                "best_model": "DummyCat",
                "is_weak_label": False,
                "test_metrics": {"accuracy": 0.99, "f1_macro": 0.96},
            },
            "comparison_table": [],
        }
        res_b = execute_ml_retrain_job(
            job_id=job_b,
            admin_id=admin_id,
            admin_email=admin_email,
            thresholds={
                "min_difficulty_accuracy": 0.70,
                "min_difficulty_f1": 0.68,
                "min_category_accuracy": 0.85,
                "min_category_f1": 0.75,
            },
            runner_fn=lambda: low_comp,
        )
        assert res_b["status"] == "failed"
        assert res_b["activated"] is False
        assert "Threshold check failed" in res_b["error"]

        with SessionLocal() as db:
            cur_diff = db.query(models.MLModel).filter(models.MLModel.model_key == "difficulty_classifier").first()
            assert (cur_diff.version, cur_diff.model_name, cur_diff.test_accuracy, cur_diff.test_f1_macro) == pre_snapshot

            failed_runs = (
                db.query(models.MLTrainingRun)
                .filter(models.MLTrainingRun.job_id.in_(created_job_ids))
                .all()
            )
            assert len(failed_runs) == 2
            assert all(r.status == "failed" and not r.is_selected for r in failed_runs)

            fail_audits = (
                db.query(models.AuditLog)
                .filter(models.AuditLog.action == "ML_RETRAIN_FAILED", models.AuditLog.target_id.in_(created_job_ids))
                .all()
            )
            assert len(fail_audits) == 2

        for p, orig_b in pre_bytes.items():
            assert open(p, "rb").read() == orig_b

    finally:
        for p, orig_b in pre_bytes.items():
            with open(p, "wb") as fh:
                fh.write(orig_b)
        with SessionLocal() as db:
            db.query(models.MLTrainingRun).filter(models.MLTrainingRun.job_id.in_(created_job_ids)).delete(synchronize_session=False)
            db.query(models.AuditLog).filter(models.AuditLog.target_id.in_(created_job_ids)).delete(synchronize_session=False)
            db.commit()


def test_ml_retrain_passing_updates_ml_models_and_supports_rollback(step3c_sessions_fixture):
    ah = step3c_sessions_fixture["admin_headers"]

    tracked = [
        os.path.join("models", "difficulty_classifier.joblib"),
        os.path.join("ml", "evaluation", "stage4_model_comparison.json"),
    ]
    pre_bytes = {p: open(p, "rb").read() for p in tracked if os.path.exists(p)}

    with SessionLocal() as db:
        pre_models = {}
        for mk in ("difficulty_classifier",):
            m = db.query(models.MLModel).filter(models.MLModel.model_key == mk).first()
            pre_models[mk] = {
                "model_name": m.model_name,
                "version": m.version,
                "previous_version": m.previous_version,
                "previous_artifact_path": m.previous_artifact_path,
                "n_train": m.n_train,
                "n_val": m.n_val,
                "n_test": m.n_test,
                "test_accuracy": m.test_accuracy,
                "test_f1_macro": m.test_f1_macro,
                "baseline_accuracy": m.baseline_accuracy,
                "baseline_f1_macro": m.baseline_f1_macro,
                "lift_accuracy": m.lift_accuracy,
                "lift_f1_macro": m.lift_f1_macro,
                "confusion_matrix_json": m.confusion_matrix_json,
                "gold_eval_json": m.gold_eval_json,
                "disclosure_text": m.disclosure_text,
            }

    comp_path = os.path.join("ml", "evaluation", "stage4_model_comparison.json")
    orig_comp = json.loads(pre_bytes[comp_path].decode("utf-8"))
    created_archives = []
    job_id = None

    try:
        def _passing_runner():
            updated = json.loads(json.dumps(orig_comp))
            updated["metadata"]["difficulty"]["best_model"] = "Step3cRetrainedSVC"
            updated["metadata"]["difficulty"]["test_metrics"] = {"accuracy": 0.9125, "f1_macro": 0.9011}
            updated["comparison_table"] = [
                {
                    "task": "difficulty",
                    "model": "Step3cRetrainedSVC",
                    "is_weak_label": True,
                    "n_train": 1000,
                    "n_val": 200,
                    "n_test": 250,
                    "cv_5fold_f1_macro": 0.895,
                    "val_accuracy": 0.905,
                    "val_f1_macro": 0.892,
                    "test_accuracy": 0.9125,
                    "test_f1_macro": 0.9011,
                    "lift_acc_vs_rule": 0.30,
                    "lift_f1_vs_rule": 0.31,
                    "fit_seconds": 0.42,
                },
            ]
            with open(comp_path, "w", encoding="utf-8") as fh:
                json.dump(updated, fh)
            # Modify active difficulty joblib slightly to verify archive + rollback restore
            with open(os.path.join("models", "difficulty_classifier.joblib"), "ab") as jb:
                jb.write(b"STEP3C_NEW_ARTIFACT")

        with patch("ml.ml_pipeline.stage4_train_classifiers.main", side_effect=_passing_runner):
            resp = client.post("/api/admin/ml-models/retrain", json={}, headers=ah)

        assert resp.status_code == 202, resp.text
        job_id = resp.json()["job_id"]

        js_resp = client.get(f"/api/admin/ml-models/jobs/{job_id}", headers=ah)
        assert js_resp.status_code == 200
        js = js_resp.json()
        assert js["status"] == "completed"
        assert js["activated"] is True

        # Check updated MLModel in MySQL
        with SessionLocal() as db:
            d_m = db.query(models.MLModel).filter(models.MLModel.model_key == "difficulty_classifier").first()
            assert d_m.version != pre_models["difficulty_classifier"]["version"]
            assert d_m.previous_version == pre_models["difficulty_classifier"]["version"]
            assert d_m.model_name == "Step3cRetrainedSVC"
            assert d_m.test_accuracy == pytest.approx(0.9125, rel=1e-4)
            assert d_m.previous_artifact_path and os.path.exists(d_m.previous_artifact_path)
            created_archives.append(d_m.previous_artifact_path)

            new_runs = db.query(models.MLTrainingRun).filter(models.MLTrainingRun.job_id == job_id).all()
            assert len(new_runs) == 1
            assert all(r.status == "completed" and r.is_selected for r in new_runs)

        # Rollback difficulty_classifier -> restores v1 + original bytes
        rb = client.post("/api/admin/ml-models/difficulty_classifier/rollback", headers=ah)
        assert rb.status_code == 200, rb.text
        assert rb.json()["restored_version"] == pre_models["difficulty_classifier"]["version"]
        assert rb.json()["previous_version"] != pre_models["difficulty_classifier"]["version"]

        with SessionLocal() as db:
            d_after = db.query(models.MLModel).filter(models.MLModel.model_key == "difficulty_classifier").first()
            if d_after.previous_artifact_path:
                created_archives.append(d_after.previous_artifact_path)
            rb_audit = (
                db.query(models.AuditLog)
                .filter(models.AuditLog.action == "ML_MODEL_ROLLBACK", models.AuditLog.target_id == "difficulty_classifier")
                .all()
            )
            assert len(rb_audit) >= 1

        assert open(os.path.join("models", "difficulty_classifier.joblib"), "rb").read() == pre_bytes[os.path.join("models", "difficulty_classifier.joblib")]

    finally:
        for p, orig_b in pre_bytes.items():
            with open(p, "wb") as fh:
                fh.write(orig_b)
        for arc in created_archives:
            if arc and os.path.exists(arc):
                os.remove(arc)
        with SessionLocal() as db:
            for mk, snap in pre_models.items():
                m = db.query(models.MLModel).filter(models.MLModel.model_key == mk).first()
                if m:
                    for k, v in snap.items():
                        setattr(m, k, v)
            if job_id:
                db.query(models.MLTrainingRun).filter(models.MLTrainingRun.job_id == job_id).delete(synchronize_session=False)
                db.query(models.AuditLog).filter(models.AuditLog.target_id == job_id).delete(synchronize_session=False)
            db.query(models.AuditLog).filter(
                models.AuditLog.action == "ML_MODEL_ROLLBACK",
                models.AuditLog.admin_user_id == step3c_sessions_fixture["admin_id"],
            ).delete(synchronize_session=False)
            db.commit()
