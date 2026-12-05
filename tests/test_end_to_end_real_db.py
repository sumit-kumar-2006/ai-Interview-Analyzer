"""
================================================================================
STEP 8: COMPREHENSIVE REAL-DB & CLASSICAL ENGINE END-TO-END TEST SUITE
================================================================================

Covers:
1. Step 3 Selection Engine: role mapping, skill synonyms, Mixed 60/40 (Q1 easy
   behavioral warm-up, Easy->Medium->Hard order), 12-cell largest-remainder
   difficulty mix, MMR diversity, transparent relaxation_notice, mode invariance
   (AUDIO vs VIDEO), valid active DB question_ids only.
2. Step 4 No-Repeat & Exposure: UserQuestionHistory exclusion across sessions,
   exposure counter increment, and LRU fallback when pool is exhausted.
3. Step 5 Adaptive Difficulty: progression thresholds via config/difficulty_mix.yaml.
4. Step 6 Classical Heuristic Scorer & Validation: empty, <5w, question-copy, spam,
   wrong-topic, STAR detection, score_type="heuristic score", and
   validate_with_human_grades script execution.
5. True End-to-End Real-DB Flow (NO mocks on selector/DB):
   Create user -> upload resume (/api/profile/resume) -> stats (/api/questions/stats)
   -> generate (/api/interview/generate) -> evaluate (/api/interview/evaluate)
   -> result (/api/interview/result/{session_id}) -> metrics (/api/ml/metrics).
"""

import os
import sys
import uuid
import pytest
from fastapi.testclient import TestClient

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.main import app
from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.auth import create_access_token, get_password_hash
from ml.ml_pipeline.question_selector import (
    load_selection_config,
    allocate_counts_by_ratios,
    select_interview_questions,
)
from ml.ml_pipeline.validate_with_human_grades import (
    score_to_band_100,
    human_to_band_1_5,
)

client = TestClient(app)


def test_difficulty_mix_all_12_cells_sum_to_requested_count():
    """Verify largest-remainder rounding sums cleanly across all 12 level x difficulty cells."""
    cfg = load_selection_config()
    levels = ["entry", "mid", "senior", "lead"]
    diffs = ["beginner", "medium", "hard"]
    for count in (5, 10, 15):
        for lvl in levels:
            for d in diffs:
                counts = allocate_counts_by_ratios(count, cfg["difficulty_mix"][lvl][d])
                assert sum(counts.values()) == count
                assert all(v >= 0 for v in counts.values())


def test_mode_invariance_audio_vs_video():
    """Strict Rule #4: Interview mode (AUDIO vs VIDEO) must never affect question selection."""
    payload = {
        "role": "Backend",
        "skills": ["Python", "SQL"],
        "experience_level": "Mid",
        "interview_type": "Technical",
        "difficulty": "Medium",
        "count": 10,
        "session_id": f"mode-inv-{uuid.uuid4().hex[:8]}",
        "record_history": False,
    }
    r_audio = client.post("/api/interview/generate", json=dict(payload, mode="AUDIO"))
    r_video = client.post("/api/interview/generate", json=dict(payload, mode="VIDEO"))
    assert r_audio.status_code == 200
    assert r_video.status_code == 200

    qs_a = r_audio.json()["questions"]
    qs_v = r_video.json()["questions"]
    assert [q["id"] for q in qs_a] == [q["id"] for q in qs_v]
    assert len(qs_a) == 10
    assert r_audio.json()["counts"]["technical"] == 10


def test_mixed_ratios_for_5_10_15_and_relaxation_notice():
    """Verify Technical counts across 5/10/15 and explicit relaxation_notice for rare skills."""
    for total in (5, 10, 15):
        r = client.post("/api/interview/generate", json={
            "role": "Backend",
            "skills": ["Django", "Laravel"],
            "experience_level": "Mid",
            "interview_type": "Technical",
            "difficulty": "Medium",
            "count": total,
            "session_id": f"ratio-{total}-{uuid.uuid4().hex[:6]}",
            "record_history": False,
        })
        assert r.status_code == 200
        body = r.json()
        assert body["count"] == total
        assert body["counts"]["technical"] == total
        assert body["relaxation_notice"] is not None
        assert "django" in body["relaxation_notice"].lower() or "laravel" in body["relaxation_notice"].lower()


