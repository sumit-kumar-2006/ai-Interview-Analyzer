"""
Phase 6: Real Human-Graded Short-Answer Evaluation Script.
Loads a real human-graded dataset from:
  - data/external/mohler_2011.csv
  - data/external/asap_sas.csv
  - ml/datasets/external/graded_answers.csv
Expected columns: question, reference_answer, student_answer, human_score (0-5 or 0-100).

If no file is found locally, prints exact manual download instructions and exits cleanly
without fabricating data or performing unconfirmed downloads.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy.stats import pearsonr, spearmanr
from sentence_transformers import SentenceTransformer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, mean_absolute_error

ROOT = Path(__file__).resolve().parent.parent
CANDIDATE_PATHS = [
    ROOT / "data" / "external" / "mohler_2011.csv",
    ROOT / "data" / "external" / "asap_sas.csv",
    ROOT / "ml" / "datasets" / "external" / "graded_answers.csv",
]
METRICS_JSON = ROOT / "reports" / "metrics.json"
FIG_OUT = ROOT / "reports" / "figures" / "real_evaluator_confusion_matrix.png"
MODEL_NAME = "all-MiniLM-L6-v2"
BANDS = ["Low", "Partial", "Full"]


def map_cosine(c: float, full_thr: float = 0.85, partial_thr: float = 0.60) -> Tuple[float, str]:
    c = float(max(0.0, min(1.0, c)))
    if c >= full_thr:
        return round(min(100.0, 85.0 + ((c - full_thr) / max(1e-6, 1.0 - full_thr)) * 15.0), 2), "Full"
    if c >= partial_thr:
        return round(50.0 + ((c - partial_thr) / max(1e-6, full_thr - partial_thr)) * 34.0, 2), "Partial"
    return round(max(0.0, (c / max(1e-6, partial_thr)) * 49.0), 2), "Low"


def score_to_band(score_100: float) -> str:
    if score_100 >= 85.0:
        return "Full"
    if score_100 >= 50.0:
        return "Partial"
    return "Low"


def print_manual_instructions():
    print("MANUAL DATASET REQUIRED: No real human-graded short-answer dataset found locally.")
    print("Please download ONE of the following manually and place it at the target path:")
    print("  Option A (Mohler et al. 2011 Short Answer Grading Dataset, UNT):")
    print("    - Source: https://web.eecs.umich.edu/~mihalcea/downloads.html#Saga (or Kaggle mirror)")
    print("    - Save normalized CSV with columns: question,reference_answer,student_answer,human_score")
    print(f"    - Target path: {ROOT / 'data' / 'external' / 'mohler_2011.csv'}")
    print("  Option B (Kaggle ASAP-SAS Short Answer Scoring):")
    print("    - Source: https://www.kaggle.com/c/asap-sas/data")
    print(f"    - Save normalized CSV to: {ROOT / 'data' / 'external' / 'asap_sas.csv'}")


def main():
    found = next((p for p in CANDIDATE_PATHS if p.exists()), None)
    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}

    if found is None:
        print_manual_instructions()
        metrics["real_human_evaluator_validation"] = {
            "status": "pending_manual_dataset",
            "expected_paths": [str(p.relative_to(ROOT)) for p in CANDIDATE_PATHS],
        }
        METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        return

    df = pd.read_csv(found).dropna(subset=["reference_answer", "student_answer", "human_score"]).copy()
    max_s = float(df["human_score"].max())
    df["human_100"] = df["human_score"] * (20.0 if max_s <= 5.5 else (10.0 if max_s <= 10.5 else 1.0))
    df["human_band"] = df["human_100"].apply(score_to_band)

    model = SentenceTransformer(MODEL_NAME)
    emb_ref = model.encode(df["reference_answer"].astype(str).tolist(), normalize_embeddings=True, show_progress_bar=False)
    emb_stu = model.encode(df["student_answer"].astype(str).tolist(), normalize_embeddings=True, show_progress_bar=False)
    cos = np.sum(emb_ref * emb_stu, axis=1)

    preds, pred_bands = [], []
    for c in cos:
        s, b = map_cosine(float(c), 0.85, 0.60)
        preds.append(s)
        pred_bands.append(b)

    pr, _ = pearsonr(df["human_100"], preds)
    sr, _ = spearmanr(df["human_100"], preds)
    mae = mean_absolute_error(df["human_100"], preds)
    acc = accuracy_score(df["human_band"], pred_bands)
    cm = confusion_matrix(df["human_band"], pred_bands, labels=BANDS).tolist()
    rep = classification_report(df["human_band"], pred_bands, labels=BANDS, output_dict=True, zero_division=0)

    FIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.2, 5.0), dpi=300)
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=BANDS, yticklabels=BANDS, ax=ax)
    ax.set_title(f"Real Human-Graded Confusion Matrix\n({found.name}, Acc={acc:.3f}, r={pr:.3f})", fontsize=11, fontweight="bold")
    ax.set_xlabel("Predicted Band", fontsize=10)
    ax.set_ylabel("Human Grade Band", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG_OUT, dpi=300, bbox_inches="tight")
    plt.close(fig)

    res = {
        "status": "evaluated",
        "dataset_path": str(found.relative_to(ROOT)),
        "n_samples": int(len(df)),
        "pearson_r": round(float(pr), 4),
        "spearman_r": round(float(sr), 4),
        "mae": round(float(mae), 4),
        "band_accuracy": round(float(acc), 4),
        "confusion_matrix_labels": BANDS,
        "confusion_matrix": cm,
        "per_band_report": {b: {"precision": round(float(rep[b]["precision"]), 4), "recall": round(float(rep[b]["recall"]), 4), "f1": round(float(rep[b]["f1-score"]), 4)} for b in BANDS},
    }
    metrics["real_human_evaluator_validation"] = res
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
