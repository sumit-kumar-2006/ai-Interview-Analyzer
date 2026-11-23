"""
================================================================================
PHASE B: MODEL 1 - QUESTION TOPIC CLASSIFIER
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Trains a multi-label topic classifier mapping technical interview questions
to skills from SKILL_TAXONOMY using weak supervision.
- Features: TF-IDF (word + char n-grams) combined with frozen SentenceTransformer embeddings.
- Model: OneVsRest LogisticRegression with class weighting.
- Honest Evaluation: MASKS skill words in held-out questions to test true semantic generalization.
- Baselines: Majority class and literal keyword matching.
- Metrics: Precision, Recall, F1 with sample size n and 95% bootstrap confidence intervals.
- Skills with < 10 examples in the training set are reported as 'too few examples to evaluate'
  and are not trained.
- Saves model and vectorizer to ml/models/topic_classifier.joblib and metrics to
  ml/evaluation/topic_classifier_metrics.json.
"""

import os
import sys
import json
import re
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from typing import Dict, List, Tuple, Any, Optional

import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.metrics import precision_recall_fscore_support, f1_score, precision_score, recall_score
from scipy.sparse import hstack, csr_matrix

# Add repository root to path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.services.resume_parser import SKILL_TAXONOMY
from tools.coverage_report import get_skill_regex
from nlp.answer_analyzer import get_embedding_model

DATASET_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "prepared_dataset.csv")
MODELS_DIR = os.path.join(REPO_ROOT, "ml", "models")
EVAL_DIR = os.path.join(REPO_ROOT, "ml", "evaluation")
MODEL_SAVE_PATH = os.path.join(MODELS_DIR, "topic_classifier.joblib")
METRICS_SAVE_PATH = os.path.join(EVAL_DIR, "topic_classifier_metrics.json")

MIN_EXAMPLES_THRESHOLD = 10
BOOTSTRAP_ROUNDS = 1000
RANDOM_STATE = 42


def bootstrap_metric_ci(y_true: np.ndarray, y_pred: np.ndarray, metric_func,
                        n_bootstraps: int = BOOTSTRAP_ROUNDS,
                        seed: int = RANDOM_STATE) -> Tuple[float, float]:
    """Calculate 95% bootstrap confidence interval [lower, upper]."""
    rng = np.random.RandomState(seed)
    n = len(y_true)
    if n == 0 or np.sum(y_true) == 0:
        return (0.0, 0.0)

    scores = []
    for _ in range(n_bootstraps):
        idx = rng.randint(0, n, size=n)
        yt_sample = y_true[idx]
        yp_sample = y_pred[idx]
        try:
            score = metric_func(yt_sample, yp_sample, zero_division=0)
            scores.append(float(score))
        except Exception:
            pass

    if not scores:
        return (0.0, 0.0)
    scores = np.sort(scores)
    lower = float(np.percentile(scores, 2.5))
    upper = float(np.percentile(scores, 97.5))
    return (round(lower, 4), round(upper, 4))


