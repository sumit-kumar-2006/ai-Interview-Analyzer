import io
import os
import uuid
from types import SimpleNamespace

from fastapi.testclient import TestClient

from backend.app.auth import create_access_token, hash_password
from backend.app.database import SessionLocal
from backend.app.evaluator import AnswerEvaluator
from backend.app.main import app
from backend.app.models import Interview, Question, QuestionResult, User, UserProfile, UserQuestionHistory
from ml.ml_pipeline.question_selector import (
    allocate_counts_by_ratios,
    load_selection_config,
    select_interview_questions,
)

client = TestClient(app)


def _make_q(qid: int, diff: str, role: str = "Backend Developer", skill: str = "Python", itype: str = "technical"):
    return SimpleNamespace(
        id=qid,
        question_text=f"Explain {skill} {diff} concept #{qid} for {role}",
        reference_answer=f"Detailed explanation of {skill} {diff} concept #{qid} covering trade-offs.",
        interview_type=itype,
        category="Backend" if itype == "technical" else "Behavioral",
        difficulty=diff,
        role=role if itype == "technical" else "General",
        skill=skill,
        skills=skill,
        exposure_count=0,
        is_active=1,
    )


def test_difficulty_counts_match_all_12_cells():
    cfg = load_selection_config()
    pool = (
        [_make_q(i, "easy") for i in range(1, 25)]
        + [_make_q(i, "medium") for i in range(25, 50)]
        + [_make_q(i, "hard") for i in range(50, 75)]
    )
    for exp_key, exp_lbl in [("entry", "Entry Level"), ("mid", "Mid Level"), ("senior", "Senior Level"), ("lead", "Lead")]:
        for diff_key, diff_lbl in [("beginner", "Beginner"), ("medium", "Medium"), ("hard", "Hard")]:
            expected = allocate_counts_by_ratios(10, cfg["difficulty_mix"][exp_key][diff_key])
            res = select_interview_questions(
                all_active_questions=pool,
                role="Backend Developer",
                experience_level=exp_lbl,
                interview_type="Technical",
                difficulty=diff_lbl,
                count=10,
                session_seed=f"cell-{exp_key}-{diff_key}",
                config=cfg,
            )
            actual = {"easy": 0, "medium": 0, "hard": 0}
            for q in res["questions"]:
                d = (q.difficulty or "medium").lower()
                actual[d] = actual.get(d, 0) + 1
            assert actual == expected, f"Mismatch for {exp_key}/{diff_key}: {actual} != {expected}"


def test_behavioral_not_filtered_by_role_and_mixed_60_40():
    cfg = {**load_selection_config(), "enabled_interview_types": ["technical", "behavioral", "mixed"]}
    pool = (
        [_make_q(i, "easy", role="Backend Developer") for i in range(1, 15)]
        + [_make_q(i, "medium", role="Backend Developer") for i in range(15, 30)]
        + [_make_q(i, "hard", role="Backend Developer") for i in range(30, 45)]
        + [_make_q(i, "easy", role="General", skill="Communication", itype="behavioral") for i in range(45, 60)]
        + [_make_q(i, "medium", role="General", skill="Communication", itype="behavioral") for i in range(60, 75)]
        + [_make_q(i, "hard", role="General", skill="Communication", itype="behavioral") for i in range(75, 90)]
    )

    # Behavioral ignores target role completely
    res_beh_fe = select_interview_questions(
        all_active_questions=pool,
        role="Frontend Developer",
        experience_level="Mid Level",
        interview_type="Behavioral",
        difficulty="Medium",
        count=10,
        session_seed="beh-role-test",
        config=cfg,
    )
    res_beh_do = select_interview_questions(
        all_active_questions=pool,
        role="DevOps Engineer",
        experience_level="Mid Level",
        interview_type="Behavioral",
        difficulty="Medium",
        count=10,
        session_seed="beh-role-test",
        config=cfg,
    )
    assert [q.id for q in res_beh_fe["questions"]] == [q.id for q in res_beh_do["questions"]]
    assert all(q.interview_type == "behavioral" for q in res_beh_fe["questions"])

    # Mixed uses 60/40 split (6 technical, 4 behavioral for count=10)
    res_mixed = select_interview_questions(
        all_active_questions=pool,
        role="Backend Developer",
        experience_level="Mid Level",
        interview_type="Mixed Interview",
        difficulty="Medium",
        count=10,
        session_seed="mixed-60-40",
        config=cfg,
    )
    tech_cnt = sum(1 for q in res_mixed["questions"] if q.interview_type == "technical")
    beh_cnt = sum(1 for q in res_mixed["questions"] if q.interview_type == "behavioral")
    assert tech_cnt == 6 and beh_cnt == 4


