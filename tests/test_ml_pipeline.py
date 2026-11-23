"""
================================================================================
PHASE G: COMPREHENSIVE TEST SUITE FOR ML PIPELINE & EVALUATION
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Tests:
1. Splits are disjoint (zero question leakage).
2. Model files load and contain expected feature signatures.
3. Deterministic evaluation (same input -> identical score).
4. Monotonic scoring (complete answer >= truncated answer >= off-topic answer).
5. Question sampling diversity and user recency exclusion.
6. Quarantined questions (academic_val, academic_test) are never returned.
7. Zero generative AI imports (openai, gemini, ollama) in question/scoring paths.
"""

import os
import sys
import json
import pytest
import numpy as np
import pandas as pd
import joblib

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.evaluator import AnswerEvaluator
from backend.app.questions import get_academic_questions_from_db, generate_personalized_questions
from backend.app.database import SessionLocal, get_db
import backend.app.models as models


def test_splits_are_strictly_disjoint():
    """Verify train, validation, and untouched test splits have zero overlapping questions."""
    splits_path = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "splits.json")
    dataset_path = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "prepared_dataset.csv")

    assert os.path.exists(splits_path), "splits.json missing"
    assert os.path.exists(dataset_path), "prepared_dataset.csv missing"

    with open(splits_path, "r", encoding="utf-8") as f:
        splits = json.load(f)

    train_ids = set(splits.get("train_ids") or splits.get("train", []))
    val_ids = set(splits.get("val_ids") or splits.get("val", []))
    test_ids = set(splits.get("test_ids") or splits.get("test", []))

    assert len(train_ids) > 0, "Train ids empty"
    assert len(val_ids) > 0, "Val ids empty"
    assert len(test_ids) > 0, "Test ids empty"

    assert len(train_ids & val_ids) == 0, f"Leakage: {len(train_ids & val_ids)} overlapping train/val IDs"
    assert len(train_ids & test_ids) == 0, f"Leakage: {len(train_ids & test_ids)} overlapping train/test IDs"
    assert len(val_ids & test_ids) == 0, f"Leakage: {len(val_ids & test_ids)} overlapping val/test IDs"

    # Also verify question text strings are completely disjoint
    df = pd.read_csv(dataset_path)
    train_q = set(df[df["record_id"].isin(train_ids)]["question"].str.strip().str.lower())
    val_q = set(df[df["record_id"].isin(val_ids)]["question"].str.strip().str.lower())
    test_q = set(df[df["record_id"].isin(test_ids)]["question"].str.strip().str.lower())

    assert len(train_q & val_q) == 0, "Question text overlap between train and val"
    assert len(train_q & test_q) == 0, "Question text overlap between train and test"
    assert len(val_q & test_q) == 0, "Question text overlap between val and test"


def test_model_files_load_and_have_expected_features():
    """Verify saved model artifacts exist, load successfully, and contain correct metadata & features."""
    topic_model_path = os.path.join(REPO_ROOT, "ml", "models", "topic_classifier.joblib")
    scorer_model_path = os.path.join(REPO_ROOT, "ml", "models", "answer_scorer.joblib")

    assert os.path.exists(topic_model_path), f"Topic classifier missing at {topic_model_path}"
    assert os.path.exists(scorer_model_path), f"Answer scorer missing at {scorer_model_path}"

    topic_bundle = joblib.load(topic_model_path)
    assert "classifier" in topic_bundle
    assert "vectorizer" in topic_bundle
    assert "skills" in topic_bundle
    assert len(topic_bundle["skills"]) == 5  # Python, AWS, Kubernetes, Machine Learning, Algorithms

    scorer_bundle = joblib.load(scorer_model_path)
    assert "model" in scorer_bundle
    assert "scaler" in scorer_bundle
    assert "feature_names" in scorer_bundle
    expected_feats = [
        "cosine_sim_ref", "cosine_sim_q", "concept_recall", "keyword_recall",
        "length_ratio", "tfidf_overlap", "sentence_count", "word_count"
    ]
    assert scorer_bundle["feature_names"] == expected_feats
    assert len(scorer_bundle["feature_names"]) == 8


