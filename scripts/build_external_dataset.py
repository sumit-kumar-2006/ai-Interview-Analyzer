"""
Builds the clean technical dataset strictly from accepted Hugging Face datasets:
  - Vineeshsuiii/Software_Engineering_interview_datasets (Correctness == 'Correct')
  - shimogerald/interview-coach-dataset (MIT)
  - juasdexter/interview_questions (Apache-2.0)

Performs quality/non-technical/empty/broken filtering + cross-dataset TF-IDF >= 0.85 deduplication,
saves data/audit/question_audit.csv with reasons, tags role/domain/skill from config/taxonomy_rules.yaml,
assigns rule-based weak_difficulty labels, splits 70/15/15 (seed=42), and loads active rows into MySQL.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.database import SessionLocal, engine
from backend.app import models
from ml.ml_pipeline.prepare_unified_dataset import assign_weak_difficulty
from ml.ml_pipeline.text_utils import clean_ml_text

EXT_DIR = ROOT / "data" / "external"
AUDIT_CSV = ROOT / "data" / "audit" / "question_audit.csv"
TAX_YAML = ROOT / "config" / "taxonomy_rules.yaml"
OUT_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
SPLIT_SUM_JSON = ROOT / "ml" / "ml_pipeline" / "stage2_split_summary.json"
SPLIT_IDS_JSON = ROOT / "ml" / "ml_pipeline" / "split_ids.json"
SPLITS_JSON = ROOT / "ml" / "ml_pipeline" / "splits.json"

BEHAVIORAL_PATTERNS = [
    r"\btell me about yourself\b",
    r"\bgreatest weakness\b",
    r"\bgreatest strength\b",
    r"\bwhy should we hire you\b",
    r"\bsalary expectations?\b",
    r"\bfive years from now\b",
    r"\bwhere do you see yourself\b",
    r"\bconflict with a coworker\b",
    r"\bdescribe a time you failed\b",
    r"\bwhy do you want to work here\b",
    r"\bwork-?life balance\b",
]


def _word_match(text_l: str, kw: str) -> bool:
    if len(kw) <= 3 and kw.isalpha():
        return bool(re.search(rf"\b{re.escape(kw)}\b", text_l))
    return kw in text_l


def _match_taxonomy(text: str, rules: dict, default_val: str) -> str:
    tl = text.lower()
    best_label = default_val
    best_hits = 0
    for label, kws in rules.items():
        if not kws:
            continue
        hits = sum(1 for kw in kws if _word_match(tl, kw.lower()))
        if hits > best_hits:
            best_hits = hits
            best_label = label
    return best_label


def _is_broken_text(q: str, a: str) -> bool:
    ql = q.strip()
    al = a.strip()
    if ql.lower() in {"nan", "none", "null", "n/a", "tbd"} or al.lower() in {"nan", "none", "null", "n/a", "tbd"}:
        return True
    if "???" in ql or "â€™" in ql and len(ql) < 15:
        return True
    if ql.lower() == al.lower():
        return True
    return False


def _is_non_technical(q: str) -> bool:
    ql = q.lower()
    return any(re.search(pat, ql) for pat in BEHAVIORAL_PATTERNS)


def load_raw_candidates() -> list[dict]:
    rows = []

    # 1. Vineeshsuiii/Software_Engineering_interview_datasets (Correctness == 'Correct')
    v_tr = pd.read_csv(EXT_DIR / "vineesh_se" / "train.csv")
    v_te = pd.read_csv(EXT_DIR / "vineesh_se" / "test.csv")
    v_df = pd.concat([v_tr, v_te], ignore_index=True)
    v_corr = v_df[v_df["Correctness"].astype(str).str.strip().str.lower() == "correct"].copy()
    v_corr = v_corr.drop_duplicates(subset=["Question"], keep="first")
    for idx, r in v_corr.iterrows():
        q = "" if pd.isna(r["Question"]) else str(r["Question"]).strip()
        a = "" if pd.isna(r["Answer"]) else str(r["Answer"]).strip()
        rows.append({
            "source_dataset": "Vineeshsuiii/Software_Engineering_interview_datasets",
            "source_license": "Not specified in HF card",
            "source_tag": "vineesh_se",
            "question": q,
            "ideal_answer": a,
            "hint_lang": "",
            "hint_level": "",
        })

    # 2. shimogerald/interview-coach-dataset (MIT)
    s_df = pd.read_csv(EXT_DIR / "shimogerald_coach" / "parsed_qa.csv")
    for idx, r in s_df.iterrows():
        q = "" if pd.isna(r["question"]) else str(r["question"]).strip()
        a = "" if pd.isna(r["ideal_answer"]) else str(r["ideal_answer"]).strip()
        rows.append({
            "source_dataset": "shimogerald/interview-coach-dataset",
            "source_license": "MIT",
            "source_tag": "shimogerald_coach",
            "question": q,
            "ideal_answer": a,
            "hint_lang": "",
            "hint_level": "",
        })

    # 3. juasdexter/interview_questions (Apache-2.0)
    j_df = pd.read_csv(EXT_DIR / "juasdexter_iq" / "train.csv")
    for idx, r in j_df.iterrows():
        q = "" if pd.isna(r["question"]) else str(r["question"]).strip()
        a = "" if pd.isna(r["answer"]) else str(r["answer"]).strip()
        rows.append({
            "source_dataset": "juasdexter/interview_questions",
            "source_license": "Apache-2.0",
            "source_tag": "juasdexter_iq",
            "question": q,
            "ideal_answer": a,
            "hint_lang": "" if pd.isna(r.get("language")) else str(r.get("language")).strip(),
            "hint_level": "" if pd.isna(r.get("level")) else str(r.get("level")).strip(),
        })

    return rows


def main():
    tax = yaml.safe_load(TAX_YAML.read_text(encoding="utf-8"))
    raw_rows = load_raw_candidates()
    print(f"Total raw accepted rows (before cleaning): {len(raw_rows)}")

    audit_rows = []
    stage1_kept = []

    for r in raw_rows:
        q = r["question"]
        a = r["ideal_answer"]
        if len(q) < 10 or len(a) < 15:
            audit_rows.append({**r, "status": "REMOVED", "reason": "empty_or_null_qa"})
            continue
        if _is_broken_text(q, a):
            audit_rows.append({**r, "status": "REMOVED", "reason": "broken_or_unusable_text"})
            continue
        if _is_non_technical(q):
            audit_rows.append({**r, "status": "REMOVED", "reason": "non_technical_or_behavioral"})
            continue
        stage1_kept.append(r)

    # Exact & TF-IDF >= 0.85 deduplication (including across different datasets)
    seen_norm = set()
    exact_unique = []
    for r in stage1_kept:
        norm_q = clean_ml_text(r["question"])
        if norm_q in seen_norm:
            audit_rows.append({**r, "status": "REMOVED", "reason": "duplicate_exact_or_tfidf_ge_0.85"})
            continue
        seen_norm.add(norm_q)
        exact_unique.append(r)

    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, lowercase=True, strip_accents="unicode")
    X_all = vec.fit_transform([r["question"] for r in exact_unique])
    sim_mat = cosine_similarity(X_all)
    np.fill_diagonal(sim_mat, 0.0)

    dropped_idx = set()
    kept_rows = []
    for i, r in enumerate(exact_unique):
        if i in dropped_idx:
            continue
        kept_rows.append(r)
        dups = np.where(sim_mat[i] >= 0.85)[0]
        for j in dups:
            if j > i and j not in dropped_idx:
                dropped_idx.add(j)
                audit_rows.append({**exact_unique[j], "status": "REMOVED", "reason": "duplicate_exact_or_tfidf_ge_0.85"})

    for r in kept_rows:
        audit_rows.append({**r, "status": "KEPT", "reason": "clean_technical_qa"})

    AUDIT_CSV.parent.mkdir(parents=True, exist_ok=True)
    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(AUDIT_CSV, index=False)

    print("\n=== AUDIT SUMMARY ===")
    print(audit_df.groupby(["status", "reason"]).size().to_string())
    removed_df = audit_df[audit_df["status"] == "REMOVED"]
    for reason, grp in removed_df.groupby("reason"):
        print(f"\n--- Removed Reason: {reason} (count={len(grp)}) ---")
        for _, row in grp.head(20).iterrows():
            print(f"  [{row['source_tag']}] Q: {str(row['question'])[:100]} | A: {str(row['ideal_answer'])[:60]}")

    # Tag Role, Domain, Skill, and Weak Difficulty
    clean_records = []
    for idx, r in enumerate(kept_rows):
        combined_text = f"{r['hint_lang']} {r['question']} {r['ideal_answer']}"
        role = _match_taxonomy(combined_text, tax["role_keyword_rules"], "Software Engineer")
        domain = _match_taxonomy(combined_text, tax["domain_keyword_rules"], "Software Engineering & Architecture")
        skill = _match_taxonomy(combined_text, tax["skill_keyword_rules"], "Software Engineering")
        w_diff = assign_weak_difficulty(r["question"], r["ideal_answer"], domain)
        h = hashlib.sha1(f"{r['source_tag']}::{r['question']}".encode("utf-8")).hexdigest()[:14]
        qid = f"ext_{r['source_tag']}_{h}"
        clean_records.append({
            "question_id": qid,
            "question": r["question"],
            "question_clean": clean_ml_text(r["question"]),
            "ideal_answer": r["ideal_answer"],
            "domain_category": domain,
            "role": role,
            "skills": skill,
            "weak_difficulty": w_diff,
            "source_dataset": r["source_dataset"],
            "source_license": r["source_license"],
            "is_weak_label": True,
            "difficulty_source": "weak_heuristic",
        })

    df = pd.DataFrame(clean_records)
    # Stratified 70/15/15 split (seed=42)
    idx_all = np.arange(len(df))
    y_strat = df["weak_difficulty"].values
    idx_tr, idx_tmp = train_test_split(idx_all, test_size=0.30, random_state=42, stratify=y_strat)
    idx_va, idx_te = train_test_split(idx_tmp, test_size=0.50, random_state=42, stratify=y_strat[idx_tmp])

    split_col = np.empty(len(df), dtype=object)
    split_col[idx_tr] = "train"
    split_col[idx_va] = "val"
    split_col[idx_te] = "test"
    df["split"] = split_col

    # Cross-split cosine check (fit on train only) — remove any val/test row >= 0.85 against train or val
    vec_tr = TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, lowercase=True, strip_accents="unicode")
    X_tr = vec_tr.fit_transform(df.loc[df["split"] == "train", "question"])
    X_va = vec_tr.transform(df.loc[df["split"] == "val", "question"])
    X_te = vec_tr.transform(df.loc[df["split"] == "test", "question"])

    drop_qids = set()
    va_indices = df.index[df["split"] == "val"].tolist()
    te_indices = df.index[df["split"] == "test"].tolist()
    sim_tr_va = cosine_similarity(X_tr, X_va)
    for col_i, df_i in enumerate(va_indices):
        if sim_tr_va[:, col_i].max() >= 0.85:
            drop_qids.add(df.loc[df_i, "question_id"])
    sim_tr_te = cosine_similarity(X_tr, X_te)
    for col_i, df_i in enumerate(te_indices):
        if sim_tr_te[:, col_i].max() >= 0.85:
            drop_qids.add(df.loc[df_i, "question_id"])
    if drop_qids:
        for df_i in df.index[df["question_id"].isin(drop_qids)]:
            audit_rows.append({
                "source_dataset": df.loc[df_i, "source_dataset"],
                "source_tag": "cross_split",
                "question": df.loc[df_i, "question"],
                "ideal_answer": df.loc[df_i, "ideal_answer"],
                "hint_lang": "",
                "hint_level": "",
                "status": "REMOVED",
                "reason": "duplicate_exact_or_tfidf_ge_0.85",
            })
        df = df[~df["question_id"].isin(drop_qids)].reset_index(drop=True)
        audit_df = pd.DataFrame(audit_rows)
        audit_df.to_csv(AUDIT_CSV, index=False)
        removed_df = audit_df[audit_df["status"] == "REMOVED"]

    X_tr = vec_tr.fit_transform(df.loc[df["split"] == "train", "question"])
    X_va = vec_tr.transform(df.loc[df["split"] == "val", "question"])
    X_te = vec_tr.transform(df.loc[df["split"] == "test", "question"])

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_CSV, index=False)

    summary = {
        "seed": 42,
        "raw_original_count": len(raw_rows),
        "near_duplicates_removed": int((removed_df["reason"] == "duplicate_exact_or_tfidf_ge_0.85").sum()),
        "other_removed": int((removed_df["reason"] != "duplicate_exact_or_tfidf_ge_0.85").sum()),
        "clean_unique_count": len(df),
        "splits": {
            "train": int((df["split"] == "train").sum()),
            "val": int((df["split"] == "val").sum()),
            "test": int((df["split"] == "test").sum()),
        },
        "source_dataset_counts": df["source_dataset"].value_counts().to_dict(),
        "max_cross_split_tfidf_cosine_train_fit": {
            "train_val": round(float(cosine_similarity(X_tr, X_va).max()), 4),
            "train_test": round(float(cosine_similarity(X_tr, X_te).max()), 4),
            "val_test": round(float(cosine_similarity(X_va, X_te).max()), 4),
        },
    }
    SPLIT_SUM_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    split_ids = {
        sp: df.loc[df["split"] == sp, "question_id"].tolist()
        for sp in ("train", "val", "test")
    }
    SPLIT_IDS_JSON.write_text(json.dumps(split_ids, indent=2), encoding="utf-8")
    SPLITS_JSON.write_text(json.dumps({"seed": 42, **split_ids}, indent=2), encoding="utf-8")
    print("\n=== SPLIT SUMMARY ===")
    print(json.dumps(summary, indent=2))

    # Load into MySQL: retire old internal questions (is_active=0), insert new clean questions (is_active=1)
    db = SessionLocal()
    try:
        db.query(models.Question).update({
            models.Question.is_active: 0,
            models.Question.label_source: "retired_internal_dataset",
        })
        db.flush()

        existing_map = {q.source_id: q for q in db.query(models.Question).all() if q.source_id}
        inserted, updated = 0, 0
        for _, row in df.iterrows():
            uid = row["question_id"]
            if uid in existing_map:
                obj = existing_map[uid]
                obj.category = row["domain_category"]
                obj.difficulty = row["weak_difficulty"].capitalize()
                obj.role = row["role"]
                obj.skill = row["skills"]
                obj.skills = json.dumps([row["skills"]])
                obj.interview_type = "technical"
                obj.question_text = row["question"]
                obj.reference_answer = row["ideal_answer"]
                obj.is_active = 1
                obj.is_weak_label = 1
                obj.difficulty_source = "rule_heuristic"
                obj.label_source = row["source_dataset"]
                obj.source_dataset = row["source_dataset"]
                obj.source_version = "2026-12-05"
                obj.split = row["split"]
                updated += 1
            else:
                obj = models.Question(
                    source_id=uid,
                    category=row["domain_category"],
                    difficulty=row["weak_difficulty"].capitalize(),
                    role=row["role"],
                    skill=row["skills"],
                    skills=json.dumps([row["skills"]]),
                    interview_type="technical",
                    question_text=row["question"],
                    reference_answer=row["ideal_answer"],
                    is_active=1,
                    is_weak_label=1,
                    difficulty_source="rule_heuristic",
                    label_source=row["source_dataset"],
                    source_dataset=row["source_dataset"],
                    source_version="2026-12-05",
                    split=row["split"],
                )
                db.add(obj)
                inserted += 1
        db.commit()
        print(f"\nMySQL Sync Complete: inserted={inserted}, updated={updated}, active_total={db.query(models.Question).filter(models.Question.is_active == 1).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
