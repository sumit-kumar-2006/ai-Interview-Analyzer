"""
================================================================================
PHASE D: MODEL 3 - DATASET-TRAINED ANSWER SCORER & EVALUATION
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Strictly adheres to ML constraints:
1. Hard Rule 1: No generative AI. All training examples derived directly from dataset rows.
2. Hard Rule 4: No target leakage (zero reliance on synthetic target_score/target_label formula).
3. Hard Rule 3: Measured metrics only with sample size n and 95% bootstrap CI next to baselines.
4. Hard Rule 2: Allowed models: scikit-learn models, frozen SentenceTransformer embeddings.
5. Preserves untouched test split (academic_val + academic_test).
"""

import os
import sys
import re
import json
import math
import random
import hashlib
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    confusion_matrix,
    roc_auc_score
)
from sklearn.model_selection import GroupKFold
import joblib

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from nlp.answer_analyzer import get_embedding_model, extract_key_concepts

MODELS_DIR = os.path.join(REPO_ROOT, "ml", "models")
EVAL_DIR = os.path.join(REPO_ROOT, "ml", "evaluation")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(EVAL_DIR, exist_ok=True)

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "because", "as", "what",
    "which", "this", "that", "these", "those", "then", "just", "so", "than",
    "such", "both", "through", "about", "for", "is", "of", "while", "during",
    "to", "from", "in", "out", "on", "off", "over", "under", "again", "further",
    "then", "once", "here", "there", "when", "where", "why", "how", "all", "any",
    "both", "each", "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "own", "same", "so", "than", "too", "very", "can", "will",
    "just", "don", "should", "now"
}


def bootstrap_ci(
    metric_fn,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    n_resamples: int = 1000,
    ci: float = 0.95,
    seed: int = 42
) -> Tuple[float, float, float]:
    """Computes point estimate and empirical bootstrap confidence interval."""
    val = float(metric_fn(y_true, y_pred))
    n = len(y_true)
    if n < 5:
        return val, val, val
    rng = np.random.RandomState(seed)
    boot_vals = []
    for _ in range(n_resamples):
        idxs = rng.choice(n, size=n, replace=True)
        try:
            boot_vals.append(metric_fn(y_true[idxs], y_pred[idxs]))
        except Exception:
            continue
    if not boot_vals:
        return val, val, val
    low = float(np.percentile(boot_vals, (1.0 - ci) / 2.0 * 100))
    high = float(np.percentile(boot_vals, (1.0 + ci) / 2.0 * 100))
    return round(val, 4), round(low, 4), round(high, 4)