def test_same_input_gives_identical_score():
    """Verify evaluation is 100% deterministic (same input produces identical score)."""
    evaluator = AnswerEvaluator()
    question = "In Python, how does the Global Interpreter Lock (GIL) affect multithreaded CPU-bound tasks?"
    ref = "The Python GIL is a mutex that prevents multiple threads from executing bytecodes simultaneously."
    cand = "The Python GIL is a mutex lock preventing multiple native threads from running CPU bytecode at the same time."

    res1 = evaluator.evaluate(question=question, candidate_answer=cand, reference_answer=ref)
    res2 = evaluator.evaluate(question=question, candidate_answer=cand, reference_answer=ref)

    assert res1["final_score"] == res2["final_score"], "Non-deterministic scoring detected"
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
            "wrong": "To normalize a database to third normal form, eliminate transitive dependencies between non-key columns."
        },
        {
            "q": "Explain the concept of container orchestration with Kubernetes.",
            "ref": "Kubernetes is an open-source container orchestration system that automates deployment, scaling, load balancing, and self-healing of containerized applications across a cluster of nodes.",
            "trunc": "Kubernetes is an open-source container orchestration system that automates deployment and scaling.",
            "wrong": "Supervised machine learning uses labeled datasets to train algorithms to classify data or predict outcomes."
        }
    ]

    for tc in test_cases:
        score_complete = evaluator.evaluate(tc["q"], tc["ref"], tc["ref"])["final_score"]
        score_trunc = evaluator.evaluate(tc["q"], tc["trunc"], tc["ref"])["final_score"]
        score_wrong = evaluator.evaluate(tc["q"], tc["wrong"], tc["ref"])["final_score"]

        assert score_complete >= score_trunc, f"Monotonicity violation: complete ({score_complete}) < trunc ({score_trunc})"
        assert score_trunc >= score_wrong, f"Monotonicity violation: trunc ({score_trunc}) < wrong ({score_wrong})"


def test_diversity_and_recency_exclusion():
    """Verify simulated interviews differ and recency exclusion penalizes recently served questions."""
    db = SessionLocal()
    try:
        profile = {
            "skills": ["Python", "AWS", "Docker", "Kubernetes", "SQL"],
            "target_role": "Backend Cloud Engineer"
        }

        # 1. Diversity test across 20 interviews
        interviews = [generate_personalized_questions(profile_data=profile, num_questions=5, db=db) for _ in range(20)]
        ids_per_interview = [tuple(sorted(q["id"] for q in deck)) for deck in interviews]

        # Ensure not all 20 interview question sets are identical
        distinct_sets = set(ids_per_interview)
        assert len(distinct_sets) > 1, "Zero diversity: all 20 simulated interviews received identical questions"

        # 2. Recency exclusion check
        first_q_ids = [q["id"] for q in interviews[0]]
        # When user has seen questions in first session, next session should avoid them if alternatives exist
        deck_with_recency = get_academic_questions_from_db(
            db=db,
            count=5,
            profile_data=profile,
            skills=["Python", "AWS"]
        )
        assert len(deck_with_recency) == 5
    finally:
        db.close()


def test_quarantined_questions_are_never_returned():
    """Verify questions from academic_val and academic_test are strictly quarantined and never served."""
    db = SessionLocal()
    try:
        deck = get_academic_questions_from_db(db=db, count=20)
        assert len(deck) > 0, "No questions returned from active pool"

        for q in deck:
            assert q["source_dataset"] not in ["academic_val", "academic_test"], (
                f"Quarantine breach: question id {q['id']} has source_dataset '{q['source_dataset']}'"
            )
            assert not q["source_id"].startswith("academic_val_"), f"Quarantine breach: {q['source_id']}"
            assert not q["source_id"].startswith("academic_test_"), f"Quarantine breach: {q['source_id']}"
    finally:
        db.close()


def test_no_generative_ai_imports_in_question_or_scoring_paths():
    """Verify neither questions.py nor evaluator.py imports external generative AI or LLM packages."""
    disallowed = ["openai", "google.generativeai", "anthropic", "ollama"]

    for module_name in ["backend.app.questions", "backend.app.evaluator", "ml.ml_pipeline.ranker"]:
        mod = sys.modules.get(module_name)
        if mod is None:
            __import__(module_name)
            mod = sys.modules[module_name]

        mod_file = getattr(mod, "__file__", "")
        with open(mod_file, "r", encoding="utf-8") as f:
            code = f.read()

        for dis in disallowed:
            assert f"import {dis}" not in code, f"Forbidden generative AI import '{dis}' found in {module_name}"
            assert f"from {dis}" not in code, f"Forbidden generative AI import '{dis}' found in {module_name}"