def test_every_returned_question_id_exists_in_db_and_mode_invariant():
    res_audio = client.post(
        "/api/interview/generate",
        json={
            "count": 5,
            "difficulty": "Medium",
            "role": "Backend Developer",
            "experience_level": "Mid Level",
            "interview_type": "Mixed Interview",
            "session_id": "mode_invariance_seed_123",
            "mode": "audio",
            "record_history": False,
        },
    )
    res_text = client.post(
        "/api/interview/generate",
        json={
            "count": 5,
            "difficulty": "Medium",
            "role": "Backend Developer",
            "experience_level": "Mid Level",
            "interview_type": "Mixed Interview",
            "session_id": "mode_invariance_seed_123",
            "mode": "text",
            "record_history": False,
        },
    )
    assert res_audio.status_code == 200 and res_text.status_code == 200
    ids_audio = [q["id"] for q in res_audio.json()["questions"]]
    ids_text = [q["id"] for q in res_text.json()["questions"]]
    assert ids_audio == ids_text, "mode must never alter selected questions"

    with SessionLocal() as db:
        db_ids = {r[0] for r in db.query(Question.id).filter(Question.id.in_(ids_audio)).all()}
        assert set(ids_audio) == db_ids


def test_same_input_gives_identical_score_deterministically():
    ev = AnswerEvaluator()
    q = "What is a database index and why is it important?"
    ref = "A database index is a B-tree or hash data structure that speeds up read queries by avoiding full table scans."
    cand = "A database index uses a B-tree structure to speed up read lookups without scanning the entire table."
    r1 = ev.evaluate(question=q, candidate_answer=cand, reference_answer=ref, question_category="technical")
    r2 = ev.evaluate(question=q, candidate_answer=cand, reference_answer=ref, question_category="technical")
    assert r1["final_score"] == r2["final_score"]
    assert r1["sub_scores"] == r2["sub_scores"]


def test_e2e_resume_upload_generate_evaluate_result():
    db = SessionLocal()
    email = f"e2e_{uuid.uuid4().hex[:8]}@example.com"
    u = User(email=email, hashed_password=hash_password("E2ePass#12345"), is_admin=False, is_active=True)
    db.add(u)
    db.commit()
    db.refresh(u)
    uid = u.id
    db.close()

    token = create_access_token({"sub": str(uid), "email": email})
    headers = {"Authorization": f"Bearer {token}"}
    uploaded_disk_path = None

    try:
        # 1. Resume upload (.txt)
        resume_bytes = (
            b"Alex Rivera\n"
            b"Target Role: Backend Developer\n"
            b"Skills: Python, FastAPI, Django, MySQL, Docker, REST APIs, Redis\n"
            b"Experience: 4 years building scalable backend microservices.\n"
        )
        up_res = client.post(
            "/api/profile/resume",
            files={"file": ("alex_resume.txt", io.BytesIO(resume_bytes), "text/plain")},
            headers=headers,
        )
        assert up_res.status_code == 200, up_res.text
        up_data = up_res.json()
        parsed_resume = up_data["parsed_resume"]
        assert "Python" in parsed_resume["skills"]
        file_url = parsed_resume.get("file_url") or ""
        if file_url.startswith("/uploads/resumes/"):
            uploaded_disk_path = file_url.lstrip("/")

        # 2. Generate interview session using uploaded resume skills
        gen_res = client.post(
            "/api/interview/generate",
            json={
                "count": 3,
                "difficulty": "Medium",
                "role": parsed_resume.get("detected_role") or "Backend Developer",
                "experience_level": "Mid Level",
                "interview_type": "Technical",
                "skills": parsed_resume["skills"],
                "parsed_resume": parsed_resume,
                "record_history": True,
            },
            headers=headers,
        )
        assert gen_res.status_code == 200, gen_res.text
        gen_data = gen_res.json()
        session_id = gen_data["session_id"]
        qs = gen_data["questions"]
        assert len(qs) == 3

        # 3. Evaluate answer via /api/interview/evaluate
        q0 = qs[0]
        eval_res = client.post(
            "/api/interview/evaluate",
            json={
                "session_id": session_id,
                "question_id": q0["id"],
                "question_number": 1,
                "question": q0["question"],
                "candidate_answer": "This backend architecture pattern decouples components, improves scalability, and reduces latency in production services.",
                "category": q0.get("category") or "technical",
            },
            headers=headers,
        )
        assert eval_res.status_code == 200, eval_res.text
        ev_data = eval_res.json()
        assert "final_score" in ev_data and 0.0 <= ev_data["final_score"] <= 100.0
        assert "sub_scores" in ev_data

        # 4. Fetch session result via /api/interview/result/{session_id}
        res_out = client.get(f"/api/interview/result/{session_id}", headers=headers)
        assert res_out.status_code == 200, res_out.text
        result_data = res_out.json()
        assert result_data["session_id"] == session_id
        assert len(result_data["questions"]) >= 1
    finally:
        if uploaded_disk_path and os.path.exists(uploaded_disk_path):
            try:
                os.remove(uploaded_disk_path)
            except OSError:
                pass
        with SessionLocal() as cleanup_db:
            iv_ids = [r[0] for r in cleanup_db.query(Interview.id).filter(Interview.user_id == uid).all()]
            if iv_ids:
                cleanup_db.query(QuestionResult).filter(QuestionResult.interview_id.in_(iv_ids)).delete(synchronize_session=False)
                cleanup_db.query(Interview).filter(Interview.id.in_(iv_ids)).delete(synchronize_session=False)
            cleanup_db.query(UserQuestionHistory).filter(UserQuestionHistory.user_id == uid).delete(synchronize_session=False)
            cleanup_db.query(UserProfile).filter(UserProfile.user_id == uid).delete(synchronize_session=False)
            cleanup_db.query(User).filter(User.id == uid).delete(synchronize_session=False)
            cleanup_db.commit()


