"""
Phase 3: Sample 150 questions stratified by domain_category and weak_difficulty (seed=42).
Saves to data/gold/gold_to_label.csv with columns:
  question_id, question, labeler1, labeler2
Leaves labeler1 and labeler2 empty for human annotation.
"""

from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
OUT_CSV = ROOT / "data" / "gold" / "gold_to_label.csv"
SEED = 42
N_SAMPLE = 150


def main():
    df = pd.read_csv(CLEAN_CSV)
    strata = df["domain_category"].astype(str) + "__" + df["weak_difficulty"].astype(str)
    counts = strata.value_counts()
    # Merge rare strata (<2 rows) into domain-only fallback so stratified sampling always succeeds
    safe_strata = strata.where(strata.map(counts) >= 2, df["domain_category"].astype(str))

    _, sample_df = train_test_split(
        df,
        test_size=N_SAMPLE,
        random_state=SEED,
        stratify=safe_strata,
    )
    sample_df = sample_df.sort_values("question_id").reset_index(drop=True)

    out = pd.DataFrame({
        "question_id": sample_df["question_id"],
        "question": sample_df["question"],
        "labeler1": "",
        "labeler2": "",
    })
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(f"Wrote {len(out)} stratified questions to {OUT_CSV} (labeler1 & labeler2 left empty).")


if __name__ == "__main__":
    main()
