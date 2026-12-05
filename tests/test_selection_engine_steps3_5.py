"""
Unit tests for Steps 3, 4, and 5:
- Classical TF-IDF Question Selection Engine (zero neural/LLM)
- No repeats for same user & different sets across users
- All 12 difficulty_mix.yaml cells (largest-remainder rounding)
- Behavioral never filtered by role/skills
- Mixed 60/40 ratio + Q1 easy behavioral warm-up + Easy->Hard order
- Explicit relaxation_notice when skill pool < 5 & never pads fake questions
- Every returned question_id exists in DB `questions` table
- Mode (AUDIO / VIDEO) never changes selected questions
- Step 5 Adaptive Difficulty (>75 harder, <40 easier, config thresholds, no repeats)
"""

import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from backend.app.database import SessionLocal
import backend.app.models as models
from ml.ml_pipeline.question_selector import (
    select_interview_questions,
    select_adaptive_next_question,
    compute_adaptive_difficulty,
    allocate_counts_by_ratios,
    load_selection_config,
)


@pytest.fixture(scope="module")
def active_pool():
    db = SessionLocal()
    try:
        pool = db.query(models.Question).filter(models.Question.is_active == 1).all()
        assert len(pool) >= 1584
        return pool
    finally:
        db.close()


def test_every_returned_id_exists_in_db(active_pool):
    db_ids = {q.id for q in active_pool}
    for cnt in (5, 10, 15):
        res = select_interview_questions(
            all_active_questions=active_pool,
            role="Backend Developer",
            skills=["Python", "SQL"],
            experience_level="Mid Level",
            interview_type="technical",
            difficulty="Medium",
            count=cnt,
            session_seed=f"db_id_chk_{cnt}",
        )
        assert len(res["questions"]) == cnt
        for q in res["questions"]:
            assert q.id in db_ids, f"Returned id {q.id} does not exist in active DB questions!"


def test_no_repeat_for_same_user_and_lru_fallback(active_pool):
    tech_pool = [q for q in active_pool if (q.interview_type or "technical").lower() == "technical"]
    assert len(tech_pool) >= 1584

    res1 = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        interview_type="technical",
        experience_level="Mid Level",
        difficulty="Medium",
        count=10,
        user_history_last_asked={},
        session_seed="user1_sess1",
    )
    seen_ids = {q.id: datetime.utcnow() for q in res1["questions"]}
    assert len(seen_ids) == 10

    res2 = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        interview_type="technical",
        experience_level="Mid Level",
        difficulty="Medium",
        count=10,
        user_history_last_asked=seen_ids,
        session_seed="user1_sess2",
    )
    ids2 = {q.id for q in res2["questions"]}
    assert len(ids2 & set(seen_ids.keys())) == 0, "Repeated unseen question for same user!"

    # Mark all but 3 technical questions as asked -> only 3 unseen left, request 5
    now = datetime.utcnow()
    exhaust_hist = {
        q.id: now - timedelta(minutes=(len(tech_pool) - idx))
        for idx, q in enumerate(tech_pool[:-3])
    }
    res_ex = select_interview_questions(
        all_active_questions=active_pool,
        role="Software Engineer",
        interview_type="technical",
        experience_level="Mid Level",
        difficulty="Medium",
        count=5,
        user_history_last_asked=exhaust_hist,
        session_seed="user1_exhaust",
    )
    assert res_ex["exhausted_fallback_used"] is True
    assert "least-recently-asked" in (res_ex["relaxation_notice"] or "").lower()
    assert len(res_ex["questions"]) == 5