def test_old_session_other_interview_type_result_handling():
    """Verify legacy sessions saved with interview_type='behavioral' or 'mixed' still load cleanly."""
    with SessionLocal() as db:
        old_iv = db.query(Interview).filter(Interview.interview_type.in_(["behavioral", "mixed", "Behavioral", "Mixed Interview"])).first()
        if old_iv is not None:
            r = client.get(f"/api/interview/result/{old_iv.id}")
            assert r.status_code == 200
            return

    # If none exist in DB, create a temporary legacy 'behavioral' interview & verify /api/interview/result/{id}
    db = SessionLocal()
    email = f"legacy_sess_{uuid.uuid4().hex[:8]}@example.com"
    u = User(email=email, hashed_password=hash_password("LegPass#12345"), is_admin=False, is_active=True)
    db.add(u)
    db.commit()
    db.refresh(u)
    iv = Interview(
        user_id=u.id,
        target_role="Software Engineer",
        experience_level="Mid Level",
        interview_type="behavioral",
        difficulty="Medium",
        overall_score=78.0,
        questions_answered=1,
    )
    db.add(iv)
    db.commit()
    db.refresh(iv)
    qr = QuestionResult(
        interview_id=iv.id,
        question_number=1,
        question="Tell me about a time you resolved a team conflict.",
        reference_answer="Situation Task Action Result",
        transcript="Situation: We disagreed on API versioning. Task: Align team. Action: Benchmarked both. Result: Shipped on time.",
        final_score=78.0,
    )
    db.add(qr)
    db.commit()
    uid, iv_id = u.id, iv.id
    db.close()

    try:
        tok = create_access_token({"sub": str(uid), "email": email})
        r = client.get(f"/api/interview/result/{iv_id}", headers={"Authorization": f"Bearer {tok}"})
        assert r.status_code == 200, r.text
        assert r.json()["overall_score"] == 78.0
        assert len(r.json()["questions"]) == 1
    finally:
        with SessionLocal() as cleanup:
            cleanup.query(QuestionResult).filter(QuestionResult.interview_id == iv_id).delete(synchronize_session=False)
            cleanup.query(Interview).filter(Interview.id == iv_id).delete(synchronize_session=False)
            cleanup.query(User).filter(User.id == uid).delete(synchronize_session=False)
            cleanup.commit()
