"""
Phase 6: Sentence Transformer (all-MiniLM-L6-v2) Sanity Check & Threshold Calibration
on Synthetic/Constructed Pairs from clean_technical_dataset.csv (val/test splits).
NOTE: Clearly labeled as "sanity check (synthetic pairs)" — NOT real student accuracy.

Investigates threshold calibration on VAL ONLY (including higher full_threshold values
since Partial 55%-length clauses achieve ~0.86 mean cosine), then evaluates ONCE on TEST
with per-band confusion matrix and per-band precision/recall.
"""

import json
import random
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

ROOT = Path(r"d:\AI-Interview-Analyzer")
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
EVAL_DIR = ROOT / "ml" / "evaluation"
METRICS_JSON = ROOT / "reports" / "metrics.json"
FIG_OUT = ROOT / "reports" / "figures" / "st_sanity_check_confusion_matrix.png"
SEED = 42
MODEL_NAME = "all-MiniLM-L6-v2"
BANDS = ["Low", "Partial", "Full"]


def map_cosine_to_score(cos_sim: float, full_thr: float = 0.85, partial_thr: float = 0.60) -> Tuple[float, str]:
    c = float(max(0.0, min(1.0, cos_sim)))
    if c >= full_thr:
        score = 85.0 + ((c - full_thr) / max(1e-6, 1.0 - full_thr)) * 15.0
        return round(min(100.0, score), 2), "Full"
    if c >= partial_thr:
        score = 50.0 + ((c - partial_thr) / max(1e-6, full_thr - partial_thr)) * 34.0
        return round(score, 2), "Partial"
    score = (c / max(1e-6, partial_thr)) * 49.0
    return round(max(0.0, score), 2), "Low"


def build_pairs(df_split: pd.DataFrame, seed: int = SEED) -> List[Dict]:
    rng = random.Random(seed)
    rows = df_split.dropna(subset=["ideal_answer"]).copy()
    rows["ideal_answer"] = rows["ideal_answer"].astype(str).str.strip()
    rows = rows[rows["ideal_answer"].str.split().str.len() >= 6].reset_index(drop=True)

    by_domain: Dict[str, List[str]] = {}
    for _, r in rows.iterrows():
        by_domain.setdefault(str(r["domain_category"]), []).append(r["ideal_answer"])
    all_domains = list(by_domain.keys())

    pairs: List[Dict] = []
    for _, r in rows.iterrows():
        ref = r["ideal_answer"]
        dom = str(r["domain_category"])
        words = ref.split()
        pairs.append({"ref": ref, "cand": ref, "target_score": 100.0, "target_band": "Full"})
        half_n = max(4, int(len(words) * 0.55))
        pairs.append({"ref": ref, "cand": " ".join(words[:half_n]), "target_score": 67.0, "target_band": "Partial"})
        other_doms = [d for d in all_domains if d != dom and by_domain[d]]
        if other_doms:
            chosen_dom = rng.choice(other_doms)
            pairs.append({"ref": ref, "cand": rng.choice(by_domain[chosen_dom]), "target_score": 15.0, "target_band": "Low"})
    return pairs


def eval_with_cosines(cos_sims: np.ndarray, pairs: List[Dict], full_thr: float, partial_thr: float) -> Dict:
    pred_scores, pred_bands = [], []
    for c in cos_sims:
        s, b = map_cosine_to_score(float(c), full_thr=full_thr, partial_thr=partial_thr)
        pred_scores.append(s)
        pred_bands.append(b)

    target_scores = [p["target_score"] for p in pairs]
    target_bands = [p["target_band"] for p in pairs]

    p_r, _ = pearsonr(target_scores, pred_scores)
    s_r, _ = spearmanr(target_scores, pred_scores)
    mae = mean_absolute_error(target_scores, pred_scores)
    band_acc = accuracy_score(target_bands, pred_bands)
    cm = confusion_matrix(target_bands, pred_bands, labels=BANDS).tolist()
    rep = classification_report(target_bands, pred_bands, labels=BANDS, output_dict=True, zero_division=0)

    cos_by_band = {}
    for band in ("Full", "Partial", "Low"):
        vals = [float(c) for c, b in zip(cos_sims, target_bands) if b == band]
        cos_by_band[band] = {
            "count": len(vals),
            "mean_cosine": round(float(np.mean(vals)), 4) if vals else None,
            "min_cosine": round(float(np.min(vals)), 4) if vals else None,
            "max_cosine": round(float(np.max(vals)), 4) if vals else None,
        }

    return {
        "full_threshold": full_thr,
        "partial_threshold": partial_thr,
        "n_pairs": len(pairs),
        "pearson_r": round(float(p_r), 4),
        "spearman_r": round(float(s_r), 4),
        "mae": round(float(mae), 4),
        "band_accuracy": round(float(band_acc), 4),
        "confusion_matrix_labels": BANDS,
        "confusion_matrix": cm,
        "per_band_metrics": {
            b: {
                "precision": round(float(rep[b]["precision"]), 4),
                "recall": round(float(rep[b]["recall"]), 4),
                "f1": round(float(rep[b]["f1-score"]), 4),
                "support": int(rep[b]["support"]),
            }
            for b in BANDS
        },
        "cosine_stats_by_band": cos_by_band,
    }


