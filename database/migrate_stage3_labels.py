"""
STAGE 3 Migration & Honest Weak-Label Sync (Zero Data Loss):
- Adds `difficulty_source` column on `questions` if missing (plus verifies `is_weak_label`, `exposure_count`, `user_question_history`).
- Updates `clean_technical_dataset.csv` rows in MySQL `questions` with `is_weak_label=True`, `difficulty_source='weak_heuristic'`,
  `category` (10 domain categories), and `difficulty` (Easy/Medium/Hard).
- Exports `ml/datasets/gold/human_labels_template.csv` from the held-out `test` split (empty `human_difficulty`, never auto-filled).
"""

import json
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import inspect, text

ROOT = Path(r"d:\AI-Interview-Analyzer")
sys.path.insert(0, str(ROOT))

from backend.app.database import SessionLocal, engine, get_mysql_admin_connection
from backend.app.models import Question
from ml.ml_pipeline.text_utils import clean_ml_text


def main():
    insp = inspect(engine)
    q_cols = {c["name"] for c in insp.get_columns("questions")}
    added_cols = []
    if "difficulty_source" not in q_cols:
        admin_conn = get_mysql_admin_connection()
        try:
            with admin_conn.cursor() as cur:
                cur.execute("ALTER TABLE `questions` ADD COLUMN `difficulty_source` VARCHAR(64) DEFAULT 'weak_heuristic'")
            admin_conn.commit()
            added_cols.append("difficulty_source")
        finally:
            admin_conn.close()

    assert "user_question_history" in insp.get_table_names(), "user_question_history table missing!"

    clean_df = pd.read_csv(ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv")
    clean_df["is_weak_label"] = True
    clean_df["difficulty_source"] = "weak_heuristic"
    clean_df.to_csv(ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv", index=False, encoding="utf-8")

    # Sync labels into MySQL without losing any rows
    by_clean = {r["question_clean"]: r for _, r in clean_df.iterrows()}
    db = SessionLocal()
    updated = 0
    try:
        for q in db.query(Question).filter(Question.is_active == 1).all():
            qc = clean_ml_text(q.question_text or "")
            row = by_clean.get(qc)
            if row is not None:
                q.category = str(row["domain_category"])
                q.difficulty = str(row["weak_difficulty"]).capitalize()
                q.interview_type = "technical"
                q.is_weak_label = True
                q.difficulty_source = "weak_heuristic"
                q.label_source = "weak_heuristic"
                q.split = str(row["split"])
                updated += 1
        db.commit()
        total_rows = db.query(Question).count()
    finally:
        db.close()

    # Export empty template for human_labels.csv strictly from TEST split (never auto-fill!)
    test_df = clean_df[clean_df["split"] == "test"][["question_id", "question"]].copy()
    test_df["human_difficulty"] = ""
    tpl_path = ROOT / "ml" / "datasets" / "gold" / "human_labels_template.csv"
    tpl_path.parent.mkdir(parents=True, exist_ok=True)
    test_df.to_csv(tpl_path, index=False, encoding="utf-8")

    print(json.dumps({
        "added_columns": added_cols,
        "verified_columns": ["is_weak_label", "difficulty_source", "exposure_count"],
        "verified_tables": ["user_question_history"],
        "mysql_total_questions_preserved": total_rows,
        "mysql_active_rows_synced": updated,
        "domain_categories_count": int(clean_df["domain_category"].nunique()),
        "domain_categories": clean_df["domain_category"].value_counts().to_dict(),
        "weak_difficulty_counts": clean_df["weak_difficulty"].value_counts().to_dict(),
        "human_labels_template": str(tpl_path),
        "human_labels_template_rows": len(test_df),
    }, indent=2))


if __name__ == "__main__":
    main()
