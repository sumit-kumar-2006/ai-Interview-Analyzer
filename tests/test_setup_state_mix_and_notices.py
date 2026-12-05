from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.auth import create_access_token
from backend.app.database import SessionLocal
from backend.app.models import User, UserProfile
from ml.ml_pipeline.prepare_unified_dataset import explain_weak_difficulty
from ml.ml_pipeline.question_selector import load_selection_config, select_interview_questions


def _make_q(qid: int, diff: str, role: str = "Backend Developer", skill: str = "Python", itype: str = "technical"):
    return SimpleNamespace(
        id=qid,
        question_text=f"Explain {skill} {diff} concept #{qid} for {role}",
        reference_answer=f"Comprehensive explanation of {skill} {diff} concept #{qid} including architecture and trade-offs.",
        interview_type=itype,
        category="Backend",
        difficulty=diff,
        role=role,
        skill=skill,
        skills=skill,
        exposure_count=0,
        is_active=1,
    )


def test_difficulty_mix_matrix_and_constraints():
    cfg = load_selection_config()
    mix = cfg["difficulty_mix"]

    assert mix["entry"]["beginner"] == {"easy": 0.85, "medium": 0.15, "hard": 0.00}
    assert mix["entry"]["medium"] == {"easy": 0.25, "medium": 0.60, "hard": 0.15}
    assert mix["entry"]["hard"] == {"easy": 0.00, "medium": 0.40, "hard": 0.60}

    assert mix["mid"]["beginner"] == {"easy": 0.75, "medium": 0.25, "hard": 0.00}
    assert mix["mid"]["medium"] == {"easy": 0.15, "medium": 0.60, "hard": 0.25}
    assert mix["mid"]["hard"] == {"easy": 0.00, "medium": 0.30, "hard": 0.70}

    assert mix["senior"]["beginner"] == {"easy": 0.70, "medium": 0.25, "hard": 0.05}
    assert mix["senior"]["medium"] == {"easy": 0.10, "medium": 0.55, "hard": 0.35}
    assert mix["senior"]["hard"] == {"easy": 0.00, "medium": 0.25, "hard": 0.75}

    assert mix["lead"]["beginner"] == {"easy": 0.65, "medium": 0.30, "hard": 0.05}
    assert mix["lead"]["medium"] == {"easy": 0.05, "medium": 0.50, "hard": 0.45}
    assert mix["lead"]["hard"] == {"easy": 0.00, "medium": 0.20, "hard": 0.80}

    pool = (
        [_make_q(i, "easy") for i in range(1, 15)]
        + [_make_q(i, "medium") for i in range(15, 30)]
        + [_make_q(i, "hard") for i in range(30, 45)]
        + [_make_q(i, "easy", role="General", skill="Communication", itype="behavioral") for i in range(45, 55)]
        + [_make_q(i, "medium", role="General", skill="Communication", itype="behavioral") for i in range(55, 65)]
    )

    for exp in ("Entry Level", "Mid Level", "Senior Level", "Lead"):
        res_hard = select_interview_questions(
            all_active_questions=pool,
            role="Backend Developer",
            experience_level=exp,
            interview_type="Mixed",
            difficulty="Hard",
            count=10,
            session_seed=f"hard-{exp}",
            config=cfg,
        )
        assert all((q.difficulty or "").lower() != "easy" for q in res_hard["questions"])

        res_beg = select_interview_questions(
            all_active_questions=pool,
            role="Backend Developer",
            experience_level=exp,
            interview_type="Technical",
            difficulty="Beginner",
            count=10,
            session_seed=f"beg-{exp}",
            config=cfg,
        )
        hard_cnt = sum(1 for q in res_beg["questions"] if (q.difficulty or "").lower() == "hard")
        assert hard_cnt <= 1  # <= 5% target (at most 1 rounded)