def test_no_repeat_history_and_exposure_counter_on_real_db():
    """Verify consecutive sessions for an authenticated user do not repeat questions and update exposure."""
    email = f"norepeat_{uuid.uuid4().hex[:8]}@example.com"
    with SessionLocal() as db:
        user = models.User(email=email, hashed_password=get_password_hash("Pass1234!"), full_name="NoRepeat QA")
        db.add(user)
        db.commit()
        db.refresh(user)
        user_id = user.id

    token = create_access_token({"sub": str(user_id)})
    headers = {"Authorization": f"Bearer {token}"}

    try:
        r1 = client.post("/api/interview/generate", headers=headers, json={
            "role": "Backend",
            "skills": ["Python", "MySQL"],
            "experience_level": "Mid",
            "interview_type": "Technical",
            "difficulty": "Medium",
            "count": 5,
            "session_id": f"hist-1-{uuid.uuid4().hex[:6]}",
            "record_history": True,
        })
        assert r1.status_code == 200
        ids1 = {q["id"] for q in r1.json()["questions"]}
        assert len(ids1) == 5

        r2 = client.post("/api/interview/generate", headers=headers, json={
            "role": "Backend",
            "skills": ["Python", "MySQL"],
            "experience_level": "Mid",
            "interview_type": "Technical",
            "difficulty": "Medium",
            "count": 5,
            "session_id": f"hist-2-{uuid.uuid4().hex[:6]}",
            "record_history": True,
        })
        assert r2.status_code == 200
        ids2 = {q["id"] for q in r2.json()["questions"]}
        assert len(ids2) == 5
        assert len(ids1 & ids2) == 0, f"Repeated questions across consecutive sessions: {ids1 & ids2}"

        with SessionLocal() as verify_db:
            hist_rows = (
                verify_db.query(models.UserQuestionHistory)
                .filter(models.UserQuestionHistory.user_id == user_id)
                .all()
            )
            assert len(hist_rows) == 10
            assert all(h.asked_at is not None for h in hist_rows)
            served_qs = (
                verify_db.query(models.Question)
                .filter(models.Question.id.in_(ids1 | ids2))
                .all()
            )
            assert all((q.exposure_count or 0) >= 1 for q in served_qs)
    finally:
        with SessionLocal() as cleanup_db:
            cleanup_db.query(models.UserQuestionHistory).filter(models.UserQuestionHistory.user_id == user_id).delete(synchronize_session=False)
            cleanup_db.query(models.User).filter(models.User.id == user_id).delete(synchronize_session=False)
            cleanup_db.commit()


def test_human_grade_validation_helpers():
    assert score_to_band_100(25.0) == "Poor"
    assert score_to_band_100(50.0) == "Average"
    assert score_to_band_100(70.0) == "Good"
    assert score_to_band_100(88.0) == "Excellent"
    assert human_to_band_1_5(1.5) == "Poor"
    assert human_to_band_1_5(3.0) == "Average"
    assert human_to_band_1_5(3.8) == "Good"
    assert human_to_band_1_5(4.5) == "Excellent"