def synthesize_dataset_examples(
    df_questions: pd.DataFrame,
    truncation_range: Tuple[float, float] = (0.35, 0.60),
    seed: int = 42
) -> List[Dict[str, Any]]:
    """
    Synthesizes dataset-derived training examples ONLY from dataset rows:
    - Grade 2 (complete): The true reference answer
    - Grade 1 (incomplete): The true answer truncated to its first 35-60% of words
    - Grade 0 (wrong): Answers belonging to DIFFERENT questions
      (hard negatives from same skill, easy negatives from other skills)
    """
    rng = random.Random(seed)
    records = df_questions.to_dict("records")
    examples = []

    # Map skill -> list of records
    by_skill: Dict[str, List[Dict[str, Any]]] = {}
    for r in records:
        s = str(r.get("primary_skill") or "General").lower()
        by_skill.setdefault(s, []).append(r)

    all_records = list(records)

    for i, r in enumerate(records):
        q_id = r["record_id"]
        q_text = str(r.get("question") or r.get("question_text", "")).strip()
        ref_text = str(r.get("answer") or r.get("reference_answer", "")).strip()
        skill = str(r.get("primary_skill") or "General").lower()
        ref_words = ref_text.split()

        # Grade 2: Complete reference answer
        examples.append({
            "question_id": q_id,
            "question_text": q_text,
            "reference_answer": ref_text,
            "candidate_answer": ref_text,
            "grade": 2,
            "example_type": "complete"
        })

        # Grade 1: Incomplete answer (truncated to 35-60% of words)
        t_rate = rng.uniform(truncation_range[0], truncation_range[1])
        cutoff = max(3, int(len(ref_words) * t_rate))
        trunc_text = " ".join(ref_words[:cutoff])
        examples.append({
            "question_id": q_id,
            "question_text": q_text,
            "reference_answer": ref_text,
            "candidate_answer": trunc_text,
            "grade": 1,
            "example_type": "incomplete"
        })

        # Grade 0 (Hard Negative): Different question with same skill
        same_skill_candidates = [other for other in by_skill.get(skill, []) if other["record_id"] != q_id]
        if same_skill_candidates:
            hard_neg = rng.choice(same_skill_candidates)
            examples.append({
                "question_id": q_id,
                "question_text": q_text,
                "reference_answer": ref_text,
                "candidate_answer": str(hard_neg.get("answer") or hard_neg.get("reference_answer", "")).strip(),
                "grade": 0,
                "example_type": "wrong_hard"
            })
        else:
            diff_candidates = [other for other in all_records if other["record_id"] != q_id]
            fallback_neg = rng.choice(diff_candidates)
            examples.append({
                "question_id": q_id,
                "question_text": q_text,
                "reference_answer": ref_text,
                "candidate_answer": str(fallback_neg.get("answer") or fallback_neg.get("reference_answer", "")).strip(),
                "grade": 0,
                "example_type": "wrong_hard_fallback"
            })

        # Grade 0 (Easy Negative): Different question with different skill
        other_skill_candidates = [other for other in all_records if str(other.get("primary_skill") or "").lower() != skill and other["record_id"] != q_id]
        if other_skill_candidates:
            easy_neg = rng.choice(other_skill_candidates)
            examples.append({
                "question_id": q_id,
                "question_text": q_text,
                "reference_answer": ref_text,
                "candidate_answer": str(easy_neg.get("answer") or easy_neg.get("reference_answer", "")).strip(),
                "grade": 0,
                "example_type": "wrong_easy"
            })

    return examples


def extract_features(
    examples: List[Dict[str, Any]],
    embedder,
    tfidf_vectorizer: Optional[TfidfVectorizer] = None,
    fit_tfidf: bool = False
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[str], TfidfVectorizer]:
    """
    Computes non-leaked, multi-criteria linguistic & semantic features:
    1. Cosine similarity to reference answer (SentenceTransformer)
    2. Concept recall against reference key concepts
    3. Keyword recall against reference content words
    4. Answer length ratio to reference
    5. Question-answer semantic similarity
    6. TF-IDF cosine overlap with reference
    7. Candidate sentence count
    8. Candidate word count
    """
    feature_names = [
        "cosine_sim_ref",
        "cosine_sim_q",
        "concept_recall",
        "keyword_recall",
        "length_ratio",
        "tfidf_overlap",
        "sentence_count",
        "word_count"
    ]

    q_texts = [e["question_text"] for e in examples]
    ref_texts = [e["reference_answer"] for e in examples]
    cand_texts = [e["candidate_answer"] for e in examples]
    grades = np.array([e["grade"] for e in examples], dtype=int)
    q_ids = np.array([e["question_id"] for e in examples])

    print(f"Encoding {len(examples)} candidate answers with SentenceTransformer...")
    cand_embs = embedder.encode(cand_texts, batch_size=128, show_progress_bar=True, normalize_embeddings=True)
    
    print(f"Encoding {len(examples)} reference answers...")
    ref_embs = embedder.encode(ref_texts, batch_size=128, show_progress_bar=False, normalize_embeddings=True)
    
    print(f"Encoding {len(examples)} questions...")
    q_embs = embedder.encode(q_texts, batch_size=128, show_progress_bar=False, normalize_embeddings=True)

    # 1. Cosine similarities
    sim_ref = np.sum(cand_embs * ref_embs, axis=1)
    sim_ref = np.clip(sim_ref, 0.0, 1.0)

    sim_q = np.sum(cand_embs * q_embs, axis=1)
    sim_q = np.clip(sim_q, 0.0, 1.0)

    # TF-IDF Overlap
    if fit_tfidf or tfidf_vectorizer is None:
        tfidf_vectorizer = TfidfVectorizer(max_features=5000, stop_words="english", ngram_range=(1, 2))
        corpus = ref_texts + q_texts + cand_texts
        tfidf_vectorizer.fit(corpus)

    cand_tfidf = tfidf_vectorizer.transform(cand_texts)
    ref_tfidf = tfidf_vectorizer.transform(ref_texts)
    tfidf_sims = np.asarray(cand_tfidf.multiply(ref_tfidf).sum(axis=1)).ravel()

    # Feature matrix assembly
    X = np.zeros((len(examples), len(feature_names)), dtype=np.float32)

    for i in range(len(examples)):
        cand_t = cand_texts[i].lower()
        ref_t = ref_texts[i].lower()

        cand_words = [w for w in re.findall(r'\b[a-zA-Z0-9_\-\+]{2,}\b', cand_t)]
        ref_words = [w for w in re.findall(r'\b[a-zA-Z0-9_\-\+]{2,}\b', ref_t)]
        cand_word_set = set(cand_words)

        # Concept recall
        ref_concepts = extract_key_concepts(ref_texts[i])
        if ref_concepts:
            c_hits = sum(1 for c in ref_concepts if c.lower() in cand_t)
            c_recall = c_hits / len(ref_concepts)
        else:
            c_recall = 0.5

        # Keyword recall (content words > 3 chars not in stopwords)
        content_ref_words = set(w for w in ref_words if len(w) > 3 and w not in STOP_WORDS)
        if content_ref_words:
            k_hits = sum(1 for kw in content_ref_words if kw in cand_word_set)
            k_recall = k_hits / len(content_ref_words)
        else:
            k_recall = 0.5

        # Length ratio
        l_ratio = min(len(cand_words) / max(1, len(ref_words)), 2.0)

        # Sentence count
        s_count = max(1, len([s for s in re.split(r'[.!?]+', cand_texts[i]) if s.strip()]))

        X[i, 0] = sim_ref[i]
        X[i, 1] = sim_q[i]
        X[i, 2] = c_recall
        X[i, 3] = k_recall
        X[i, 4] = l_ratio
        X[i, 5] = tfidf_sims[i]
        X[i, 6] = float(s_count)
        X[i, 7] = float(len(cand_words))

    return X, grades, q_ids, feature_names, tfidf_vectorizer