def test_small_pool_borrow_notice_and_skill_notice_cap():
    cfg = load_selection_config()
    small_pool = [
        _make_q(1, "hard"),
        _make_q(2, "hard"),
        _make_q(3, "medium"),
        _make_q(4, "medium"),
        _make_q(5, "medium"),
        _make_q(6, "medium"),
    ]
    res = select_interview_questions(
        all_active_questions=small_pool,
        role="Backend Developer",
        skills=["Rust", "Elixir", "Haskell", "Erlang", "Zig"],
        experience_level="Lead",
        interview_type="Technical",
        difficulty="Hard",
        count=6,
        session_seed="borrow-test",
        config=cfg,
    )
    notice = res["relaxation_notice"] or ""
    assert "\n" not in notice
    assert len(res["questions"]) == 6
    # Skill notice mentions at most 3 skills
    mentioned = [sk for sk in ("Rust", "Elixir", "Haskell", "Erlang", "Zig") if sk in notice]
    assert len(mentioned) <= 3

    # Without unmatched skills, tier borrowing notice appears explicitly
    res_borrow = select_interview_questions(
        all_active_questions=small_pool,
        role="Backend Developer",
        skills=[],
        experience_level="Lead",
        interview_type="Technical",
        difficulty="Hard",
        count=6,
        session_seed="borrow-test-2",
        config=cfg,
    )
    assert "borrowed" in (res_borrow["relaxation_notice"] or "").lower()
    assert "medium" in (res_borrow["relaxation_notice"] or "").lower()


def test_what_is_x_difficulty_rule():
    lbl_basic, rule_basic = explain_weak_difficulty(
        "What is HTML?",
        "HTML stands for HyperText Markup Language used to structure web pages.",
        "technical",
    )
    assert lbl_basic == "easy"
    assert "basic" in rule_basic

    lbl_non_basic, rule_non_basic = explain_weak_difficulty(
        "What is dependency injection?",
        "Dependency injection supplies an object's dependencies from the outside rather than creating them internally.",
        "technical",
    )
    assert lbl_non_basic == "medium"
    assert "what is" in rule_non_basic.lower()

    lbl_hard, _ = explain_weak_difficulty(
        "Design a distributed rate limiter across multi-region clusters",
        "Use token bucket with Redis and consistent hashing across regions.",
        "technical",
    )
    assert lbl_hard == "hard"


def test_api_interview_generate_payload_sync_and_no_default_profile_leak():
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.is_active == True, User.deleted_at == None).first()
        if not user:
            pytest.skip("No active user in DB")
        prof = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
        orig_state = None
        if prof:
            orig_state = (prof.resume_filename, prof.target_role, prof.skills)
            prof.resume_filename = None
            prof.target_role = "System Administrator / ML Lead"
            prof.skills = "System Architecture, FastAPI, Whisper ASR, MediaPipe"
            db.commit()
        token = create_access_token({"sub": str(user.id), "email": user.email})
    finally:
        db.close()

    client = TestClient(app)
    try:
        payload = {
            "count": 5,
            "difficulty": "Medium",
            "role": "Backend Developer",
            "experience_level": "Mid Level",
            "interview_type": "Mixed Interview",
            "skills": [],
            "parsed_resume": None,
        }
        res = client.post(
            "/api/interview/generate",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert res.status_code == 200, res.text
        data = res.json()
        meta = data["selection_meta"]
        cfg_used = meta["config_used"]
        assert cfg_used["experience_level"] == "mid"
        assert cfg_used["interview_type"] == "technical"
        assert cfg_used["difficulty"] == "medium"
        assert cfg_used["role"] == "Backend Developer"

        notice = meta.get("relaxation_notice") or ""
        for leaked in ("FastAPI", "Whisper", "MediaPipe", "System Architecture"):
            assert leaked not in notice
            assert leaked not in (meta.get("unmatched_skills") or [])
    finally:
        if orig_state is not None:
            db = SessionLocal()
            try:
                prof = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
                if prof:
                    prof.resume_filename, prof.target_role, prof.skills = orig_state
                    db.commit()
            finally:
                db.close()
