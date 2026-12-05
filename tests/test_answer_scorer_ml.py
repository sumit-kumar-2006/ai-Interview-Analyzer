import json
import os
import pandas as pd

from backend.app.evaluator import AnswerEvaluator


def test_sentence_transformer_eval_artifacts_and_disjoint_splits():
    # Verify question-level split disjointness in clean_technical_dataset.csv
    df = pd.read_csv("ml/ml_pipeline/clean_technical_dataset.csv")
    tr = set(df[df["split"] == "train"]["question_id"].astype(str))
    va = set(df[df["split"] == "val"]["question_id"].astype(str))
    te = set(df[df["split"] == "test"]["question_id"].astype(str))
    assert not (tr & va) and not (tr & te) and not (va & te)

    # Single best difficulty classifier only
    assert os.path.exists("models/difficulty_classifier.joblib")
    assert not os.path.exists("models/answer_scorer.joblib")
    assert not os.path.exists("models/domain_category_classifier.joblib")


def test_sentence_transformer_evaluator_edge_cases_and_bands():
    ev = AnswerEvaluator()
    q = "What is a RESTful API and how does it use HTTP methods?"
    ref = (
        "A RESTful API is an architectural style for stateless web services that represent "
        "resources via URIs and manipulate them using standard HTTP methods like GET, POST, PUT, and DELETE."
    )

    # 1. Perfect answer -> Full (>= 85)
    res_ideal = ev.evaluate(question=q, candidate_answer=ref, reference_answer=ref, question_category="technical")
    assert res_ideal["final_score"] >= 85.0
    assert res_ideal["score_type"] == "sentence_transformer"
    assert res_ideal["grade"] == "Full"
    assert res_ideal["cosine_similarity"] >= 0.85

    # 2. Partial answer -> Partial (between 40 and 85)
    partial_ans = (
        "A RESTful API uses stateless HTTP requests to access and update web resources identified by URLs "
        "using GET and POST."
    )
    res_partial = ev.evaluate(question=q, candidate_answer=partial_ans, reference_answer=ref, question_category="technical")
    assert 40.0 <= res_partial["final_score"] <= 90.0
    assert res_partial["what_was_good"]
    assert res_partial["improvement_tips"]

    # 3. Empty answer -> 0
    res_empty = ev.evaluate(question=q, candidate_answer="", reference_answer=ref, question_category="technical")
    assert res_empty["final_score"] == 0.0

    # 4. Very short (< 5 words) -> <= 10
    res_short = ev.evaluate(question=q, candidate_answer="HTTP GET POST", reference_answer=ref, question_category="technical")
    assert res_short["final_score"] <= 10.0

    # 5. Copied question -> <= 10
    res_copy = ev.evaluate(question=q, candidate_answer=q, reference_answer=ref, question_category="technical")
    assert res_copy["final_score"] <= 10.0

    # 6. Off-topic / wrong answer -> low score
    res_random = ev.evaluate(
        question=q,
        candidate_answer="my name is xyz i like cricket and pizza on sunny weekends",
        reference_answer=ref,
        question_category="technical",
    )
    assert res_random["final_score"] <= 20.0

    other_ref = (
        "Consistent hashing distributes keys across a virtual hash ring so adding or removing "
        "a cache node only remaps a small fraction of keys instead of rehashing everything."
    )
    res_wrong_topic = ev.evaluate(question=q, candidate_answer=other_ref, reference_answer=ref, question_category="technical")
    assert res_wrong_topic["final_score"] <= 35.0
