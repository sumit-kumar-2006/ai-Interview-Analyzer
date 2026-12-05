"""
================================================================================
STEP 6: HUMAN-GRADED ANSWER VALIDATION (SPEARMAN, PEARSON, MAE & BAND MATRIX)
================================================================================

Reads `ml/datasets/external/graded_answers.csv` with schema:
    question_id,answer,human_score   (human_score on 1-5 scale)

Computes:
- Spearman rank correlation & Pearson correlation against the classical heuristic score
- MAE after mapping heuristic score (0-100) linearly to 1-5: 1.0 + 4.0 * (score / 100.0)
- 4x4 Band Agreement Table across:
    Poor (<40 / <2.6), Average (40-60 / 2.6-3.4), Good (60-80 / 3.4-4.2), Excellent (80+ / >=4.2)

If `graded_answers.csv` is absent, prints exact instructions and skips cleanly.
"""

import os
import sys
import pandas as pd
import numpy as np
from scipy.stats import spearmanr, pearsonr

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.evaluator import AnswerEvaluator

GRADED_FILE = os.path.join(REPO_ROOT, "ml", "datasets", "external", "graded_answers.csv")
UNIFIED_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "clean_technical_dataset.csv")

BANDS = ["Poor", "Average", "Good", "Excellent"]


def score_to_band_100(score: float) -> str:
    if score < 40.0:
        return "Poor"
    if score < 60.0:
        return "Average"
    if score < 80.0:
        return "Good"
    return "Excellent"


def human_to_band_1_5(human_score: float) -> str:
    if human_score < 2.6:
        return "Poor"
    if human_score < 3.4:
        return "Average"
    if human_score < 4.2:
        return "Good"
    return "Excellent"


def main():
    print("=" * 78)
    print("HUMAN-GRADED VALIDATION FOR HEURISTIC ANSWER SCORER")
    print("=" * 78)

    if not os.path.exists(GRADED_FILE):
        print(f"SKIPPED: Human-graded file not found at {GRADED_FILE}")
        print("To validate correlation against human grades, create CSV with columns:")
        print("  question_id,answer,human_score   (where human_score is in range 1 to 5)")
        print("=" * 78)
        return

    df = pd.read_csv(GRADED_FILE)
    required = {"question_id", "answer", "human_score"}
    if not required.issubset(set(df.columns)):
        raise ValueError(f"graded_answers.csv must contain columns {required}; found {list(df.columns)}")

    if not os.path.exists(UNIFIED_CSV):
        raise FileNotFoundError(f"Dataset file missing: {UNIFIED_CSV}")

    u_df = pd.read_csv(UNIFIED_CSV)
    q_lookup = u_df.set_index("question_id").to_dict(orient="index")

    ev = AnswerEvaluator()
    heur_scores = []
    heur_1_5 = []
    human_scores = []
    heur_bands = []
    human_bands = []

    skipped = 0
    for _, row in df.iterrows():
        qid = str(row["question_id"]).strip()
        ans = str(row["answer"] or "").strip()
        hs = float(row["human_score"])
        meta = q_lookup.get(qid)
        if meta is None:
            skipped += 1
            continue

        res = ev.evaluate(
            question=str(meta["question"]),
            candidate_answer=ans,
            reference_answer=str(meta["ideal_answer"]),
            question_category="technical",
        )
        s_100 = float(res["score"])
        s_1_5 = 1.0 + 4.0 * (s_100 / 100.0)

        heur_scores.append(s_100)
        heur_1_5.append(s_1_5)
        human_scores.append(hs)
        heur_bands.append(score_to_band_100(s_100))
        human_bands.append(human_to_band_1_5(hs))

    if len(heur_scores) < 3:
        print(f"Not enough matched rows to correlate (matched={len(heur_scores)}, skipped={skipped}).")
        return

    sp_r, sp_p = spearmanr(human_scores, heur_scores)
    pe_r, pe_p = pearsonr(human_scores, heur_scores)
    mae_1_5 = float(np.mean(np.abs(np.array(heur_1_5) - np.array(human_scores))))
    exact_band_acc = float(np.mean([a == b for a, b in zip(heur_bands, human_bands)]))

    print(f"Evaluated n={len(heur_scores)} human-graded responses (skipped_unknown_id={skipped}):")
    print(f"  Spearman r : {sp_r:.4f} (p={sp_p:.4g})")
    print(f"  Pearson  r : {pe_r:.4f} (p={pe_p:.4g})")
    print(f"  MAE (1-5)  : {mae_1_5:.4f}")
    print(f"  Exact Band Agreement: {exact_band_acc * 100:.1f}%")

    ct = pd.crosstab(
        pd.Series(human_bands, name="Human Band"),
        pd.Series(heur_bands, name="Heuristic Band"),
    ).reindex(index=BANDS, columns=BANDS, fill_value=0)
    print("\nBand Agreement Table (Human vs Heuristic):")
    print(ct.to_string())
    print("=" * 78)


if __name__ == "__main__":
    main()
