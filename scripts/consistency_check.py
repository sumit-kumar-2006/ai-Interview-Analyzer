"""
Single Source of Truth Generator & Consistency Checker:
  - `--write`: Reads live MySQL/SQLite DB counts + Stage 2/4/ST evaluation JSONs
    and writes `reports/metrics.json`.
  - Default (no args): Queries live DB and asserts all counts match `reports/metrics.json`.
    Prints PASS or FAIL and exits 0 / 1.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.database import SessionLocal
from backend.app import models

METRICS_PATH = ROOT / "reports" / "metrics.json"


def collect_live_db_counts() -> dict:
    db = SessionLocal()
    try:
        active_models = db.query(models.MLModel).filter(models.MLModel.is_active == True).all()
        active_roles = db.query(models.Role).filter(models.Role.is_active == True).all()
        return {
            "users_total": int(db.query(models.User).count()),
            "users_example_domain": int(db.query(models.User).filter(models.User.email.like("%@example.com")).count()),
            "interviews_total": int(db.query(models.Interview).count()),
            "questions_total": int(db.query(models.Question).count()),
            "questions_active": int(db.query(models.Question).filter(models.Question.is_active == 1).count()),
            "questions_inactive": int(db.query(models.Question).filter(models.Question.is_active == 0).count()),
            "ml_models_active": len(active_models),
            "active_model_keys": sorted(m.model_key for m in active_models),
            "roles_active": len(active_roles),
            "official_roles": [r.canonical_role for r in active_roles],
            "audit_logs_total": int(db.query(models.AuditLog).count()),
        }
    finally:
        db.close()


def _read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_metrics_json() -> dict:
    existing = _read_json(METRICS_PATH)
    db_counts = collect_live_db_counts()
    split_sum = _read_json(ROOT / "ml" / "ml_pipeline" / "stage2_split_summary.json")
    stage4_meta = _read_json(ROOT / "models" / "stage4_models_metadata.json")
    st_metrics = _read_json(ROOT / "ml" / "evaluation" / "st_scorer_metrics.json")

    ds_merged = dict(existing.get("dataset") or {})
    ds_merged.update({
        "raw_original_count": split_sum.get("raw_original_count"),
        "near_duplicates_removed": split_sum.get("near_duplicates_removed"),
        "clean_unique_count": split_sum.get("clean_unique_count"),
        "splits": split_sum.get("splits"),
        "max_cross_split_tfidf_cosine_train_fit": split_sum.get("max_cross_split_tfidf_cosine_train_fit"),
    })
    st_merged = dict(existing.get("sentence_transformer_evaluator") or {})
    st_merged.update({
        "model_name": st_metrics.get("model_name"),
        "configured_thresholds": st_metrics.get("configured_thresholds"),
        "proposed_val_calibrated_thresholds": st_metrics.get("proposed_val_calibrated_thresholds"),
        "val_metrics": st_metrics.get("val_metrics"),
        "test_metrics": st_metrics.get("test_metrics"),
        "test_metrics_val_calibrated": st_metrics.get("test_metrics_val_calibrated"),
        "human_validation": st_metrics.get("human_validation"),
    })

    payload = dict(existing)
    payload.update({
        "seed": 42,
        "db_counts": db_counts,
        "dataset": ds_merged,
        "difficulty_classifier": stage4_meta.get("difficulty") or {},
        "sentence_transformer_evaluator": st_merged,
    })
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def verify_consistency() -> bool:
    if not METRICS_PATH.exists():
        print(f"FAIL: Missing {METRICS_PATH}")
        return False

    expected = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    exp_db = expected.get("db_counts") or {}
    live_db = collect_live_db_counts()

    mismatches = []
    for k in (
        "users_total",
        "users_example_domain",
        "interviews_total",
        "questions_total",
        "questions_active",
        "questions_inactive",
        "ml_models_active",
        "active_model_keys",
        "roles_active",
    ):
        if live_db.get(k) != exp_db.get(k):
            mismatches.append(f"{k}: live={live_db.get(k)} != metrics.json={exp_db.get(k)}")

    if live_db.get("users_example_domain", 0) != 0:
        mismatches.append(f"users_example_domain must be 0, got {live_db.get('users_example_domain')}")

    if mismatches:
        print("FAIL: DB vs reports/metrics.json mismatch:")
        for m in mismatches:
            print("  -", m)
        return False

    print("PASS: Live DB counts match reports/metrics.json cleanly.")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="Write reports/metrics.json from live DB + eval JSONs")
    args = parser.parse_args()

    if args.write:
        write_metrics_json()
        print(f"Wrote {METRICS_PATH}")
    ok = verify_consistency()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
