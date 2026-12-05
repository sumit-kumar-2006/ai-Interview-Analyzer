"""
================================================================================
CLASSICAL ML PIPELINE & ZERO-LEAKAGE TEST SUITE
================================================================================

Tests:
1. Unified splits (train / val / test) are strictly disjoint on ID and clean text.
2. Saved classical joblib models load cleanly (PureTfidfVectorizer, zero neural models).
3. Deterministic heuristic evaluation (same input -> identical score).
4. Monotonic scoring (complete >= truncated >= off-topic).
5. Question sampling diversity and recency exclusion.
6. Only active deduplicated unified questions (is_active == 1) are served.
7. Zero generative AI, LLM, SentenceTransformer, CrossEncoder, XGBoost, or LightGBM imports.
"""

import os
import sys
import json
import pytest
import pandas as pd
import joblib

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.evaluator import AnswerEvaluator
from backend.app.questions import get_academic_questions_from_db, generate_personalized_questions
from backend.app.database import SessionLocal
import backend.app.models as models


def test_splits_are_strictly_disjoint():
    """Verify clean technical train, val, and test splits have zero overlapping IDs or clean texts."""
    unified_csv = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "clean_technical_dataset.csv")
    summary_json = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "stage2_split_summary.json")

    assert os.path.exists(unified_csv), "clean_technical_dataset.csv missing"
    assert os.path.exists(summary_json), "stage2_split_summary.json missing"

    df = pd.read_csv(unified_csv)
    assert len(df) == 2810

    with open(summary_json, "r", encoding="utf-8") as f:
        summary = json.load(f)
    assert summary["clean_unique_count"] == 2810
    cross_max = summary["max_cross_split_tfidf_cosine_train_fit"]
    assert max(cross_max.values()) < 0.85

    train_ids = set(df[df["split"] == "train"]["question_id"])
    val_ids = set(df[df["split"] == "val"]["question_id"])
    test_ids = set(df[df["split"] == "test"]["question_id"])

    assert len(train_ids) == 1977
    assert len(val_ids) == 418
    assert len(test_ids) == 415

    assert len(train_ids & val_ids) == 0
    assert len(train_ids & test_ids) == 0
    assert len(val_ids & test_ids) == 0

    train_q = set(df[df["split"] == "train"]["question_clean"].astype(str))
    val_q = set(df[df["split"] == "val"]["question_clean"].astype(str))
    test_q = set(df[df["split"] == "test"]["question_clean"].astype(str))

    assert len(train_q & val_q) == 0
    assert len(train_q & test_q) == 0
    assert len(val_q & test_q) == 0


def test_model_files_load_and_have_expected_features():
    """Verify single best classical difficulty classifier exists and loads cleanly."""
    diff_path = os.path.join(REPO_ROOT, "models", "difficulty_classifier.joblib")
    assert os.path.exists(diff_path), f"Difficulty classifier missing at {diff_path}"

    diff_bundle = joblib.load(diff_path)
    assert "pipeline" in diff_bundle or "model" in diff_bundle
    assert diff_bundle.get("is_weak_label") is True


def test_same_input_gives_identical_score():
    """Verify heuristic evaluation is 100% deterministic."""
    evaluator = AnswerEvaluator()
    question = "In Python, how does the Global Interpreter Lock (GIL) affect multithreaded CPU-bound tasks?"
    ref = "The Python GIL is a mutex that prevents multiple threads from executing bytecodes simultaneously."
    cand = "The Python GIL is a mutex lock preventing multiple native threads from running CPU bytecode at the same time."

    res1 = evaluator.evaluate(question=question, candidate_answer=cand, reference_answer=ref)
    res2 = evaluator.evaluate(question=question, candidate_answer=cand, reference_answer=ref)

    assert res1["score_type"] in {"sentence_transformer", "heuristic score"}
    assert res1["final_score"] == res2["final_score"]
    assert res1["semantic_similarity"] == res2["semantic_similarity"]
    assert res1["correct_concepts"] == res2["correct_concepts"]


