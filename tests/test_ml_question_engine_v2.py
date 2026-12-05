import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.evaluator import AnswerEvaluator, analyze_star_structure
from ml.ml_pipeline.question_selector import (
    select_interview_questions,
    auto_label_question,
    compute_adaptive_difficulty,
    load_selection_config,
)

client = TestClient(app)


def _get_active_questions(db):
    return (
        db.query(models.Question)
        .filter(models.Question.is_active == 1)
        .all()
    )


def test_selection_config_and_difficulty_mix_tiers():
    cfg = load_selection_config()
    assert "difficulty_mix" in cfg
    assert cfg["interview_type_ratios"]["mixed"]["technical"] == pytest.approx(0.60, abs=0.05)

    db = SessionLocal()
    try:
        pool = _get_active_questions(db)
        assert len(pool) >= 1300

        entry_res = select_interview_questions(
            all_active_questions=pool,
            count=10,
            role="Backend Developer",
            skills=["Python", "SQL", "FastAPI"],
            experience_level="Entry Level",
            difficulty="Beginner",
            interview_type="Technical",
        )
        entry_qs = entry_res["questions"]
        assert len(entry_qs) == 10
        easy_count = sum(1 for q in entry_qs if (q.difficulty or "").lower() == "easy")
        assert easy_count >= 6, f"Expected >=6 Easy questions for Entry+Beginner, got {easy_count}"

        lead_res = select_interview_questions(
            all_active_questions=pool,
            count=10,
            role="Backend Developer",
            skills=["System Design", "Distributed Systems", "Kubernetes"],
            experience_level="Lead / Staff",
            difficulty="Hard",
            interview_type="Technical",
        )
        lead_qs = lead_res["questions"]
        assert len(lead_qs) == 10
        hard_count = sum(1 for q in lead_qs if (q.difficulty or "").lower() == "hard")
        assert hard_count >= 6, f"Expected >=6 Hard questions for Lead+Hard, got {hard_count}"

        # Pacing check: Easy before Medium before Hard
        order_map = {"easy": 0, "medium": 1, "hard": 2}
        ranks = [order_map.get((q.difficulty or "medium").lower(), 1) for q in entry_qs]
        assert ranks == sorted(ranks), f"Expected Easy->Medium->Hard order, got {ranks}"
    finally:
        db.close()


def test_interview_type_ratios_technical_behavioral_mixed():
    db = SessionLocal()
    try:
        pool = _get_active_questions(db)

        tech_qs = select_interview_questions(
            all_active_questions=pool, count=6, role="Software Engineer", interview_type="Technical"
        )["questions"]
        assert len(tech_qs) == 6
        assert all((getattr(q, "interview_type", "technical") or "technical").lower() == "technical" for q in tech_qs)

        # Under Technical-only config, Behavioral/Mixed default cleanly to technical
        fallback_qs = select_interview_questions(
            all_active_questions=pool, count=6, role="Software Engineer", interview_type="Mixed"
        )["questions"]
        assert len(fallback_qs) == 6
        assert all((getattr(q, "interview_type", "technical") or "technical").lower() == "technical" for q in fallback_qs)
    finally:
        db.close()


def test_mmr_diversity_non_repetition_and_exhausted_fallback():
    db = SessionLocal()
    try:
        pool = _get_active_questions(db)
        tech_pool = [q for q in pool if (getattr(q, "interview_type", "technical") or "technical").lower() == "technical"]
        assert len(tech_pool) >= 1584

        first_sel = select_interview_questions(
            all_active_questions=pool,
            count=5,
            role="Software Engineer",
            interview_type="Technical",
            user_history_last_asked={},
        )
        first_ids = {q.id for q in first_sel["questions"]}
        assert len(first_ids) == 5

        now = datetime.utcnow()
        history_map = {q.id: now - timedelta(minutes=(len(tech_pool) - idx)) for idx, q in enumerate(tech_pool[:-2])}
        sel_near_exhausted = select_interview_questions(
            all_active_questions=pool,
            count=5,
            role="Software Engineer",
            interview_type="Technical",
            user_history_last_asked=history_map,
        )
        assert sel_near_exhausted["exhausted_fallback_used"] is True
        selected_ids = [q.id for q in sel_near_exhausted["questions"]]
        assert len(selected_ids) == 5
        assert len(set(selected_ids)) == 5
    finally:
        db.close()


