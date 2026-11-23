"""
================================================================================
PHASE A: LEAK-FREE DATA PREPARATION
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Loads all question/answer pairs from ml/datasets/processed/*.csv and any
external files in ml/datasets/external/*.
- Deduplicates exact and near-duplicate questions.
- Partitions questions using GroupShuffleSplit on question text to ensure zero
  question overlap between splits.
- Retains academic_val and academic_test as the final untouched test split
  (never used for hyperparameter tuning).
- Validates that train, val, and test question sets are 100% disjoint.
- Saves split identifiers and metadata to ml/ml_pipeline/splits.json.
- Exports ml/ml_pipeline/prepared_dataset.csv for downstream training pipelines.
"""

import os
import sys
import glob
import json
import re
import hashlib
from typing import Dict, List, Tuple, Any, Set
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

# Ensure repository root is on sys.path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

OUTPUT_DIR = os.path.join(REPO_ROOT, "ml", "ml_pipeline")
SPLITS_JSON_PATH = os.path.join(OUTPUT_DIR, "splits.json")
PREPARED_CSV_PATH = os.path.join(OUTPUT_DIR, "prepared_dataset.csv")


def normalize_text_for_dedup(text: str) -> str:
    """Normalize text to catch case/punctuation near-duplicates."""
    if not text:
        return ""
    t = str(text).lower().strip()
    t = re.sub(r'[^\w\s]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


def compute_record_id(source_dataset: str, q_text: str, a_text: str) -> str:
    """Deterministic, collision-resistant record ID."""
    norm_q = normalize_text_for_dedup(q_text)
    norm_a = normalize_text_for_dedup(a_text)
    fp = hashlib.sha256(f"{norm_q}||{norm_a}".encode("utf-8")).hexdigest()[:14]
    clean_ds = re.sub(r'[^a-zA-Z0-9_]', '_', source_dataset)
    return f"{clean_ds}_{fp}"


def load_raw_dataset_records(processed_dir: str = "ml/datasets/processed",
                             external_dir: str = "ml/datasets/external") -> pd.DataFrame:
    """
    Loads records from processed/*.csv and external/*.csv|json.
    Excludes leaked target columns (target_score, target_label, target_class).
    """
    full_processed = os.path.join(REPO_ROOT, processed_dir)
    full_external = os.path.join(REPO_ROOT, external_dir)

    all_records: List[Dict[str, Any]] = []

    # 1. Load processed CSV files (train_processed.csv, val_processed.csv, test_processed.csv)
    processed_files = sorted(glob.glob(os.path.join(full_processed, "*.csv")))
    for fp in processed_files:
        fname = os.path.basename(fp)
        df = pd.read_csv(fp)
        
        # Derive canonical source dataset name
        if "train" in fname:
            source_ds = "academic_train"
        elif "val" in fname:
            source_ds = "academic_val"
        elif "test" in fname:
            source_ds = "academic_test"
        else:
            source_ds = os.path.splitext(fname)[0]

        for _, row in df.iterrows():
            q = str(row.get("question") or "").strip()
            a = str(row.get("answer") or "").strip()
            if not q or not a:
                continue
            all_records.append({
                "question": q,
                "answer": a,
                "source_dataset": source_ds,
                "source_file": fname
            })

    # 2. Load any external files if present
    if os.path.exists(full_external):
        ext_files = sorted(glob.glob(os.path.join(full_external, "*.csv"))) + \
                    sorted(glob.glob(os.path.join(full_external, "*.json"))) + \
                    sorted(glob.glob(os.path.join(full_external, "*.jsonl")))
        for ef in ext_files:
            fname = os.path.basename(ef)
            source_ds = f"external_{os.path.splitext(fname)[0]}"
            if ef.endswith(".csv"):
                edf = pd.read_csv(ef)
                col_map = {c.strip().lower(): c for c in edf.columns}
                if "question" in col_map and "answer" in col_map:
                    q_col, a_col = col_map["question"], col_map["answer"]
                    for _, row in edf.iterrows():
                        q = str(row.get(q_col) or "").strip()
                        a = str(row.get(a_col) or "").strip()
                        if q and a:
                            all_records.append({
                                "question": q,
                                "answer": a,
                                "source_dataset": source_ds,
                                "source_file": fname
                            })
            elif ef.endswith((".json", ".jsonl")):
                with open(ef, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        items = json.loads(content) if content.startswith("[") else [json.loads(line) for line in content.splitlines() if line.strip()]
                        for item in items:
                            q = str(item.get("question") or "").strip()
                            a = str(item.get("answer") or "").strip()
                            if q and a:
                                all_records.append({
                                    "question": q,
                                    "answer": a,
                                    "source_dataset": source_ds,
                                    "source_file": fname
                                })

    raw_df = pd.DataFrame(all_records)
    return raw_df


def prepare_leak_free_splits(seed: int = 42, val_size: float = 0.20) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Prepares leak-free, disjoint question splits:
    - Retains academic_val and academic_test strictly as untouched test sets.
    - Uses GroupShuffleSplit on normalized question text to partition active pool into train and val.
    - Validates disjointness with assertions.
    """
    raw_df = load_raw_dataset_records()
    total_raw = len(raw_df)

    # Clean & Deduplicate
    raw_df["norm_q"] = raw_df["question"].apply(normalize_text_for_dedup)
    raw_df["record_id"] = [
        compute_record_id(r["source_dataset"], r["question"], r["answer"])
        for _, r in raw_df.iterrows()
    ]

    # Deduplicate exact question-answer pairs
    dedup_df = raw_df.drop_duplicates(subset=["norm_q", "answer"]).copy()
    dedup_df = dedup_df.reset_index(drop=True)
    total_dedup = len(dedup_df)

    # Separate into:
    # 1. Untouched Test Set (academic_val + academic_test)
    untouched_mask = dedup_df["source_dataset"].isin(["academic_val", "academic_test"])
    test_df = dedup_df[untouched_mask].copy()
    test_df["split"] = "test"

    # 2. Active Training/Tuning Pool (academic_train + any external)
    active_df = dedup_df[~untouched_mask].copy().reset_index(drop=True)

    # GroupShuffleSplit on normalized question text
    gss = GroupShuffleSplit(n_splits=1, test_size=val_size, random_state=seed)
    train_idx, val_idx = next(gss.split(active_df, groups=active_df["norm_q"]))

    train_df = active_df.iloc[train_idx].copy()
    train_df["split"] = "train"

    val_df = active_df.iloc[val_idx].copy()
    val_df["split"] = "val"

    # Combine into unified dataset
    combined_df = pd.concat([train_df, val_df, test_df], ignore_index=True)

    # ------------------------------------------------------------------------
    # STRICT DISJOINTNESS VERIFICATION & ASSERTIONS
    # ------------------------------------------------------------------------
    train_questions: Set[str] = set(train_df["norm_q"])
    val_questions: Set[str] = set(val_df["norm_q"])
    test_questions: Set[str] = set(test_df["norm_q"])

    train_val_overlap = train_questions.intersection(val_questions)
    train_test_overlap = train_questions.intersection(test_questions)
    val_test_overlap = val_questions.intersection(test_questions)

    assert len(train_val_overlap) == 0, f"DATA LEAKAGE: {len(train_val_overlap)} questions overlap between train and val: {list(train_val_overlap)[:3]}"
    assert len(train_test_overlap) == 0, f"DATA LEAKAGE: {len(train_test_overlap)} questions overlap between train and test: {list(train_test_overlap)[:3]}"
    assert len(val_test_overlap) == 0, f"DATA LEAKAGE: {len(val_test_overlap)} questions overlap between val and test: {list(val_test_overlap)[:3]}"

    total_split_records = len(train_df) + len(val_df) + len(test_df)
    assert total_split_records == total_dedup, f"Record count mismatch: {total_split_records} != {total_dedup}"

    # Build metadata dictionary
    metadata = {
        "status": "VERIFIED_DISJOINT",
        "random_seed": seed,
        "val_size": val_size,
        "total_raw_records": total_raw,
        "total_dedup_records": total_dedup,
        "train_count": len(train_df),
        "val_count": len(val_df),
        "test_count": len(test_df),
        "train_val_overlap_count": len(train_val_overlap),
        "train_test_overlap_count": len(train_test_overlap),
        "val_test_overlap_count": len(val_test_overlap),
        "untouched_test_datasets": ["academic_val", "academic_test"],
        "train_ids": train_df["record_id"].tolist(),
        "val_ids": val_df["record_id"].tolist(),
        "test_ids": test_df["record_id"].tolist()
    }

    return combined_df, metadata


def save_splits(combined_df: pd.DataFrame, metadata: Dict[str, Any]):
    """Persist prepared dataset and splits metadata."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(SPLITS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved splits metadata to: {SPLITS_JSON_PATH}")

    # Export prepared dataset CSV with strictly clean feature columns (no target leakage)
    export_cols = ["record_id", "question", "answer", "source_dataset", "source_file", "split"]
    combined_df[export_cols].to_csv(PREPARED_CSV_PATH, index=False)
    print(f"Saved prepared dataset to:  {PREPARED_CSV_PATH}")


def run():
    print("=" * 80)
    print("PHASE A: LEAK-FREE DATA PREPARATION")
    print("=" * 80)
    combined_df, metadata = prepare_leak_free_splits()
    save_splits(combined_df, metadata)

    print("\nSplit Distribution:")
    print(f"  • Train: {metadata['train_count']} questions ({metadata['train_count']/metadata['total_dedup_records']*100:.1f}%)")
    print(f"  • Val:   {metadata['val_count']} questions ({metadata['val_count']/metadata['total_dedup_records']*100:.1f}%) [dev/tuning only]")
    print(f"  • Test:  {metadata['test_count']} questions ({metadata['test_count']/metadata['total_dedup_records']*100:.1f}%) [untouched evaluation]")
    print(f"  • Train/Val/Test Overlap: 0 questions (100% disjoint guaranteed)")
    print("=" * 80)


if __name__ == "__main__":
    run()