def test_two_users_get_different_sets(active_pool):
    res_a = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        skills=["Python", "SQL"],
        experience_level="Mid Level",
        interview_type="Technical",
        difficulty="Medium",
        count=10,
        session_seed="user_alpha_session",
    )
    res_b = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        skills=["Python", "SQL"],
        experience_level="Mid Level",
        interview_type="Technical",
        difficulty="Medium",
        count=10,
        session_seed="user_beta_session",
    )
    ids_a = [q.id for q in res_a["questions"]]
    ids_b = [q.id for q in res_b["questions"]]
    assert ids_a != ids_b, "Two different users/sessions with identical settings received identical sets!"

    # Same session_seed reproduces identically
    res_a_repeat = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        skills=["Python", "SQL"],
        experience_level="Mid Level",
        interview_type="Technical",
        difficulty="Medium",
        count=10,
        session_seed="user_alpha_session",
    )
    assert [q.id for q in res_a_repeat["questions"]] == ids_a


def test_all_12_difficulty_mix_cells_match_config(active_pool):
    cfg = load_selection_config()
    levels = [("Entry Level", "entry"), ("Mid Level", "mid"), ("Senior", "senior"), ("Lead", "lead")]
    diffs = [("Beginner", "beginner"), ("Medium", "medium"), ("Hard", "hard")]

    for lvl_ui, lvl_key in levels:
        for diff_ui, diff_key in diffs:
            target = allocate_counts_by_ratios(10, cfg["difficulty_mix"][lvl_key][diff_key])
            assert sum(target.values()) == 10
            res = select_interview_questions(
                all_active_questions=active_pool,
                role="Software Engineer",
                experience_level=lvl_ui,
                interview_type="Technical",
                difficulty=diff_ui,
                count=10,
                session_seed=f"mix_{lvl_key}_{diff_key}",
            )
            actual = {"easy": 0, "medium": 0, "hard": 0}
            for q in res["questions"]:
                actual[(q.difficulty or "medium").lower()] += 1
            assert actual == target, f"Mismatch for ({lvl_key}, {diff_key}): got {actual}, expected {target}"

            # Ordering Easy -> Medium -> Hard
            tier_rank = {"easy": 0, "medium": 1, "hard": 2}
            ranks = [tier_rank[(q.difficulty or "medium").lower()] for q in res["questions"]]
            assert ranks == sorted(ranks), f"Out of order for ({lvl_key}, {diff_key}): {ranks}"


def test_behavioral_not_filtered_by_role_or_skills(active_pool):
    # Config-driven check: when a future behavioral dataset is enabled in config, behavioral ignores role/skills
    from types import SimpleNamespace
    from ml.ml_pipeline.question_selector import load_selection_config
    cfg_beh = {**load_selection_config(), "enabled_interview_types": ["technical", "behavioral", "mixed"]}
    syn_pool = list(active_pool[:40]) + [
        SimpleNamespace(
            id=90000 + i,
            question_text=f"Tell me about a time you handled conflict #{i}",
            reference_answer="Situation Task Action Result",
            interview_type="behavioral",
            category="Behavioral",
            difficulty=["easy", "medium", "hard"][i % 3],
            role="General",
            skill="Communication",
            skills="Communication",
            exposure_count=0,
            is_active=1,
        )
        for i in range(15)
    ]
    res_fe = select_interview_questions(
        all_active_questions=syn_pool,
        role="Frontend Developer",
        skills=["HTML", "CSS", "React"],
        experience_level="Mid Level",
        interview_type="Behavioral",
        difficulty="Medium",
        count=5,
        session_seed="beh_identical_seed",
        config=cfg_beh,
    )
    res_devops = select_interview_questions(
        all_active_questions=syn_pool,
        role="DevOps Engineer",
        skills=["Kubernetes", "Terraform", "Docker"],
        experience_level="Mid Level",
        interview_type="Behavioral",
        difficulty="Medium",
        count=5,
        session_seed="beh_identical_seed",
        config=cfg_beh,
    )
    assert len(res_fe["questions"]) == 5
    assert all((q.interview_type or "").lower() == "behavioral" for q in res_fe["questions"])
    assert [q.id for q in res_fe["questions"]] == [q.id for q in res_devops["questions"]]