def test_adaptive_difficulty_progression_and_auto_labeling():
    assert compute_adaptive_difficulty([85.0, 82.0], "Easy")["recommended_difficulty"] == "medium"
    assert compute_adaptive_difficulty([80.0, 90.0], "Medium")["recommended_difficulty"] == "hard"
    assert compute_adaptive_difficulty([25.0, 35.0], "Hard")["recommended_difficulty"] == "medium"
    assert compute_adaptive_difficulty([55.0, 60.0], "Medium")["recommended_difficulty"] == "medium"

    tech_lbl = auto_label_question(
        "Design a distributed rate limiter across microservices using Redis Lua scripts and sliding windows.",
        "Use atomic Redis Lua operations or token buckets with consistent hashing..."
    )
    assert tech_lbl["is_weak_label"] is True
    assert tech_lbl["interview_type"] == "technical"
    assert tech_lbl["difficulty"] in ("Easy", "Medium", "Hard")


def test_behavioral_star_evaluator():
    star_text = (
        "In my previous role, our API latency spiked before launch. "
        "I was responsible for diagnosing and stabilizing the service. "
        "I profiled SQL queries, added composite indexes, and introduced Redis caching. "
        "As a result, p95 latency improved by 65% and we launched on time."
    )
    star_res = analyze_star_structure(star_text)
    assert star_res["star_score"] >= 75.0
    assert "Situation" in star_res["detected_components"]
    assert "Action" in star_res["detected_components"]
    assert "Result" in star_res["detected_components"]

    ev = AnswerEvaluator()
    out = ev.evaluate(
        question="Tell me about a time you diagnosed and resolved a critical production issue.",
        candidate_answer=star_text,
        reference_answer=(
            "Situation: Production latency degraded before a release. "
            "Task: Identify root cause and restore SLA. "
            "Action: Profiled slow queries and implemented database indexing and caching. "
            "Result: Reduced p95 latency by 65% with zero downtime."
        ),
        question_category="behavioral",
    )
    assert out["final_score"] >= 50.0
    assert out["star_analysis"] is not None
    assert len(out["what_was_good"]) > 0
    assert isinstance(out["improvement_tips"], list)


def test_api_generate_evaluate_result_and_ml_metrics():
    # 1. Generate personalized session
    gen_res = client.post("/api/interview/generate", json={
        "role": "Backend Developer",
        "skills": ["Python", "SQL", "FastAPI"],
        "experience_level": "Mid Level",
        "interview_type": "Mixed",
        "difficulty": "Medium",
        "count": 5,
    })
    assert gen_res.status_code == 200
    gen_data = gen_res.json()
    assert gen_data["status"] == "success"
    session_id = gen_data["session_id"]
    assert session_id
    qs = gen_data["questions"]
    assert len(qs) == 5

    # Ensure no answer leaks during generation
    for q in qs:
        assert "reference_answer" not in q
        assert "ideal_answer" not in q
        assert "evaluation_spec" not in q
        assert "rubric" not in q

    # 2. Evaluate first question via /api/interview/evaluate
    first_q = qs[0]
    eval_res = client.post("/api/interview/evaluate", json={
        "question_id": first_q["id"],
        "candidate_answer": (
            "In backend APIs and SQL systems, proper indexing, ACID transactions, separation of concerns, "
            "and input validation improve reliability, query latency, and security."
        ),
        "session_id": session_id,
        "recent_scores": [],
        "current_difficulty": first_q["difficulty"],
        "role": "Backend Developer",
        "interview_type": "Mixed",
        "include_next_question": True,
    })
    assert eval_res.status_code == 200
    ev_data = eval_res.json()
    assert ev_data["status"] == "success"
    assert isinstance(ev_data["score"], (int, float))
    assert "what_was_good" in ev_data
    assert "what_was_missing" in ev_data
    assert "ideal_answer" in ev_data and len(ev_data["ideal_answer"]) > 5
    assert "improvement_tips" in ev_data
    assert "adaptive_difficulty" in ev_data and "recommended_difficulty" in ev_data["adaptive_difficulty"]

    # 3. Session aggregated summary endpoint
    res_summary = client.get(f"/api/interview/result/{session_id}")
    assert res_summary.status_code == 200
    sum_data = res_summary.json()
    assert sum_data["status"] == "success"
    assert sum_data["session_id"] == session_id
    expected_q_count = 6 if ev_data.get("next_question") else 5
    assert len(sum_data["questions"]) == expected_q_count
    assert len(sum_data["per_skill_breakdown"]) >= 1

    # 4. Honest ML metrics endpoint
    metrics_res = client.get("/api/ml/metrics")
    assert metrics_res.status_code == 200
    m_data = metrics_res.json()
    assert m_data["status"] == "success"
    assert m_data["dataset_splits"]["clean_unique_count"] == 2810
    assert len(m_data["classifier_comparison"]["comparison_table"]) >= 2
    assert any("is_weak_label=True" in d for d in m_data["disclosures"])
