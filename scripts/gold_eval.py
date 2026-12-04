"""
Phase 3: Human-Labeled Gold Set Evaluator.
Once data/gold/gold_to_label.csv has labeler1 and labeler2 filled (easy / medium / hard):
  1. Computes inter-annotator agreement (Cohen's kappa) between labeler1 and labeler2.
  2. Resolves disagreements via configurable rule (--resolve-rule labeler1 | third_label).
  3. Evaluates (a) heuristic weak_difficulty vs gold and (b) trained Logistic Regression classifier vs gold:
     accuracy, macro-F1, confusion matrix, and 95% bootstrap CI (n_boot=1000, seed=42).
  4. Saves results to reports/metrics.json and 300-DPI figure to reports/figures/gold_confusion_matrices.png.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, f1_score

ROOT = Path(__file__).resolve().parent.parent
GOLD_CSV = ROOT / "data" / "gold" / "gold_to_label.csv"
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
MODEL_PATH = ROOT / "models" / "difficulty_classifier.joblib"
METRICS_JSON = ROOT / "reports" / "metrics.json"
FIG_OUT = ROOT / "reports" / "figures" / "gold_confusion_matrices.png"

LABELS = ["easy", "medium", "hard"]
SEED = 42


def _norm_lbl(val) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip().lower()
    return s if s in LABELS else ""


def bootstrap_ci(y_true: np.ndarray, y_pred: np.ndarray, n_boot: int = 1000, seed: int = SEED) -> Dict[str, List[float]]:
    rng = np.random.default_rng(seed)
    n = len(y_true)
    accs, f1s = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        yp = y_pred[idx]
        accs.append(accuracy_score(yt, yp))
        f1s.append(f1_score(yt, yp, labels=LABELS, average="macro", zero_division=0))
    return {
        "accuracy_95ci": [round(float(np.percentile(accs, 2.5)), 4), round(float(np.percentile(accs, 97.5)), 4)],
        "macro_f1_95ci": [round(float(np.percentile(f1s, 2.5)), 4), round(float(np.percentile(f1s, 97.5)), 4)],
    }


def evaluate_predictions(y_true: List[str], y_pred: List[str]) -> Dict:
    yt = np.array(y_true)
    yp = np.array(y_pred)
    acc = round(float(accuracy_score(yt, yp)), 4)
    mf1 = round(float(f1_score(yt, yp, labels=LABELS, average="macro", zero_division=0)), 4)
    cm = confusion_matrix(yt, yp, labels=LABELS).tolist()
    cis = bootstrap_ci(yt, yp)
    return {
        "accuracy": acc,
        "macro_f1": mf1,
        "confusion_matrix_labels": LABELS,
        "confusion_matrix": cm,
        **cis,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--gold-csv", type=Path, default=GOLD_CSV)
    parser.add_argument("--resolve-rule", choices=["labeler1", "third_label"], default="labeler1")
    args = parser.parse_args()

    if not args.gold_csv.exists():
        print(f"ERROR: Gold CSV not found at {args.gold_csv}")
        sys.exit(1)

    gdf = pd.read_csv(args.gold_csv)
    gdf["l1"] = gdf["labeler1"].apply(_norm_lbl)
    gdf["l2"] = gdf["labeler2"].apply(_norm_lbl)
    valid = gdf[(gdf["l1"] != "") & (gdf["l2"] != "")].copy()

    if len(valid) == 0:
        print("PENDING: labeler1 and labeler2 are empty. Fill data/gold/gold_to_label.csv and re-run scripts/gold_eval.py.")
        sys.exit(0)

    kappa = round(float(cohen_kappa_score(valid["l1"], valid["l2"], labels=LABELS)), 4)
    disagreements = int((valid["l1"] != valid["l2"]).sum())

    if args.resolve_rule == "third_label" and "labeler3" in valid.columns:
        valid["l3"] = valid["labeler3"].apply(_norm_lbl)
        gold_lbls = [
            r["l1"] if r["l1"] == r["l2"] else (r["l3"] if r["l3"] else r["l1"])
            for _, r in valid.iterrows()
        ]
    else:
        gold_lbls = valid["l1"].tolist()

    clean_df = pd.read_csv(CLEAN_CSV)[["question_id", "question_clean", "weak_difficulty"]]
    merged = valid.merge(clean_df, on="question_id", how="inner")
    if len(merged) == 0:
        print("ERROR: No matching question_ids found in clean_technical_dataset.csv.")
        sys.exit(1)

    heur_preds = merged["weak_difficulty"].astype(str).str.lower().tolist()
    bundle = joblib.load(MODEL_PATH)
    clf_idx = bundle["pipeline"].predict(merged["question_clean"].astype(str).tolist())
    clf_preds = [str(x).lower() for x in bundle["label_encoder"].inverse_transform(clf_idx)]

    heur_res = evaluate_predictions(gold_lbls[: len(merged)], heur_preds)
    clf_res = evaluate_predictions(gold_lbls[: len(merged)], clf_preds)

    # Save 300-DPI seaborn confusion matrices
    FIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), dpi=300)
    for ax, res, title in [
        (axes[0], heur_res, f"Heuristic vs Gold\n(Acc={heur_res['accuracy']:.3f}, F1={heur_res['macro_f1']:.3f})"),
        (axes[1], clf_res, f"Classifier vs Gold\n(Acc={clf_res['accuracy']:.3f}, F1={clf_res['macro_f1']:.3f})"),
    ]:
        sns.heatmap(
            res["confusion_matrix"],
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=[c.capitalize() for c in LABELS],
            yticklabels=[c.capitalize() for c in LABELS],
            ax=ax,
        )
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Predicted Label", fontsize=10)
        ax.set_ylabel("Gold Human Label", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG_OUT, dpi=300, bbox_inches="tight")
    plt.close(fig)

    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics["gold_evaluation"] = {
        "status": "evaluated",
        "n_annotated": int(len(merged)),
        "cohens_kappa_labeler1_vs_labeler2": kappa,
        "disagreement_count": disagreements,
        "resolve_rule": args.resolve_rule,
        "heuristic_vs_gold": heur_res,
        "classifier_vs_gold": clf_res,
    }
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics["gold_evaluation"], indent=2))


if __name__ == "__main__":
    main()
