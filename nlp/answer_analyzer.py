"""
Pure Classical Answer Analyzer & Question-Bank TF-IDF Vectorizer.
Strictly Rule-2 compliant: ZERO LLMs, ZERO SentenceTransformers, ZERO neural models.
"""

import os
import re
import pandas as pd
from typing import List, Dict, Any, Set, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ml.ml_pipeline.text_utils import simple_stem, clean_ml_text

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UNIFIED_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "unified_dataset.csv")

STOP_WORDS: Set[str] = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can", "can't", "cannot", "could",
    "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down",
    "during", "each", "few", "for", "from", "further", "had", "hadn't", "has",
    "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her",
    "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's",
    "i", "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it",
    "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my",
    "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other",
    "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "shan't",
    "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
    "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
    "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
    "they've", "this", "those", "through", "to", "too", "under", "until", "up",
    "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were",
    "weren't", "what", "what's", "when", "when's", "where", "where's", "which",
    "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would",
    "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours",
    "yourself", "yourselves", "eg", "ie", "etc", "also", "using", "used", "use",
    "situation", "task", "action", "result", "previous", "job"
}

_BANK_TFIDF_VECTORIZER: Optional[TfidfVectorizer] = None


def get_question_bank_tfidf_vectorizer() -> TfidfVectorizer:
    """
    Returns a cached TfidfVectorizer fit strictly on the entire question bank corpus
    (`question + ideal_answer`), NEVER fit on a single candidate answer.
    """
    global _BANK_TFIDF_VECTORIZER
    if _BANK_TFIDF_VECTORIZER is not None:
        return _BANK_TFIDF_VECTORIZER

    docs: List[str] = []
    if os.path.exists(UNIFIED_CSV):
        try:
            df = pd.read_csv(UNIFIED_CSV)
            docs = [
                clean_ml_text(f"{q} {a}")
                for q, a in zip(df["question"].fillna(""), df["ideal_answer"].fillna(""))
                if str(q).strip() or str(a).strip()
            ]
        except Exception:
            docs = []

    if not docs:
        # Minimal fallback corpus if unified CSV unavailable
        docs = [
            "python database sql rest api cache index transaction security authentication",
            "javascript html css react component dom asynchronous promise event loop",
            "docker kubernetes ci cd cloud microservices scalability latency throughput",
        ]

    vec = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        strip_accents="unicode",
        lowercase=True,
        min_df=1,
    )
    vec.fit(docs)
    _BANK_TFIDF_VECTORIZER = vec
    return _BANK_TFIDF_VECTORIZER


def get_embedding_model():
    """Classical mode: neural embeddings are strictly disabled (always None)."""
    return None


def compute_tfidf_similarity(text_a: str, text_b: str) -> float:
    """Computes cosine similarity (0-100) using the question-bank-fit TF-IDF vectorizer."""
    clean_a = clean_ml_text(text_a or "")
    clean_b = clean_ml_text(text_b or "")
    if not clean_a or not clean_b:
        return 0.0
    vec = get_question_bank_tfidf_vectorizer()
    mats = vec.transform([clean_a, clean_b])
    sim = float(cosine_similarity(mats[0:1], mats[1:2])[0, 0])
    return round(max(0.0, min(100.0, sim * 100.0)), 2)


def normalize_word(word: str) -> str:
    """Deterministic suffix stemmer for classical keyword matching."""
    return simple_stem(word)


def extract_key_concepts(text: str) -> List[str]:
    """Extracts unique stemmed technical/domain terms ignoring stop words."""
    if not text or not text.strip():
        return []
    clean_text = re.sub(r"[^\w\s+#.-]", " ", text.lower())
    words = [w.strip(".,-:") for w in clean_text.split() if w.strip(".,-:")]

    concepts: List[str] = []
    seen: Set[str] = set()
    for w in words:
        if w in STOP_WORDS:
            continue
        norm_w = normalize_word(w)
        if len(norm_w) >= 3 and norm_w not in STOP_WORDS and norm_w not in seen:
            concepts.append(norm_w)
            seen.add(norm_w)
    return concepts


def analyze_answer(
    question: str,
    candidate_answer: str,
    reference_answer: str,
    model: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Classical TF-IDF + stemmed keyword + length analysis returning deterministic
    sub-scores and explanation cleanly without LLMs or neural embeddings.
    """
    _ = model
    cand_text = (candidate_answer or "").strip()
    ref_text = (reference_answer or "").strip()
    q_text = (question or "").strip()

    if not cand_text:
        return {
            "status": "no_answer",
            "relevance_score": 0.0,
            "semantic_similarity": 0.0,
            "concept_coverage": 0.0,
            "completeness": 0.0,
            "answer_length": {"char_count": 0, "word_count": 0},
            "key_concepts_matched": [],
            "key_concepts_missing": extract_key_concepts(ref_text),
            "strengths": [],
            "areas_for_improvement": ["No answer provided."],
            "ai_feedback": "No answer detected. Provide a substantive explanation to receive a heuristic score.",
        }

    cand_words = [w for w in cand_text.split() if w.strip()]
    word_count = len(cand_words)
    char_count = len(cand_text)

    tfidf_ref = compute_tfidf_similarity(cand_text, ref_text) if ref_text else 0.0
    tfidf_q = compute_tfidf_similarity(cand_text, q_text) if q_text else 0.0

    ref_concepts = extract_key_concepts(ref_text)
    cand_norm_words = {normalize_word(w) for w in re.findall(r"[a-zA-Z0-9+#.-]{2,}", cand_text.lower())}
    matched = [c for c in ref_concepts if c in cand_norm_words]
    missing = [c for c in ref_concepts if c not in cand_norm_words]
    cov = round((len(matched) / len(ref_concepts)) * 100.0, 2) if ref_concepts else 0.0

    ref_wc = max(1, len(ref_text.split()))
    comp = round(min(100.0, (word_count / ref_wc) * 100.0), 2)

    return {
        "status": "success",
        "score_type": "heuristic score",
        "relevance_score": tfidf_q,
        "semantic_similarity": tfidf_ref,
        "concept_coverage": cov,
        "completeness": comp,
        "answer_length": {"char_count": char_count, "word_count": word_count},
        "key_concepts_matched": matched,
        "key_concepts_missing": missing,
        "strengths": [f"Covered concept: {m}" for m in matched[:3]],
        "areas_for_improvement": [f"Missing expected keyword: {m}" for m in missing[:3]],
        "ai_feedback": (
            f"Heuristic score components: TF-IDF similarity {tfidf_ref:.1f}%, "
            f"keyword coverage {cov:.1f}% ({len(matched)}/{len(ref_concepts)})."
        ),
    }


class AnswerAnalyzer:
    """Classical wrapper around analyze_answer."""

    def __init__(self, embedding_model=None):
        _ = embedding_model

    def analyze(self, question: str, candidate_answer: str, reference_answer: str) -> Dict[str, Any]:
        return analyze_answer(question, candidate_answer, reference_answer)
