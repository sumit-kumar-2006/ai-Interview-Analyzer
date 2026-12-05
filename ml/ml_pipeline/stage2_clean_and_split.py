"""
STAGE 2: Clean and Split (Technical-Only, 1,806 Original Internal Curated Dataset)
- Loads ONLY the 1,806 original rows from ml/datasets/qa/{train,val,test}.jsonl
- Removes exact duplicates and near-duplicates (TF-IDF cosine >= 0.85) BEFORE splitting
- Groups near-duplicate clusters so none cross splits
- Stratified 70/15/15 split (seed=42)
- Saves split IDs to ml/ml_pipeline/split_ids.json & clean_technical_dataset.csv
- Updates MySQL `questions` is_active / split flags (fixes "What is overfitting in machine learning?")
- Fits vectorizer on TRAIN only and verifies max cross-split cosine < 0.85
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split

ROOT = Path(r"d:\AI-Interview-Analyzer")
sys.path.insert(0, str(ROOT))

from backend.app.database import SessionLocal
from backend.app.models import Question
from ml.ml_pipeline.prepare_unified_dataset import assign_weak_difficulty
from ml.ml_pipeline.question_selector import auto_label_question
from ml.ml_pipeline.text_utils import clean_ml_text

SEED = 42
NEAR_DUP_THRESHOLD = 0.85
OUT_DIR = ROOT / "ml" / "ml_pipeline"
SPLIT_IDS_PATH = OUT_DIR / "split_ids.json"
CLEAN_CSV_PATH = OUT_DIR / "clean_technical_dataset.csv"
SUMMARY_PATH = OUT_DIR / "stage2_split_summary.json"


def load_original_1806() -> pd.DataFrame:
    prep_df = pd.read_csv(OUT_DIR / "prepared_dataset.csv")
    assert len(prep_df) == 1806, f"Expected 1806 original rows, found {len(prep_df)}"

    records = []
    for _, row in prep_df.iterrows():
        q = str(row["question"] or "").strip()
        a = str(row["answer"] or "").strip()
        rid = str(row["record_id"]).strip()
        src_ds = str(row["source_dataset"]).strip()
        meta = auto_label_question(q, a)
        diff = assign_weak_difficulty(q, a, "technical")
        records.append({
            "question_id": rid,
            "question": q,
            "question_clean": clean_ml_text(q),
            "ideal_answer": a,
            "domain_category": meta["category"],
            "role": meta["role"],
            "skills": meta["skill"],
            "weak_difficulty": diff,
            "source_dataset": src_ds,
            "source_license": "Internal Curated Dataset (unverified origin)",
        })
    return pd.DataFrame(records)


def main() -> Dict:
    df = load_original_1806()
    raw_count = len(df)

    # 1. Exact duplicate removal BEFORE splitting
    exact_removed_ids: List[str] = []
    seen_clean: Dict[str, str] = {}
    keep_mask_exact = []
    for _, r in df.iterrows():
        qc = r["question_clean"]
        if qc in seen_clean:
            keep_mask_exact.append(False)
            exact_removed_ids.append(r["question_id"])
        else:
            seen_clean[qc] = r["question_id"]
            keep_mask_exact.append(True)
    df_no_exact = df[keep_mask_exact].reset_index(drop=True)

    # 2. Near-duplicate clustering (TF-IDF cosine >= 0.85) BEFORE splitting
    vec_dedup = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")
    mat_dedup = vec_dedup.fit_transform(df_no_exact["question_clean"].tolist())
    sims = cosine_similarity(mat_dedup)
    n = len(df_no_exact)

    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    for i in range(n):
        for j in range(i + 1, n):
            if sims[i, j] >= NEAR_DUP_THRESHOLD:
                union(i, j)

    # Keep earliest canonical representative per cluster
    clusters: Dict[int, List[int]] = {}
    for i in range(n):
        clusters.setdefault(find(i), []).append(i)

    kept_indices: List[int] = []
    near_dup_removed_ids: List[str] = []
    near_dup_pairs_sample: List[Tuple[str, str, float]] = []
    for root_idx, members in sorted(clusters.items()):
        canon = members[0]
        kept_indices.append(canon)
        for dup_idx in members[1:]:
            near_dup_removed_ids.append(df_no_exact.loc[dup_idx, "question_id"])
            if len(near_dup_pairs_sample) < 10:
                near_dup_pairs_sample.append((
                    df_no_exact.loc[canon, "question"],
                    df_no_exact.loc[dup_idx, "question"],
                    round(float(sims[canon, dup_idx]), 4),
                ))

    clean_df = df_no_exact.iloc[sorted(kept_indices)].reset_index(drop=True)

    # 3. Stratified 70 / 15 / 15 split (seed=42)
    strat_key = clean_df["domain_category"] + "__" + clean_df["weak_difficulty"]
    vc = strat_key.value_counts()
    rare = set(vc[vc < 4].index)
    strat_col = np.where(strat_key.isin(rare), clean_df["domain_category"], strat_key)

    idx_all = np.arange(len(clean_df))
    idx_train, idx_temp = train_test_split(
        idx_all, test_size=0.30, random_state=SEED, stratify=strat_col
    )
    strat_temp = strat_col[idx_temp]
    vc_temp = pd.Series(strat_temp).value_counts()
    rare_t = set(vc_temp[vc_temp < 2].index)
    strat_temp_safe = np.where(pd.Series(strat_temp).isin(rare_t), clean_df.iloc[idx_temp]["domain_category"], strat_temp)

    idx_val, idx_test = train_test_split(
        idx_temp, test_size=0.50, random_state=SEED, stratify=strat_temp_safe
    )

    split_arr = np.empty(len(clean_df), dtype=object)
    split_arr[idx_train] = "train"
    split_arr[idx_val] = "val"
    split_arr[idx_test] = "test"
    clean_df["split"] = split_arr

    # 4. Fit TF-IDF strictly on TRAIN only to verify zero cross-split leakage
    vec_train = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")
    tr_texts = clean_df[clean_df["split"] == "train"]["question_clean"].tolist()
    tr_mat = vec_train.fit_transform(tr_texts)
    va_mask = (clean_df["split"] == "val").values
    te_mask = (clean_df["split"] == "test").values
    va_mat = vec_train.transform(clean_df[va_mask]["question_clean"].tolist())
    te_mat = vec_train.transform(clean_df[te_mask]["question_clean"].tolist())

    # If a pair crosses >= 0.85 under train-only IDF weights, remove the val/test duplicate so zero leak occurs
    drop_leak_idxs = set()
    va_indices = np.where(va_mask)[0]
    te_indices = np.where(te_mask)[0]
    sim_tr_va = cosine_similarity(tr_mat, va_mat)
    for j in range(sim_tr_va.shape[1]):
        if sim_tr_va[:, j].max() >= NEAR_DUP_THRESHOLD:
            drop_leak_idxs.add(int(va_indices[j]))
            near_dup_removed_ids.append(clean_df.loc[int(va_indices[j]), "question_id"])
    sim_tr_te = cosine_similarity(tr_mat, te_mat)
    for j in range(sim_tr_te.shape[1]):
        if sim_tr_te[:, j].max() >= NEAR_DUP_THRESHOLD:
            drop_leak_idxs.add(int(te_indices[j]))
            near_dup_removed_ids.append(clean_df.loc[int(te_indices[j]), "question_id"])
    sim_va_te = cosine_similarity(va_mat, te_mat)
    for j in range(sim_va_te.shape[1]):
        if sim_va_te[:, j].max() >= NEAR_DUP_THRESHOLD and int(te_indices[j]) not in drop_leak_idxs:
            drop_leak_idxs.add(int(te_indices[j]))
            near_dup_removed_ids.append(clean_df.loc[int(te_indices[j]), "question_id"])

    if drop_leak_idxs:
        clean_df = clean_df.drop(index=list(drop_leak_idxs)).reset_index(drop=True)
        tr_mat = vec_train.fit_transform(clean_df[clean_df["split"] == "train"]["question_clean"].tolist())
        va_mat = vec_train.transform(clean_df[clean_df["split"] == "val"]["question_clean"].tolist())
        te_mat = vec_train.transform(clean_df[clean_df["split"] == "test"]["question_clean"].tolist())

    max_tr_va = float(cosine_similarity(tr_mat, va_mat).max())
    max_tr_te = float(cosine_similarity(tr_mat, te_mat).max())
    max_va_te = float(cosine_similarity(va_mat, te_mat).max())
    assert max_tr_va < NEAR_DUP_THRESHOLD and max_tr_te < NEAR_DUP_THRESHOLD and max_va_te < NEAR_DUP_THRESHOLD

    # 5. Save split IDs and clean CSV
    split_ids = {
        "seed": SEED,
        "near_dup_threshold": NEAR_DUP_THRESHOLD,
        "train": clean_df[clean_df["split"] == "train"]["question_id"].tolist(),
        "val": clean_df[clean_df["split"] == "val"]["question_id"].tolist(),
        "test": clean_df[clean_df["split"] == "test"]["question_id"].tolist(),
        "removed_exact_ids": exact_removed_ids,
        "removed_near_dup_ids": near_dup_removed_ids,
    }
    SPLIT_IDS_PATH.write_text(json.dumps(split_ids, indent=2), encoding="utf-8")
    clean_df.to_csv(CLEAN_CSV_PATH, index=False, encoding="utf-8")

    # 6. Update MySQL `questions` is_active & split (keeping all 1,806 rows, deactivating duplicates)
    q_split_map = dict(zip(clean_df["question_id"], clean_df["split"]))
    clean_text_split_map = dict(zip(clean_df["question_clean"], clean_df["split"]))
    removed_set = set(exact_removed_ids) | set(near_dup_removed_ids)

    db = SessionLocal()
    try:
        db_qs = db.query(Question).all()
        activated = 0
        deactivated = 0
        overfitting_rows = []
        seen_clean_db = set()
        for q in db_qs:
            sid = str(q.source_id)
            qc = clean_ml_text(q.question_text or "")
            if sid in q_split_map or (qc in clean_text_split_map and qc not in seen_clean_db):
                q.is_active = 1
                q.split = q_split_map.get(sid) or clean_text_split_map[qc]
                seen_clean_db.add(qc)
                activated += 1
            else:
                q.is_active = 0
                q.split = "duplicate_removed"
                deactivated += 1
            if "overfitting in machine learning" in (q.question_text or "").lower():
                overfitting_rows.append({"id": q.id, "source_id": sid, "is_active": q.is_active, "split": q.split})
        db.commit()
    finally:
        db.close()

    summary = {
        "seed": SEED,
        "raw_original_count": raw_count,
        "exact_duplicates_removed": len(exact_removed_ids),
        "near_duplicates_removed": len(near_dup_removed_ids),
        "total_duplicates_removed": len(exact_removed_ids) + len(near_dup_removed_ids),
        "clean_unique_count": len(clean_df),
        "splits": {
            "train": int((clean_df["split"] == "train").sum()),
            "val": int((clean_df["split"] == "val").sum()),
            "test": int((clean_df["split"] == "test").sum()),
        },
        "max_cross_split_tfidf_cosine_train_fit": {
            "train_val": round(max_tr_va, 4),
            "train_test": round(max_tr_te, 4),
            "val_test": round(max_va_te, 4),
        },
        "db_sync": {
            "active_clean_rows": activated,
            "deactivated_duplicate_rows": deactivated,
            "overfitting_rows_in_db": overfitting_rows,
        },
        "near_dup_examples": near_dup_pairs_sample[:5],
        "artifacts": {
            "split_ids": str(SPLIT_IDS_PATH),
            "clean_csv": str(CLEAN_CSV_PATH),
        },
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