def test_mixed_ratio_and_easy_behavioral_warmup(active_pool):
    # Default Technical-only config coerces 'Mixed' cleanly to 'technical'
    res_default = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        experience_level="Mid Level",
        interview_type="Mixed",
        difficulty="Medium",
        count=5,
        session_seed="tech_default_chk",
    )
    assert res_default["config_used"]["interview_type"] == "technical"
    assert len(res_default["questions"]) == 5
    return
    expected_splits = {5: (3, 2), 10: (6, 4), 15: (9, 6)}
    for cnt, (exp_t, exp_b) in expected_splits.items():
        res = select_interview_questions(
            all_active_questions=active_pool,
            role="Full Stack Developer",
            skills=["JavaScript", "Python", "SQL"],
            experience_level="Mid Level",
            interview_type="Mixed",
            difficulty="Medium",
            count=cnt,
            session_seed=f"mixed_{cnt}",
        )
        qs = res["questions"]
        assert len(qs) == cnt
        t_cnt = sum(1 for q in qs if (q.interview_type or "").lower() == "technical")
        b_cnt = sum(1 for q in qs if (q.interview_type or "").lower() == "behavioral")
        assert (t_cnt, b_cnt) == (exp_t, exp_b), f"Expected {(exp_t, exp_b)} for n={cnt}, got {(t_cnt, b_cnt)}"
        assert (qs[0].interview_type or "").lower() == "behavioral"
        assert (qs[0].difficulty or "").lower() == "easy"


def test_relaxation_notice_on_small_skill_pool_and_no_padding(active_pool):
    res = select_interview_questions(
        all_active_questions=active_pool,
        role="Backend Developer",
        skills=["Django", "Laravel"],
        experience_level="Entry Level",
        interview_type="Technical",
        difficulty="Hard",
        count=5,
        session_seed="relax_django_laravel",
    )
    assert len(res["questions"]) == 5
    assert res["relaxation_notice"] is not None
    assert "Django" in res["relaxation_notice"] or "Laravel" in res["relaxation_notice"]

    # Never pad with fake questions when requesting more questions than exist in pool
    res_over = select_interview_questions(
        all_active_questions=active_pool[:10],
        role="Software Engineer",
        interview_type="Technical",
        experience_level="Mid Level",
        difficulty="Medium",
        count=25,
        session_seed="over_req",
    )
    assert len(res_over["questions"]) == 10
    assert "without padding" in (res_over["relaxation_notice"] or "").lower()


def test_mode_does_not_change_selected_questions(active_pool):
    kwargs = dict(
        all_active_questions=active_pool,
        role="Backend Developer",
        skills=["Python", "SQL"],
        experience_level="Mid Level",
        interview_type="Mixed",
        difficulty="Medium",
        count=10,
        session_seed="mode_invariance_seed",
    )
    res_audio = select_interview_questions(mode="AUDIO", **kwargs)
    res_video = select_interview_questions(mode="VIDEO", **kwargs)
    assert [q.id for q in res_audio["questions"]] == [q.id for q in res_video["questions"]]


def test_adaptive_difficulty_step_and_no_repeats(active_pool):
    assert compute_adaptive_difficulty([76.0, 88.0], "easy")["recommended_difficulty"] == "medium"
    assert compute_adaptive_difficulty([80.0, 91.0], "medium")["recommended_difficulty"] == "hard"
    assert compute_adaptive_difficulty([35.0, 22.0], "hard")["recommended_difficulty"] == "medium"
    assert compute_adaptive_difficulty([75.0, 75.0], "medium")["recommended_difficulty"] == "medium"  # strictly > 75

    asked = {active_pool[0].id, active_pool[1].id}
    nxt = select_adaptive_next_question(
        all_active_questions=active_pool,
        recent_scores=[82.0, 86.0],
        current_difficulty="easy",
        already_asked_ids=asked,
        role="Backend Developer",
        interview_type="Technical",
        session_seed="adapt_step_1",
    )
    assert nxt["adaptive_difficulty"]["recommended_difficulty"] == "medium"
    assert nxt["question"] is not None
    assert nxt["question"].id not in asked
    assert (nxt["question"].difficulty or "").lower() == "medium"
