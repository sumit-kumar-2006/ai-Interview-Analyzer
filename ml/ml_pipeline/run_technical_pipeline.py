"""
One-command reproducible Technical-only ML pipeline:
  1. Stage 2: Clean, deduplicate (TF-IDF >= 0.85), 70/15/15 stratified split (seed=42)
  2. Stage 3: Weak heuristic label sync + human gold template export
  3. Stage 4: 5-fold stratified CV + GridSearchCV (Difficulty & 10-class Domain Category)
  4. Stage 5: Answer Relevance Scorer (synthetic-trained, human-graded validation pending)
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(r"d:\AI-Interview-Analyzer")
PY = sys.executable

STEPS = [
    ("Stage 2 — Clean & Split", "ml/ml_pipeline/stage2_clean_and_split.py"),
    ("Stage 3 — Sync Labels & Gold Template", "database/migrate_stage3_labels.py"),
    ("Stage 4 — Train & Evaluate Classifiers", "ml/ml_pipeline/stage4_train_classifiers.py"),
    ("Stage 5 — Human-Graded Validation Check", "ml/ml_pipeline/validate_with_human_grades.py"),
]


def main():
    for label, script in STEPS:
        print(f"\n>>> Running {label}: {script}")
        res = subprocess.run([PY, str(ROOT / script)], cwd=str(ROOT), check=True)
        if res.returncode != 0:
            raise SystemExit(res.returncode)
    print("\nAll Technical-only ML pipeline stages completed cleanly.")


if __name__ == "__main__":
    main()
