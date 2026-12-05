"""
Phase 2: Re-runnable Dataset Statistics & Data Dictionary Generator.
Computes all EDA, skewness, IQR outlier, duplicate, provenance, and class/domain/role/split counts
directly from ml/ml_pipeline/clean_technical_dataset.csv (random_state=42) and updates:
  - reports/data_dictionary.csv (all 13 columns)
  - reports/metrics.json (single source of truth)
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import skew

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
DATA_DICT_CSV = ROOT / "reports" / "data_dictionary.csv"
METRICS_JSON = ROOT / "reports" / "metrics.json"

COLUMN_DESCRIPTIONS = {
    "question_id": "Deterministic unique identifier (source prefix + SHA-256 hash prefix)",
    "question": "Original technical interview question text",
    "question_clean": "Normalized lowercase whitespace-cleaned question text for ML",
    "ideal_answer": "Reference technical answer (stored backend-only, never leaked to candidate UI)",
    "domain_category": "Rule-tagged technical domain across 10 categories (config/taxonomy_rules.yaml)",
    "role": "Rule-tagged target job role mapped to the 6 official UI roles",
    "skills": "Rule-tagged primary technical skill",
    "weak_difficulty": "Rule-based heuristic difficulty target (easy, medium, hard)",
    "source_dataset": "Origin Hugging Face dataset repository identifier",
    "source_license": "Dataset license reported in Hugging Face metadata (MIT, Apache-2.0, or unspecified)",
    "split": "Leakage-free stratified 70/15/15 split assignment (train, val, test)",
    "is_weak_label": "Boolean flag indicating difficulty label is rule-based weak heuristic (True)",
    "difficulty_source": "Origin tag for difficulty label (weak_heuristic)",
}


def build_data_dictionary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in df.columns:
        miss_pct = round(float(df[col].isna().mean() * 100.0), 4)
        ex = str(df[col].dropna().iloc[0]) if df[col].notna().any() else ""
        if len(ex) > 90:
            ex = ex[:87] + "..."
        rows.append({
            "name": col,
            "dtype": str(df[col].dtype),
            "description": COLUMN_DESCRIPTIONS.get(col, "Dataset column"),
            "example": ex,
            "missing_pct": miss_pct,
        })
    out_df = pd.DataFrame(rows)
    DATA_DICT_CSV.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(DATA_DICT_CSV, index=False, encoding="utf-8")
    return out_df


def compute_all_dataset_metrics(df: pd.DataFrame) -> dict:
    df = df.copy()
    df["q_words"] = df["question"].astype(str).str.split().str.len()
    df["q_chars"] = df["question"].astype(str).str.len()
    df["a_words"] = df["ideal_answer"].astype(str).str.split().str.len()
    df["a_chars"] = df["ideal_answer"].astype(str).str.len()

    length_cols = ["q_words", "q_chars", "a_words", "a_chars"]
    avg_lengths = {c: round(float(df[c].mean()), 4) for c in length_cols}
    skewness = {c: round(float(skew(df[c])), 4) for c in length_cols}

    outliers_iqr = {}
    for c in length_cols:
        s = df[c]
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        lo = q1 - 1.5 * iqr
        hi = q3 + 1.5 * iqr
        cnt = int(((s < lo) | (s > hi)).sum())
        outliers_iqr[c] = {
            "q1": round(q1, 2),
            "q3": round(q3, 2),
            "iqr": round(iqr, 2),
            "lower_fence": round(lo, 2),
            "upper_fence": round(hi, 2),
            "outlier_count": cnt,
            "outlier_pct": round(cnt * 100.0 / len(df), 2),
        }

    missing_values = {
        c: {"count": int(df[c].isna().sum()), "pct": round(float(df[c].isna().mean() * 100.0), 4)}
        for c in COLUMN_DESCRIPTIONS.keys()
        if c in df.columns
    }

    tr_q = set(df[df["split"] == "train"]["question_clean"].astype(str))
    va_q = set(df[df["split"] == "val"]["question_clean"].astype(str))
    te_q = set(df[df["split"] == "test"]["question_clean"].astype(str))
    duplicate_checks = {
        "total_rows": int(len(df)),
        "exact_clean_duplicates": int(df["question_clean"].duplicated().sum()),
        "exact_id_duplicates": int(df["question_id"].duplicated().sum()),
        "cross_split_text_overlap": int(len(tr_q & va_q) + len(tr_q & te_q) + len(va_q & te_q)),
    }

    patterns = [
        (r"^What is the role of .+\?$", "What is the role of X?"),
        (r"^Explain the concept of .+\.$", "Explain the concept of X."),
        (r"^How does .+ support .+\?$", "How does X support Y?"),
        (r"^What is the purpose of .+\?$", "What is the purpose of X?"),
        (r"^How do .+ (?:enhance|improve|ensure|impact|handle) .+\?$", "How do/does X enhance/improve/ensure Y?"),
        (r"^What are the (?:key |main )?(?:benefits|challenges|advantages|components) of .+\?$", "What are the benefits/challenges of X?"),
    ]
    templated_mask = pd.Series(False, index=df.index)
    pat_counts = {}
    for pat, label in patterns:
        m = df["question"].astype(str).str.match(pat, case=False)
        pat_counts[label] = int(m.sum())
        templated_mask = templated_mask | m
    buzz_m = df["question"].astype(str).str.contains(
        r"automation workflow|anomaly detection|predictive analytics|security control",
        case=False,
        regex=True,
    )
    pat_counts["security_automation_template"] = int(buzz_m.sum())
    templated_mask = templated_mask | buzz_m

    return {
        "n_columns": int(len(COLUMN_DESCRIPTIONS)),
        "class_counts": {str(k): int(v) for k, v in df["weak_difficulty"].value_counts().items()},
        "domain_counts": {str(k): int(v) for k, v in df["domain_category"].value_counts().items()},
        "role_counts": {str(k): int(v) for k, v in df["role"].value_counts().items()},
        "skill_counts": {str(k): int(v) for k, v in df["skills"].value_counts().items()},
        "split_counts": {str(k): int(v) for k, v in df["split"].value_counts().items()},
        "avg_lengths": avg_lengths,
        "missing_values": missing_values,
        "duplicate_checks": duplicate_checks,
        "skewness": skewness,
        "outliers_iqr": outliers_iqr,
        "provenance_templated": {
            "total_templated_union": int(templated_mask.sum()),
            "sum_of_overlapping_patterns": int(sum(pat_counts.values())),
            "overlap_count": int(sum(pat_counts.values()) - int(templated_mask.sum())),
            "pct_of_clean_dataset": round(float(templated_mask.mean() * 100.0), 2),
            "pattern_counts": pat_counts,
        },
    }


def main():
    df = pd.read_csv(CLEAN_CSV)
    dd = build_data_dictionary(df)
    ds_stats = compute_all_dataset_metrics(df)

    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics.setdefault("dataset", {}).update(ds_stats)
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"Wrote {DATA_DICT_CSV} ({len(dd)} columns)")
    print(f"Updated {METRICS_JSON} with Phase 2 dataset statistics.")


if __name__ == "__main__":
    main()