def evaluate_model_comprehensive(
    model,
    scaler,
    X_test: np.ndarray,
    y_test: np.ndarray,
    feature_names: List[str]
) -> Dict[str, Any]:
    """
    Evaluates answer scoring model on test set:
    - Accuracy with 95% bootstrap CI
    - Macro F1 with 95% bootstrap CI
    - Per-class precision, recall, F1
    - Confusion matrix (3x3)
    - Spearman correlation between expected grade and true grade
    - ROC-AUC for binary wrong vs not-wrong
    - Cosine-similarity-only baseline
    - Random baseline
    """
    X_scaled = scaler.transform(X_test)
    y_pred = model.predict(X_scaled)
    probs = model.predict_proba(X_scaled)  # shape (N, 3) for classes 0, 1, 2

    # Expected continuous grade: 0*p0 + 1*p1 + 2*p2
    expected_grades = probs[:, 0] * 0.0 + probs[:, 1] * 1.0 + probs[:, 2] * 2.0

    n = len(y_test)

    # 1. Accuracy
    acc_pt, acc_low, acc_high = bootstrap_ci(accuracy_score, y_test, y_pred)

    # 2. Macro F1
    f1_macro_pt, f1_macro_low, f1_macro_high = bootstrap_ci(
        lambda yt, yp: f1_score(yt, yp, average="macro", zero_division=0),
        y_test,
        y_pred
    )

    # 3. Per-class metrics
    prec_per_class = precision_score(y_test, y_pred, average=None, zero_division=0).tolist()
    rec_per_class = recall_score(y_test, y_pred, average=None, zero_division=0).tolist()
    f1_per_class = f1_score(y_test, y_pred, average=None, zero_division=0).tolist()

    # 4. Confusion matrix
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1, 2]).tolist()

    # 5. Spearman Rank Correlation
    sp_corr, sp_p = spearmanr(y_test, expected_grades)
    sp_pt, sp_low, sp_high = bootstrap_ci(
        lambda yt, yp: spearmanr(yt, yp)[0],
        y_test,
        expected_grades
    )

    # 6. ROC-AUC for wrong (class 0) vs not-wrong (classes 1 or 2)
    y_binary = (y_test > 0).astype(int)
    prob_not_wrong = 1.0 - probs[:, 0]
    roc_pt, roc_low, roc_high = bootstrap_ci(
        roc_auc_score,
        y_binary,
        prob_not_wrong
    )

    # Baseline 1: Cosine similarity only
    # Thresholding cosine similarity to reference (feature index 0)
    cos_sims = X_test[:, 0]
    # Simple calibrated threshold: < 0.45 -> 0, 0.45 to 0.85 -> 1, >= 0.85 -> 2
    cos_preds = np.zeros(n, dtype=int)
    cos_preds[cos_sims >= 0.45] = 1
    cos_preds[cos_sims >= 0.85] = 2

    cos_acc_pt, cos_acc_low, cos_acc_high = bootstrap_ci(accuracy_score, y_test, cos_preds)
    cos_f1_pt, cos_f1_low, cos_f1_high = bootstrap_ci(
        lambda yt, yp: f1_score(yt, yp, average="macro", zero_division=0),
        y_test,
        cos_preds
    )

    # Baseline 2: Stratified Random Baseline
    rng = np.random.RandomState(42)
    class_priors = [float(np.mean(y_test == c)) for c in [0, 1, 2]]
    rand_preds = rng.choice([0, 1, 2], size=n, p=class_priors)
    rand_acc_pt, rand_acc_low, rand_acc_high = bootstrap_ci(accuracy_score, y_test, rand_preds)
    rand_f1_pt, rand_f1_low, rand_f1_high = bootstrap_ci(
        lambda yt, yp: f1_score(yt, yp, average="macro", zero_division=0),
        y_test,
        rand_preds
    )

    return {
        "n_samples": n,
        "accuracy": {"point": acc_pt, "ci_95": [acc_low, acc_high]},
        "macro_f1": {"point": f1_macro_pt, "ci_95": [f1_macro_low, f1_macro_high]},
        "per_class": {
            "0_wrong": {"precision": round(prec_per_class[0], 4), "recall": round(rec_per_class[0], 4), "f1": round(f1_per_class[0], 4)},
            "1_incomplete": {"precision": round(prec_per_class[1], 4), "recall": round(rec_per_class[1], 4), "f1": round(f1_per_class[1], 4)},
            "2_complete": {"precision": round(prec_per_class[2], 4), "recall": round(rec_per_class[2], 4), "f1": round(f1_per_class[2], 4)}
        },
        "confusion_matrix": {
            "labels": ["0_wrong", "1_incomplete", "2_complete"],
            "matrix": cm
        },
        "spearman_correlation": {"point": round(float(sp_corr), 4), "ci_95": [sp_low, sp_high], "p_value": float(sp_p)},
        "roc_auc_wrong_vs_not_wrong": {"point": roc_pt, "ci_95": [roc_low, roc_high]},
        "baselines": {
            "cosine_similarity_only": {
                "accuracy": {"point": cos_acc_pt, "ci_95": [cos_acc_low, cos_acc_high]},
                "macro_f1": {"point": cos_f1_pt, "ci_95": [cos_f1_low, cos_f1_high]}
            },
            "random_prior": {
                "accuracy": {"point": rand_acc_pt, "ci_95": [rand_acc_low, rand_acc_high]},
                "macro_f1": {"point": rand_f1_pt, "ci_95": [rand_f1_low, rand_f1_high]}
            }
        }
    }