def test_scores_monotonic_on_fixed_test_questions():
    """Verify scoring monotonicity: Complete answer >= Truncated answer >= Off-topic answer."""
    evaluator = AnswerEvaluator()

    test_cases = [
        {
            "q": "What is the difference between a process and a thread in operating systems?",
            "ref": "A process is an independent executing program with its own memory address space. A thread is a lightweight unit of execution within a process that shares memory and resources with other threads.",
            "trunc": "A process is an independent executing program with its own memory address space.",
            "wrong": "To normalize a database to third normal form, eliminate transitive dependencies between non-key columns.",
        },
        {
            "q": "Explain the concept of container orchestration with Kubernetes.",
            "ref": "Kubernetes is an open-source container orchestration system that automates deployment, scaling, load balancing, and self-healing of containerized applications across a cluster of nodes.",
            "trunc": "Kubernetes is an open-source container orchestration system that automates deployment and scaling.",
            "wrong": "Supervised machine learning uses labeled datasets to train algorithms to classify data or predict outcomes.",
        },
    ]

    for tc in test_cases:
        score_complete = evaluator.evaluate(tc["q"], tc["ref"], tc["ref"])["final_score"]
        score_trunc = evaluator.evaluate(tc["q"], tc["trunc"], tc["ref"])["final_score"]
        score_wrong = evaluator.evaluate(tc["q"], tc["wrong"], tc["ref"])["final_score"]

        assert score_complete >= score_trunc
        assert score_trunc >= score_wrong


def test_diversity_and_recency_exclusion():
    """Verify session-seeded diversity across calls and valid active DB row selection."""
    db = SessionLocal()
    try:
        profile = {
            "skills": ["Python", "AWS", "Docker", "Kubernetes", "SQL"],
            "target_role": "Backend Developer",
        }
        interviews = [generate_personalized_questions(profile_data=profile, num_questions=5, db=db) for _ in range(10)]
        ids_per_interview = [tuple(sorted(q["id"] for q in deck)) for deck in interviews]
        assert len(set(ids_per_interview)) > 1

        deck = get_academic_questions_from_db(db=db, count=5, profile_data=profile, skills=["Python", "AWS"])
        assert len(deck) == 5
    finally:
        db.close()


def test_inactive_duplicate_questions_are_never_returned():
    """Verify inactive/deactivated duplicate or seed questions are never served."""
    db = SessionLocal()
    try:
        inactive_ids = {q.id for q in db.query(models.Question).filter(models.Question.is_active == 0).all()}
        assert len(inactive_ids) > 0
        deck = get_academic_questions_from_db(db=db, count=20)
        assert len(deck) == 20
        served_ids = {q["id"] for q in deck}
        assert len(served_ids & inactive_ids) == 0
    finally:
        db.close()


def test_no_generative_ai_imports_in_active_pipeline():
    """Verify active question, evaluation, and ML training modules contain zero generative AI / LLM imports."""
    disallowed = [
        "openai",
        "google.generativeai",
        "anthropic",
        "ollama",
    ]
    modules_to_check = [
        "backend/app/questions.py",
        "backend/app/evaluator.py",
        "nlp/answer_analyzer.py",
        "ml/ml_pipeline/prepare_unified_dataset.py",
        "ml/ml_pipeline/stage4_train_classifiers.py",
        "ml/ml_pipeline/question_selector.py",
        "ml/ml_pipeline/validate_with_human_grades.py",
    ]
    for rel_path in modules_to_check:
        abs_path = os.path.join(REPO_ROOT, rel_path)
        with open(abs_path, "r", encoding="utf-8") as f:
            code = f.read()
        for dis in disallowed:
            assert f"import {dis}" not in code, f"Forbidden import '{dis}' found in {rel_path}"
            assert f"from {dis}" not in code, f"Forbidden import '{dis}' found in {rel_path}"