def generate_weak_labels(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """
    Tags each question with skills from SKILL_TAXONOMY using whole-word boundary matching
    across question and reference answer text.
    """
    skill_counts: Dict[str, int] = {}
    new_cols = {}
    for cat, skills in SKILL_TAXONOMY.items():
        for skill in skills:
            pattern = get_skill_regex(skill)
            has_skill = df.apply(
                lambda r: bool(pattern.search(str(r["question"])) or pattern.search(str(r["answer"]))),
                axis=1
            )
            col_name = f"skill_{skill}"
            new_cols[col_name] = has_skill.astype(int)
            skill_counts[skill] = int(has_skill.sum())

    res_df = pd.concat([df, pd.DataFrame(new_cols, index=df.index)], axis=1)
    return res_df, skill_counts


def mask_skill_names_in_text(text: str, skills_to_mask: List[str]) -> str:
    """Masks skill words with '[MASK]' so evaluation tests semantic understanding."""
    masked = text
    for skill in skills_to_mask:
        pat = get_skill_regex(skill)
        masked = pat.sub("[MASK]", masked)
    return masked


def extract_dense_embeddings(texts: List[str], embedder) -> np.ndarray:
    """Extract frozen 384-dimensional SentenceTransformer embeddings."""
    if embedder is not None:
        try:
            return embedder.encode(texts, batch_size=64, show_progress_bar=False, normalize_embeddings=True)
        except Exception as e:
            print(f"Embedding generation notice: {e}, falling back to zeros", file=sys.stderr)
    return np.zeros((len(texts), 384), dtype=np.float32)


def train_and_evaluate():
    print("=" * 80)
    print("PHASE B: TRAINING MODEL 1 - QUESTION TOPIC CLASSIFIER")
    print("=" * 80)

    if not os.path.exists(DATASET_CSV):
        raise FileNotFoundError(f"Prepared dataset not found at {DATASET_CSV}. Run prepare_data.py first.")

    df = pd.read_csv(DATASET_CSV)
    train_mask = df["split"] == "train"
    val_mask = df["split"] == "val"
    test_mask = df["split"] == "test"

    print(f"Loaded prepared dataset: {len(df)} total questions")
    print(f"  • Train: {train_mask.sum()} | Val: {val_mask.sum()} | Untouched Test: {test_mask.sum()}")

    # Step 1: Weak Supervision Labeling
    print("\nGenerating weak supervision labels from SKILL_TAXONOMY...")
    df, all_skill_counts = generate_weak_labels(df)

    # Determine eligible skills (>= MIN_EXAMPLES_THRESHOLD in train split)
    train_df = df[train_mask]
    val_df = df[val_mask]
    test_df = df[test_mask]

    eligible_skills: List[str] = []
    too_few_skills: List[str] = []

    for cat, skills in SKILL_TAXONOMY.items():
        for s in skills:
            col = f"skill_{s}"
            train_pos = int(train_df[col].sum())
            if train_pos >= MIN_EXAMPLES_THRESHOLD:
                eligible_skills.append(s)
            else:
                too_few_skills.append(s)

    print(f"\nSkills with >= {MIN_EXAMPLES_THRESHOLD} training examples: {len(eligible_skills)}")
    for s in eligible_skills:
        print(f"  • {s:<25}: train={train_df[f'skill_{s}'].sum()}, val={val_df[f'skill_{s}'].sum()}, test={test_df[f'skill_{s}'].sum()}")

    print(f"Skills with < {MIN_EXAMPLES_THRESHOLD} examples (too few to evaluate, not trained): {len(too_few_skills)}")

    if not eligible_skills:
        raise ValueError("No skills have >= 10 examples in the training set.")

    # Step 2: Feature Engineering (TF-IDF + Frozen Embeddings)
    print("\nBuilding feature representations (TF-IDF n-grams + SentenceTransformer)...")
    tfidf = TfidfVectorizer(
        ngram_range=(1, 3),
        analyzer="word",
        max_features=4000,
        sublinear_tf=True
    )
    X_train_text = train_df["question"].tolist()
    X_train_tfidf = tfidf.fit_transform(X_train_text)

    # SentenceTransformer frozen embeddings
    embedder = get_embedding_model()
    X_train_emb = extract_dense_embeddings(X_train_text, embedder)
    X_train = hstack([X_train_tfidf, csr_matrix(X_train_emb)]).tocsr()

    # Targets (Multi-label binary matrix)
    y_train = train_df[[f"skill_{s}" for s in eligible_skills]].values

    # Step 3: Model Training (OneVsRest LogisticRegression)
    print("Fitting OneVsRest LogisticRegression models...")
    clf = OneVsRestClassifier(LogisticRegression(
        C=2.0,
        class_weight="balanced",
        max_iter=1000,
        random_state=RANDOM_STATE
    ))
    clf.fit(X_train, y_train)

    # Step 4: Honest Evaluation on MASKED Held-Out Questions (Validation and Untouched Test)
    print("\nEvaluating on held-out questions with SKILL NAMES MASKED...")
    eval_splits = [("Validation (dev)", val_df), ("Untouched Test", test_df)]
    split_metrics: Dict[str, Any] = {}

    for split_label, split_df in eval_splits:
        # Mask skill words
        raw_questions = split_df["question"].tolist()
        masked_questions = [mask_skill_names_in_text(q, eligible_skills) for q in raw_questions]

        X_split_tfidf = tfidf.transform(masked_questions)
        X_split_emb = extract_dense_embeddings(masked_questions, embedder)
        X_split = hstack([X_split_tfidf, csr_matrix(X_split_emb)]).tocsr()

        y_true = split_df[[f"skill_{s}" for s in eligible_skills]].values
        y_pred = clf.predict(X_split)
        y_prob = clf.predict_proba(X_split)

        # Baselines:
        # Baseline 1: Majority Class (always predict 0 since all classes are sparse negatives)
        y_baseline_majority = np.zeros_like(y_true)

        # Baseline 2: Keyword match on the MASKED text (literal keyword match fails when masked)
        y_baseline_keyword = np.zeros_like(y_true)
        for i, mq in enumerate(masked_questions):
            for j, s in enumerate(eligible_skills):
                if get_skill_regex(s).search(mq):
                    y_baseline_keyword[i, j] = 1

        # Per-Skill Metrics with 95% Bootstrap CI
        per_skill_metrics: Dict[str, Any] = {}
        for j, skill in enumerate(eligible_skills):
            yt_j = y_true[:, j]
            yp_j = y_pred[:, j]
            n_pos = int(np.sum(yt_j))
            n_total = len(yt_j)

            prec = float(precision_score(yt_j, yp_j, zero_division=0))
            rec = float(recall_score(yt_j, yp_j, zero_division=0))
            f1 = float(f1_score(yt_j, yp_j, zero_division=0))

            f1_ci = bootstrap_metric_ci(yt_j, yp_j, f1_score)
            prec_ci = bootstrap_metric_ci(yt_j, yp_j, precision_score)
            rec_ci = bootstrap_metric_ci(yt_j, yp_j, recall_score)

            # Baseline metrics for skill j
            base_maj_f1 = float(f1_score(yt_j, y_baseline_majority[:, j], zero_division=0))
            base_kw_f1 = float(f1_score(yt_j, y_baseline_keyword[:, j], zero_division=0))

            per_skill_metrics[skill] = {
                "n_positive": n_pos,
                "n_total": n_total,
                "precision": round(prec, 4),
                "precision_95_ci": list(prec_ci),
                "recall": round(rec, 4),
                "recall_95_ci": list(rec_ci),
                "f1": round(f1, 4),
                "f1_95_ci": list(f1_ci),
                "baseline_majority_f1": round(base_maj_f1, 4),
                "baseline_keyword_masked_f1": round(base_kw_f1, 4)
            }

        # Overall Micro and Macro Averages
        macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
        micro_f1 = float(f1_score(y_true, y_pred, average="micro", zero_division=0))
        macro_prec = float(precision_score(y_true, y_pred, average="macro", zero_division=0))
        macro_rec = float(recall_score(y_true, y_pred, average="macro", zero_division=0))

        macro_f1_ci = bootstrap_metric_ci(y_true, y_pred, lambda yt, yp, **kw: f1_score(yt, yp, average="macro", zero_division=0))
        micro_f1_ci = bootstrap_metric_ci(y_true, y_pred, lambda yt, yp, **kw: f1_score(yt, yp, average="micro", zero_division=0))

        # Baselines overall
        base_maj_macro_f1 = float(f1_score(y_true, y_baseline_majority, average="macro", zero_division=0))
        base_kw_macro_f1 = float(f1_score(y_true, y_baseline_keyword, average="macro", zero_division=0))

        split_metrics[split_label] = {
            "n_questions": len(split_df),
            "macro_precision": round(macro_prec, 4),
            "macro_recall": round(macro_rec, 4),
            "macro_f1": round(macro_f1, 4),
            "macro_f1_95_ci": list(macro_f1_ci),
            "micro_f1": round(micro_f1, 4),
            "micro_f1_95_ci": list(micro_f1_ci),
            "baseline_majority_macro_f1": round(base_maj_macro_f1, 4),
            "baseline_keyword_masked_macro_f1": round(base_kw_macro_f1, 4),
            "per_skill": per_skill_metrics
        }

        print(f"\n--- {split_label} Results (Masked Input) ---")
        print(f"  Macro F1: {macro_f1:.4f} (95% CI: [{macro_f1_ci[0]}, {macro_f1_ci[1]}]) | Baseline Maj: {base_maj_macro_f1:.4f} | Baseline KW: {base_kw_macro_f1:.4f}")
        print(f"  Micro F1: {micro_f1:.4f} (95% CI: [{micro_f1_ci[0]}, {micro_f1_ci[1]}])")
        for s, sm in per_skill_metrics.items():
            print(f"    • {s:<20}: F1={sm['f1']:.4f} (CI: [{sm['f1_95_ci'][0]}, {sm['f1_95_ci'][1]}]) | Prec={sm['precision']:.4f} | Rec={sm['recall']:.4f} (n={sm['n_positive']})")

    # Step 5: Save Model Artifact and Metrics
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(EVAL_DIR, exist_ok=True)

    metadata = {
        "model_name": "Question Topic Classifier",
        "model_type": "OneVsRest LogisticRegression + TF-IDF (word 1-3) + SentenceTransformer(all-MiniLM-L6-v2)",
        "training_date_utc": datetime.now(timezone.utc).isoformat(),
        "sklearn_version": sklearn.__version__,
        "train_examples_count": len(train_df),
        "validation_examples_count": len(val_df),
        "test_examples_count": len(test_df),
        "eligible_skills_count": len(eligible_skills),
        "trained_skills": eligible_skills,
        "too_few_examples_skills_count": len(too_few_skills),
        "too_few_examples_skills": too_few_skills,
        "weak_supervision_disclosure": (
            "Labels were assigned using whole-word matching of SKILL_TAXONOMY against dataset questions and reference answers. "
            "Evaluations were performed by masking the literal skill words in the test questions to evaluate semantic topic transfer."
        )
    }

    full_payload = {
        "metadata": metadata,
        "metrics": split_metrics
    }

    # Save metrics JSON
    with open(METRICS_SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(full_payload, f, indent=2)
    print(f"\nSaved metrics report to: {METRICS_SAVE_PATH}")

    # Save model artifact
    bundle = {
        "classifier": clf,
        "vectorizer": tfidf,
        "skills": eligible_skills,
        "metadata": metadata
    }
    joblib.dump(bundle, MODEL_SAVE_PATH)
    print(f"Saved trained model to:  {MODEL_SAVE_PATH}")
    print("=" * 80)


if __name__ == "__main__":
    train_and_evaluate()