def main():
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    FIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN_CSV)
    model = SentenceTransformer(MODEL_NAME)

    val_pairs = build_pairs(df[df["split"] == "val"], seed=SEED)
    test_pairs = build_pairs(df[df["split"] == "test"], seed=SEED + 1)

    def encode_cos(pairs):
        er = model.encode([p["ref"] for p in pairs], normalize_embeddings=True, show_progress_bar=False)
        ec = model.encode([p["cand"] for p in pairs], normalize_embeddings=True, show_progress_bar=False)
        return np.sum(er * ec, axis=1)

    val_cos = encode_cos(val_pairs)
    test_cos = encode_cos(test_pairs)

    # Calibrate on VAL ONLY
    candidates = [
        (0.85, 0.60),
        (0.90, 0.55),
        (0.92, 0.55),
        (0.95, 0.55),
        (0.97, 0.55),
    ]
    val_grid = [eval_with_cosines(val_cos, val_pairs, ft, pt) for ft, pt in candidates]
    best_val = max(val_grid, key=lambda r: r["band_accuracy"])
    prop_ft, prop_pt = best_val["full_threshold"], best_val["partial_threshold"]

    # Evaluate ONCE on TEST for both baseline (0.85/0.60) and val-calibrated thresholds
    test_baseline = eval_with_cosines(test_cos, test_pairs, 0.85, 0.60)
    test_calibrated = eval_with_cosines(test_cos, test_pairs, prop_ft, prop_pt)

    # Save 300-DPI confusion matrices comparing baseline vs val-calibrated on TEST
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=300)
    for ax, res, title in [
        (axes[0], test_baseline, f"Baseline (0.85 / 0.60)\nSanity Check Test Acc={test_baseline['band_accuracy']:.3f}"),
        (axes[1], test_calibrated, f"Val-Calibrated ({prop_ft} / {prop_pt})\nSanity Check Test Acc={test_calibrated['band_accuracy']:.3f}"),
    ]:
        sns.heatmap(res["confusion_matrix"], annot=True, fmt="d", cmap="Blues", xticklabels=BANDS, yticklabels=BANDS, ax=ax)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Predicted Band", fontsize=10)
        ax.set_ylabel("Sanity-Check Target Band", fontsize=10)
    fig.suptitle("Sentence Transformer Sanity Check (Synthetic Pairs — Not Real Student Accuracy)", fontsize=11.5, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(FIG_OUT, dpi=300, bbox_inches="tight")
    plt.close(fig)

    payload = {
        "label": "sanity check (synthetic pairs)",
        "model_name": MODEL_NAME,
        "seed": SEED,
        "configured_thresholds": {"full_threshold": 0.85, "partial_threshold": 0.60},
        "proposed_val_calibrated_thresholds": {"full_threshold": prop_ft, "partial_threshold": prop_pt},
        "val_calibration_grid": val_grid,
        "val_metrics": next(x for x in val_grid if x["full_threshold"] == 0.85 and x["partial_threshold"] == 0.60),
        "test_metrics": test_baseline,
        "test_metrics_val_calibrated": test_calibrated,
        "human_validation": {"status": "human-graded validation pending", "dataset_present": False},
        "disclosure": (
            "Sanity check (synthetic pairs) using constructed ideal_answer clauses on val/test splits. "
            "Not a substitute for real human-graded student validation."
        ),
    }
    (EVAL_DIR / "st_scorer_metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics["sentence_transformer_evaluator"] = payload
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("VAL CALIBRATION GRID:")
    for r in val_grid:
        print(f"  thr=({r['full_threshold']}, {r['partial_threshold']}) -> val_acc={r['band_accuracy']}, val_mae={r['mae']}, r={r['pearson_r']}")
    print("TEST BASELINE (0.85/0.60):", json.dumps(test_baseline, indent=2))
    print(f"TEST VAL-CALIBRATED ({prop_ft}/{prop_pt}):", json.dumps(test_calibrated, indent=2))


if __name__ == "__main__":
    main()