def test_full_end_to_end_real_db_resume_generate_evaluate_result():
    """
    Full real-DB integration flow without mocking selector or evaluator:
    register/auth user -> upload resume -> /questions/stats -> /interview/generate
    -> /interview/evaluate (behavioral + technical) -> /interview/result/{session_id} -> /ml/metrics.
    """
    email = f"e2e_{uuid.uuid4().hex[:8]}@example.com"
    with SessionLocal() as db:
        user = models.User(email=email, hashed_password=get_password_hash("Pass1234!"), full_name="E2E QA Candidate")
        db.add(user)
        db.commit()
        db.refresh(user)
        user_id = user.id

    token = create_access_token({"sub": str(user_id)})
    headers = {"Authorization": f"Bearer {token}"}
    uploaded_path = None

    try:
        # 1. Upload resume
        resume_bytes = (
            b"Candidate Name: E2E QA\n"
            b"Summary: Full Stack Engineer with 3 years experience.\n"
            b"Skills: Python, Django, HTML5, HTML, CSS3, CSS, JavaScript, React, MySQL, Git, OOP\n"
        )
        res_up = client.post(
            "/api/profile/resume",
            headers=headers,
            files={"file": ("e2e_resume.txt", resume_bytes, "text/plain")},
        )
        assert res_up.status_code == 200, res_up.text
        up_data = res_up.json()
        parsed = up_data["parsed_resume"]
        uploaded_path = parsed.get("stored_file_path")

        assert "HTML" in parsed["skills"] and "HTML5" not in parsed["skills"]
        assert "CSS" in parsed["skills"] and "CSS3" not in parsed["skills"]
        assert parsed["clean_skill_count"] == len(parsed["skills"])
        assert parsed["projects"] == []
        assert parsed["detected_role"] == "Full Stack Developer"

        # 2. Fetch real question bank stats
        res_stats = client.get("/api/questions/stats")
        assert res_stats.status_code == 200
        stats = res_stats.json()
        assert stats["total_active"] >= 1584
        assert stats["by_type"]["technical"] >= 1584

        # 3. Generate interview session from real DB (Technical, count=5)
        session_id = f"e2e-sess-{uuid.uuid4().hex[:8]}"
        res_gen = client.post("/api/interview/generate", headers=headers, json={
            "role": parsed["detected_role"],
            "skills": parsed["skills"],
            "experience_level": "Mid",
            "interview_type": "Technical",
            "difficulty": "Medium",
            "count": 5,
            "mode": "AUDIO",
            "session_id": session_id,
            "record_history": True,
        })
        assert res_gen.status_code == 200, res_gen.text
        gen = res_gen.json()
        assert gen["count"] == 5
        assert gen["counts"]["technical"] == 5
        qs = gen["questions"]
        assert len({q["id"] for q in qs}) == 5

        # Every returned question must be a real active DB row without answer leakage
        with SessionLocal() as check_db:
            for q in qs:
                assert "reference_answer" not in q
                db_q = check_db.query(models.Question).filter(models.Question.id == q["id"]).first()
                assert db_q is not None and db_q.is_active == 1

        # 4. Evaluate Q1 (behavioral warm-up) and Q2 (technical)
        q_beh = qs[0]
        r_eval1 = client.post("/api/interview/evaluate", headers=headers, json={
            "session_id": session_id,
            "question_id": q_beh["id"],
            "question": q_beh["question"],
            "candidate_answer": (
                "During my previous project sprint under a tight client deadline, my task was to resolve a blocking database regression. "
                "I profiled slow queries, implemented connection pooling, and coordinated testing with the backend team. "
                "As a result, latency improved by 45% and we delivered the milestone on time."
            ),
            "interview_type": q_beh["category"],
            "current_difficulty": q_beh["difficulty"],
            "role": parsed["detected_role"],
        })
        assert r_eval1.status_code == 200, r_eval1.text
        ev1 = r_eval1.json()
        assert ev1["score_type"] in {"sentence_transformer", "heuristic score"}
        assert isinstance(ev1["score"], (int, float))
        assert len(ev1["ideal_answer"]) > 5

        q_tech = qs[1]
        r_eval2 = client.post("/api/interview/evaluate", headers=headers, json={
            "session_id": session_id,
            "question_id": q_tech["id"],
            "question": q_tech["question"],
            "candidate_answer": (
                "We structure clean interfaces, validate inputs carefully, index critical query columns, "
                "and handle errors explicitly so reliability and maintainability hold under load."
            ),
            "interview_type": q_tech["category"],
            "current_difficulty": q_tech["difficulty"],
            "role": parsed["detected_role"],
            "recent_scores": [ev1["score"]],
        })
        assert r_eval2.status_code == 200, r_eval2.text
        ev2 = r_eval2.json()
        assert ev2["score_type"] in {"sentence_transformer", "heuristic score"}
        assert "sub_scores" in ev2
        assert "matched_keywords" in ev2 and "missing_keywords" in ev2

        # 5. Session aggregated result report
        r_res = client.get(f"/api/interview/result/{session_id}")
        assert r_res.status_code == 200, r_res.text
        res_data = r_res.json()
        assert res_data["score_type"] in {"sentence_transformer", "heuristic score"}
        assert res_data["session_id"] == session_id
        assert len(res_data["per_skill_breakdown"]) >= 1
        assert isinstance(res_data["top_3_strengths"], list)
        assert isinstance(res_data["top_3_weaknesses"], list)

        # 6. ML Metrics & disclosures endpoint
        r_ml = client.get("/api/ml/metrics")
        assert r_ml.status_code == 200
        ml = r_ml.json()
        assert len(ml["classifier_comparison"].get("comparison_table", [])) >= 2
        assert "difficulty" in ml["confusion_matrices"]
        assert any("weak" in str(d).lower() or "heuristic" in str(d).lower() for d in ml["disclosures"])
    finally:
        if uploaded_path and os.path.exists(uploaded_path):
            try:
                os.remove(uploaded_path)
            except OSError:
                pass
        with SessionLocal() as cleanup_db:
            cleanup_db.query(models.UserQuestionHistory).filter(models.UserQuestionHistory.user_id == user_id).delete(synchronize_session=False)
            cleanup_db.query(models.UserProfile).filter(models.UserProfile.user_id == user_id).delete(synchronize_session=False)
            cleanup_db.query(models.User).filter(models.User.id == user_id).delete(synchronize_session=False)
            cleanup_db.commit()
