import pytest
from backend.app.evaluator import AnswerEvaluator


@pytest.fixture(scope="module")
def evaluator():
    # Classical evaluator: no SentenceTransformer / CrossEncoder / LLM
    return AnswerEvaluator()


def test_empty_or_whitespace_answer_returns_zero(evaluator):
    question = "Explain RESTful API idempotent methods."
    ref = "GET, PUT, and DELETE are idempotent because multiple identical requests produce the same server state."

    result = evaluator.evaluate(question, "   ", ref)
    assert result["score_type"] in {"sentence_transformer", "heuristic score"}
    assert result["final_score"] == 0.0
    assert result["relevance_score"] == 0.0
    assert result["strengths"] == []
    assert "No answer provided" in result["weaknesses"][0]


def test_very_short_under_five_words_scored_very_low(evaluator):
    question = "What is the Global Interpreter Lock (GIL) in Python?"
    ref = "The GIL is a mutex lock preventing multiple threads from executing Python bytecodes at once."
    result = evaluator.evaluate(question, "Mutex lock threads.", ref)
    assert result["score_type"] in {"sentence_transformer", "heuristic score"}
    assert result["final_score"] <= 20.0


def test_question_copy_and_repeated_word_spam_penalized(evaluator):
    question = "How does indexing improve query performance in relational databases?"
    ref = "B-tree indexes enable logarithmic lookups instead of full sequential table scans, reducing disk I/O."

    copy_res = evaluator.evaluate(question, question, ref)
    assert copy_res["final_score"] < 30.0

    spam_res = evaluator.evaluate(
        question,
        "index index index index index index index index index index",
        ref,
    )
    assert spam_res["final_score"] < 20.0


def test_unrelated_answer_receives_low_heuristic_score(evaluator):
    question = "How does indexing improve query performance in PostgreSQL?"
    ref = "Indexes provide B-tree data structures allowing O(log N) searches instead of sequential table scans."
    candidate = "I really enjoy baking sourdough bread on weekends because fermentation takes about twenty-four hours."

    result = evaluator.evaluate(question, candidate, ref)
    assert result["final_score"] <= 25.0


def test_monotonic_quality_strong_vs_partial_vs_wrong(evaluator):
    question = "What is database normalization and why is Third Normal Form (3NF) important?"
    ref = (
        "Normalization organizes tables to reduce data redundancy. "
        "Third Normal Form requires 2NF and eliminates transitive dependencies so non-key columns depend solely on the primary key."
    )
    strong = (
        "Database normalization reduces data redundancy across tables. "
        "Third Normal Form builds on 2NF and eliminates transitive dependencies so every non-key attribute depends only on the primary key."
    )
    partial = "Database normalization reduces duplication across relational tables."
    wrong = "A compiler converts high-level syntax trees into assembly instructions before linking."

    s_strong = evaluator.evaluate(question, strong, ref)
    s_partial = evaluator.evaluate(question, partial, ref)
    s_wrong = evaluator.evaluate(question, wrong, ref)

    assert s_strong["final_score"] >= 75.0
    assert s_strong["final_score"] > s_partial["final_score"] > s_wrong["final_score"]
    assert isinstance(s_strong["matched_keywords"], list) and len(s_strong["matched_keywords"]) >= 3
    assert isinstance(s_partial["missing_keywords"], list) and len(s_partial["missing_keywords"]) >= 1


def test_rule_based_contradiction_and_negation_flip_penalized(evaluator):
    question = "What is the difference between list comprehensions and generators in Python?"
    ref = "List comprehensions compute values eagerly in memory, whereas generators compute values lazily on demand."
    contradictory = "List comprehensions are lazy while generators are eager and compute everything upfront."

    res_flip = evaluator.evaluate(question, contradictory, ref)
    assert res_flip["has_contradiction"] is True
    assert len(res_flip["contradictions_detected"]) > 0
    assert res_flip["final_score"] < 40.0

    accurate = (
        "List comprehensions compute values eagerly in memory upfront, whereas generators evaluate "
        "values lazily on demand one item at a time."
    )
    res_ok = evaluator.evaluate(question, accurate, ref)
    assert res_ok["has_contradiction"] is False
    assert res_ok["final_score"] >= 70.0


def test_classical_negation_inversion_caught(evaluator):
    question = "Are Python strings mutable or immutable?"
    ref = "Strings in Python are immutable and cannot be modified in place."
    candidate = "Strings in Python are mutable and you are able to modify strings directly in memory."

    result = evaluator.evaluate(question, candidate, ref)
    assert result["has_contradiction"] is True
    assert result["final_score"] < 40.0


def test_exact_comparative_reference_no_false_contradiction(evaluator):
    question = "What is the difference between list comprehensions and generators in Python?"
    ref = "List comprehensions evaluate eagerly and store all elements in memory, whereas generators use yield to compute values lazily on demand with constant memory."
    result = evaluator.evaluate(question, ref, ref)
    assert result["has_contradiction"] is False
    assert result["final_score"] == 100.0