def main():
    print("=" * 80)
    print("PHASE D: TRAINING DATASET-POWERED ANSWER SCORING MODEL")
    print("=" * 80)

    # 1. Load prepared data & splits
    splits_path = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "splits.json")
    dataset_path = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "prepared_dataset.csv")

    with open(splits_path, "r", encoding="utf-8") as f:
        splits = json.load(f)

    df_all = pd.read_csv(dataset_path)
    train_ids = set(splits.get("train_ids") or splits.get("train", []))
    val_ids = set(splits.get("val_ids") or splits.get("val", []))
    test_ids = set(splits.get("test_ids") or splits.get("test", []))

    df_train = df_all[df_all["record_id"].isin(train_ids)].copy()
    df_val = df_all[df_all["record_id"].isin(val_ids)].copy()
    df_test = df_all[df_all["record_id"].isin(test_ids)].copy()

    print(f"Loaded questions: Train={len(df_train)}, Val={len(df_val)}, Test={len(df_test)}")

    # 2. Synthesize dataset-derived examples
    # Train examples (truncation 40-50% for generalization experiment)
    print("Generating dataset-derived training examples (Grades 0, 1, 2)...")
    train_examples = synthesize_dataset_examples(df_train, truncation_range=(0.40, 0.50), seed=42)
    val_examples = synthesize_dataset_examples(df_val, truncation_range=(0.40, 0.50), seed=101)
    test_examples = synthesize_dataset_examples(df_test, truncation_range=(0.35, 0.60), seed=202)

    print(f"Generated examples: Train={len(train_examples)}, Val={len(val_examples)}, Test={len(test_examples)}")

    # 3. Extract features
    embedder = get_embedding_model()
    X_train, y_train, q_train, feat_names, tfidf_vec = extract_features(
        train_examples, embedder, fit_tfidf=True
    )
    X_test, y_test, q_test, _, _ = extract_features(
        test_examples, embedder, tfidf_vectorizer=tfidf_vec, fit_tfidf=False
    )

    # 4. Feature Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)

    # 5. GroupKFold Cross-Validation on Train
    print("\nRunning 5-Fold GroupKFold CV on Training Set by Question...")
    gkf = GroupKFold(n_splits=5)
    cv_scores = []
    for fold, (train_idx, val_idx) in enumerate(gkf.split(X_train_scaled, y_train, groups=q_train)):
        clf_fold = GradientBoostingClassifier(
            n_estimators=100,
            max_depth=3,
            learning_rate=0.1,
            random_state=42 + fold
        )
        clf_fold.fit(X_train_scaled[train_idx], y_train[train_idx])
        fold_acc = accuracy_score(y_train[val_idx], clf_fold.predict(X_train_scaled[val_idx]))
        fold_f1 = f1_score(y_train[val_idx], clf_fold.predict(X_train_scaled[val_idx]), average="macro")
        cv_scores.append((fold_acc, fold_f1))
        print(f"  Fold {fold + 1}: Acc={fold_acc:.4f}, Macro-F1={fold_f1:.4f}")

    mean_cv_acc = np.mean([s[0] for s in cv_scores])
    mean_cv_f1 = np.mean([s[1] for s in cv_scores])
    print(f"Mean CV Accuracy: {mean_cv_acc:.4f}, Mean CV Macro-F1: {mean_cv_f1:.4f}")

    # 6. Fit Final Model on Full Training Split
    print("\nTraining final GradientBoostingClassifier on full train split...")
    final_model = GradientBoostingClassifier(
        n_estimators=120,
        max_depth=3,
        learning_rate=0.08,
        random_state=42
    )
    final_model.fit(X_train_scaled, y_train)

    # 7. Comprehensive Evaluation on Untouched Test Split
    print("\nEvaluating on untouched test split...")
    test_metrics = evaluate_model_comprehensive(final_model, scaler, X_test, y_test, feat_names)

    print("\n--- Test Split Evaluation Results ---")
    print(f"  Test Sample Size: n={test_metrics['n_samples']}")
    print(f"  Model Accuracy:   {test_metrics['accuracy']['point']:.4f} (95% CI: {test_metrics['accuracy']['ci_95']})")
    print(f"  Baseline Cosine:  {test_metrics['baselines']['cosine_similarity_only']['accuracy']['point']:.4f}")
    print(f"  Baseline Random:  {test_metrics['baselines']['random_prior']['accuracy']['point']:.4f}")
    print(f"  Model Macro F1:   {test_metrics['macro_f1']['point']:.4f} (95% CI: {test_metrics['macro_f1']['ci_95']})")
    print(f"  Spearman Corr:    {test_metrics['spearman_correlation']['point']:.4f} (95% CI: {test_metrics['spearman_correlation']['ci_95']})")
    print(f"  ROC-AUC Wrong/Ok: {test_metrics['roc_auc_wrong_vs_not_wrong']['point']:.4f} (95% CI: {test_metrics['roc_auc_wrong_vs_not_wrong']['ci_95']})")
    print("  Confusion Matrix:")
    print("   [Wrong, Incomplete, Complete]")
    for row in test_metrics['confusion_matrix']['matrix']:
        print(f"   {row}")

    # 8. Truncation Generalization Test
    print("\nRunning Truncation Generalization Test (Model trained on 40-50% truncation)...")
    # Severe truncation: 20-30%
    severe_examples = synthesize_dataset_examples(df_test, truncation_range=(0.20, 0.30), seed=555)
    # Filter to only the incomplete examples
    severe_incomp = [e for e in severe_examples if e["grade"] == 1]
    X_severe, y_severe, _, _, _ = extract_features(severe_incomp, embedder, tfidf_vectorizer=tfidf_vec, fit_tfidf=False)
    pred_severe = final_model.predict(scaler.transform(X_severe))
    severe_acc = float(accuracy_score(y_severe, pred_severe))

    # Mild truncation: 65-75%
    mild_examples = synthesize_dataset_examples(df_test, truncation_range=(0.65, 0.75), seed=777)
    mild_incomp = [e for e in mild_examples if e["grade"] == 1]
    X_mild, y_mild, _, _, _ = extract_features(mild_incomp, embedder, tfidf_vectorizer=tfidf_vec, fit_tfidf=False)
    pred_mild = final_model.predict(scaler.transform(X_mild))
    mild_acc = float(accuracy_score(y_mild, pred_mild))

    print(f"  Severe truncation (20-30% words) Grade 1 Recall: {severe_acc:.4f} (n={len(severe_incomp)})")
    print(f"  Mild truncation (65-75% words) Grade 1 Recall:   {mild_acc:.4f} (n={len(mild_incomp)})")

    # 9. Extract 10 Real Misclassified Examples from Test Split
    X_test_scaled = scaler.transform(X_test)
    y_test_pred = final_model.predict(X_test_scaled)
    y_test_probs = final_model.predict_proba(X_test_scaled)

    misclassified = []
    for idx in range(len(y_test)):
        if y_test[idx] != y_test_pred[idx]:
            misclassified.append({
                "question_id": test_examples[idx]["question_id"],
                "question_text": test_examples[idx]["question_text"],
                "candidate_answer": test_examples[idx]["candidate_answer"][:160] + "...",
                "reference_answer": test_examples[idx]["reference_answer"][:160] + "...",
                "true_grade": int(y_test[idx]),
                "predicted_grade": int(y_test_pred[idx]),
                "predicted_probs": [round(float(p), 4) for p in y_test_probs[idx]],
                "example_type": test_examples[idx]["example_type"]
            })
            if len(misclassified) >= 10:
                break

    # 10. Save Model Artifact & Metrics
    data_hash = hashlib.sha256(open(dataset_path, "rb").read()).hexdigest()[:16]
    model_bundle = {
        "model": final_model,
        "scaler": scaler,
        "tfidf": tfidf_vec,
        "feature_names": feat_names,
        "sklearn_version": joblib.__version__,
        "created_at": datetime.utcnow().isoformat(),
        "data_hash": data_hash
    }

    model_out = os.path.join(MODELS_DIR, "answer_scorer.joblib")
    joblib.dump(model_bundle, model_out)
    print(f"\nSaved trained model bundle to: {model_out}")

    metrics_out = {
        "model_type": "GradientBoostingClassifier",
        "training_date": datetime.utcnow().isoformat(),
        "data_hash": data_hash,
        "splits": {
            "train_questions": len(df_train),
            "val_questions": len(df_val),
            "test_questions": len(df_test),
            "train_examples": len(train_examples),
            "test_examples": len(test_examples)
        },
        "cv_performance": {
            "folds": 5,
            "mean_cv_accuracy": round(float(mean_cv_acc), 4),
            "mean_cv_macro_f1": round(float(mean_cv_f1), 4)
        },
        "test_evaluation": test_metrics,
        "generalization_test": {
            "severe_truncation_recall": round(severe_acc, 4),
            "severe_n": len(severe_incomp),
            "mild_truncation_recall": round(mild_acc, 4),
            "mild_n": len(mild_incomp)
        },
        "misclassified_test_examples": misclassified
    }

    metrics_file = os.path.join(EVAL_DIR, "answer_scorer_metrics.json")
    with open(metrics_file, "w", encoding="utf-8") as f:
        json.dump(metrics_out, f, indent=2)

    print(f"Saved evaluation metrics to: {metrics_file}")
    print("=" * 80)


if __name__ == "__main__":
    main()
