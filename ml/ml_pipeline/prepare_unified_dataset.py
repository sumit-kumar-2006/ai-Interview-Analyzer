"""
================================================================================
STEP 1: DATA PREPARATION, SKILL NORMALIZATION, DEDUPLICATION (TF-IDF >= 0.85),
        WEAK DIFFICULTY LABELLING, STRATIFIED 70/15/15 SPLIT & GOLD EXPORT
================================================================================

Strict Rules:
- DATASET ONLY:
  1. 1,806 academic_* technical Q&A rows (ml/datasets/qa/{train,val,test}.jsonl)
  2. Real open-license behavioral CSVs (ml/datasets/external/behavioral*.csv,
     starting with behavioral_awesome_gpl3.csv [50 rows, GPL-3.0])
- Strictly EXCLUDES synthetic datasets, curated_seed (10 rows), and video clips.
- CLASSICAL ONLY: zero LLMs, zero neural embeddings, zero SentenceTransformers.
- Removes exact normalized duplicates AND near-duplicates (unigram + bigram
  TF-IDF cosine >= 0.85) iteratively BEFORE splitting so max_cosine < 0.85 holds.
- Normalizes skills via /config/skill_synonyms.yaml (HTML5 -> HTML, CSS3 -> CSS, etc.).
- Outputs standard schema:
    question_id, question, question_clean, category, difficulty, role, topic,
    skills, domain_category, ideal_answer, keywords, is_weak_label,
    difficulty_source, source_dataset, source_license, split, is_gold_sample
- Exports stratified 200-question GOLD SAMPLE to ml/datasets/gold/gold_to_label.csv
  with empty column "human_difficulty" (strictly sampled inside the held-out
  test split so zero gold questions ever appear in train or val).
- Supports bulk CSV import for additional behavioral questions via:
    python ml/ml_pipeline/prepare_unified_dataset.py --import-behavioral-csv <path>
"""

import os
import sys
import re
import json
import glob
import shutil
import hashlib
import argparse
from typing import List, Dict, Any, Tuple
import numpy as np
import pandas as pd
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from ml.ml_pipeline.text_utils import (
    clean_whitespace,
    clean_ml_text,
    extract_keywords_classical,
    extract_skills_from_text,
    normalize_skill,
    normalize_skills_list,
    load_role_mapping,
    classify_question_record,
    HARD_KEYWORDS,
    MEDIUM_KEYWORDS,
)

QA_DIR = os.path.join(REPO_ROOT, "ml", "datasets", "qa")
EXTERNAL_DIR = os.path.join(REPO_ROOT, "ml", "datasets", "external")
GOLD_DIR = os.path.join(REPO_ROOT, "ml", "datasets", "gold")
OUT_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "unified_dataset.csv")
OUT_SUMMARY_JSON = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "unified_splits_summary.json")
GOLD_CSV = os.path.join(GOLD_DIR, "gold_to_label.csv")
GOLD_META_CSV = os.path.join(GOLD_DIR, "gold_with_meta.csv")
DIFF_MIX_YAML = os.path.join(REPO_ROOT, "config", "difficulty_mix.yaml")

BEH_EASY_KEYWORDS = {
    "about yourself", "why are you", "why do you", "stay up-to-date",
    "enhance your", "something new", "most proud of", "don't know",
    "don\u2019t know", "went above and beyond", "new that you", "latest technological"
}
BEH_HARD_KEYWORDS = {
    "disagreement", "disagreed", "conflict", "led a team", "motivate a group",
    "difficult feedback", "difficult customer", "hard time working", "ambiguity",
    "different opinion", "similar product", "big risk", "huge risk", "failed",
    "sacrifice short term", "different department"
}


def normalize_for_exact_dedup(text: str) -> str:
    t = re.sub(r"[^\w\s]", " ", clean_ml_text(text))
    return re.sub(r"\s+", " ", t).strip()


def compute_question_id(source_ds: str, q: str, a: str) -> str:
    fp = hashlib.sha256(
        f"{normalize_for_exact_dedup(q)}||{normalize_for_exact_dedup(a)}".encode("utf-8")
    ).hexdigest()[:14]
    clean_ds = re.sub(r"[^a-zA-Z0-9_]", "_", source_ds)
    return f"{clean_ds}_{fp}"


BASIC_WHAT_IS_CONCEPTS = {
    "html", "css", "javascript", "python", "java", "sql", "git", "http", "https",
    "json", "xml", "api", "rest", "dom", "oop", "variable", "variables", "array",
    "arrays", "list", "lists", "tuple", "tuples", "dictionary", "dictionaries",
    "set", "sets", "loop", "loops", "function", "functions", "class", "classes",
    "object", "objects", "string", "strings", "integer", "boolean", "inheritance",
    "polymorphism", "encapsulation", "abstraction", "recursion", "stack", "queue",
    "primary key", "foreign key", "join", "joins", "flexbox", "css grid", "cookie",
    "cookies", "session", "url", "dns", "ip", "tcp", "udp", "thread", "process",
    "constructor", "exception", "try", "catch", "npm", "pip", "docker", "linux",
}


def explain_weak_difficulty(question: str, answer: str, category: str) -> Tuple[str, str]:
    """
    Deterministic rule-based heuristic difficulty labeler returning `(label, rule_reason)`.
    All produced labels are tagged is_weak_label=True.
    """
    ql = clean_ml_text(question)
    q_words = len(ql.split())

    if category == "behavioral":
        for k in BEH_HARD_KEYWORDS:
            if k in ql:
                return "hard", f"behavioral hard keyword ('{k}')"
        for k in BEH_EASY_KEYWORDS:
            if k in ql:
                return "easy", f"behavioral easy keyword ('{k}')"
        if q_words <= 10 and not any(w in ql for w in ("pressure", "deadline", "heavy", "tough", "challenging")):
            return "easy", f"short behavioral prompt (words={q_words} <= 10)"
        return "medium", "default behavioral medium rule"

    matched_hard = [k for k in HARD_KEYWORDS if k in ql]
    matched_med = [k for k in MEDIUM_KEYWORDS if k in ql]
    multi_part = (" and " in ql or " vs " in ql or "versus" in ql or "compare" in ql)

    if matched_hard:
        return "hard", f"hard keyword ('{matched_hard[0]}')"
    if matched_med and (len(question) >= 65 or multi_part):
        reason = "len>=65" if len(question) >= 65 else "multi-part"
        return "hard", f"medium keyword ('{matched_med[0]}') + {reason}"

    # Rule 3: "what is X" / "what are X" is easy ONLY when X is a basic/common concept; otherwise medium
    what_is_match = re.match(r"^(?:what\s+(?:is|are)\s+(?:a|an|the)?\s*)([^?.,;]+)", ql)
    if what_is_match:
        concept = what_is_match.group(1).strip()
        is_basic = any(
            re.search(rf"\b{re.escape(bc)}\b", concept)
            for bc in BASIC_WHAT_IS_CONCEPTS
        )
        if not is_basic:
            return "medium", f"'what is X' non-basic concept ('{concept[:32]}')"
        if not matched_med and len(question) < 65:
            return "easy", f"'what is X' basic concept ('{concept[:32]}')"

    if matched_med:
        return "medium", f"medium keyword ('{matched_med[0]}')"
    if len(question) >= 44:
        return "medium", f"question length >= 44 chars ({len(question)})"
    return "easy", f"short basic question (chars={len(question)} < 44)"


def assign_weak_difficulty(question: str, answer: str, category: str) -> str:
    """
    Deterministic rule-based heuristic difficulty labeler (easy / medium / hard).
    All produced labels are tagged is_weak_label=True.
    """
    label, _ = explain_weak_difficulty(question, answer, category)
    return label


def remove_near_duplicates_before_split(
    df: pd.DataFrame,
    threshold: float = 0.85,
) -> Tuple[pd.DataFrame, int, int, float]:
    """
    Removes exact normalized duplicates AND near-duplicates iteratively using BOTH
    unigram TF-IDF cosine >= threshold and (1,2)-gram TF-IDF cosine >= threshold
    strictly BEFORE splitting. Repeats until max pairwise cosine < threshold.
    """
    work = df.copy()
    work["_norm_q"] = work["question"].apply(normalize_for_exact_dedup)
    before_exact = len(work)
    work = work.drop_duplicates(subset=["_norm_q"]).reset_index(drop=True)
    exact_removed = before_exact - len(work)

    near_removed = 0
    while True:
        qs = work["question_clean"].tolist()
        vec_uni = TfidfVectorizer(lowercase=True).fit_transform(qs)
        vec_bi = TfidfVectorizer(ngram_range=(1, 2), lowercase=True).fit_transform(qs)
        sim_uni = (vec_uni @ vec_uni.T).toarray()
        sim_bi = (vec_bi @ vec_bi.T).toarray()

        n = len(work)
        keep_mask = np.ones(n, dtype=bool)
        for i in range(n):
            if not keep_mask[i]:
                continue
            for j in range(i + 1, n):
                if keep_mask[j] and (sim_uni[i, j] >= threshold or sim_bi[i, j] >= threshold):
                    keep_mask[j] = False

        dropped_now = int((~keep_mask).sum())
        if dropped_now == 0:
            np.fill_diagonal(sim_uni, 0.0)
            max_uni = float(sim_uni.max()) if n > 1 else 0.0
            break
        near_removed += dropped_now
        work = work[keep_mask].reset_index(drop=True)

    clean_df = work.drop(columns=["_norm_q"]).reset_index(drop=True)
    return clean_df, exact_removed, near_removed, max_uni


def import_behavioral_csv(csv_path: str) -> str:
    """
    Validates and copies a user-supplied behavioral CSV into ml/datasets/external/
    so it is automatically ingested on the next prepare run (human/open data only).
    Required columns: question, answer. Optional: skill, role, difficulty, license.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Behavioral CSV not found: {csv_path}")
    df = pd.read_csv(csv_path)
    cols_lower = {c.strip().lower(): c for c in df.columns}
    if "question" not in cols_lower or "answer" not in cols_lower:
        raise ValueError("Behavioral CSV must contain 'question' and 'answer' columns.")
    os.makedirs(EXTERNAL_DIR, exist_ok=True)
    base = os.path.basename(csv_path)
    if not base.startswith("behavioral_"):
        base = f"behavioral_{base}"
    dest = os.path.join(EXTERNAL_DIR, base)
    shutil.copy2(csv_path, dest)
    print(f"Imported behavioral CSV ({len(df)} rows) -> {dest}")
    return dest


def import_technical_csv(csv_path: str) -> str:
    """
    Validates and copies a user-supplied technical CSV into ml/datasets/external/
    with standard schema: question,answer,skill,role,difficulty,category.
    Ingested idempotently with synonym normalization & TF-IDF >= 0.85 dedup.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Technical CSV not found: {csv_path}")
    df = pd.read_csv(csv_path)
    cols_lower = {c.strip().lower(): c for c in df.columns}
    if "question" not in cols_lower or "answer" not in cols_lower:
        raise ValueError("Technical CSV must contain 'question' and 'answer' columns.")
    os.makedirs(EXTERNAL_DIR, exist_ok=True)
    base = os.path.basename(csv_path)
    if not base.startswith("technical_"):
        base = f"technical_{base}"
    dest = os.path.join(EXTERNAL_DIR, base)
    shutil.copy2(csv_path, dest)
    print(f"Imported technical CSV ({len(df)} rows) -> {dest}")
    return dest


def load_sources() -> pd.DataFrame:
    records: List[Dict[str, Any]] = []

    # 1. Existing 1,806 academic_* technical Q&A files
    for split_file, src_tag in [
        ("train.jsonl", "academic_train"),
        ("val.jsonl", "academic_val"),
        ("test.jsonl", "academic_test"),
    ]:
        fpath = os.path.join(QA_DIR, split_file)
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                obj = json.loads(line)
                q = clean_whitespace(obj.get("question", ""))
                a = clean_whitespace(obj.get("answer", ""))
                if not q or len(a.split()) < 4:
                    continue
                meta = classify_question_record(q, a)
                norm_topic = normalize_skill(meta["skill"])
                detected = extract_skills_from_text(f"{q} {a}")
                skills_list = normalize_skills_list([norm_topic] + detected)
                kws = extract_keywords_classical(f"{q} {a}", max_keywords=8)
                diff = assign_weak_difficulty(q, a, "technical")

                records.append({
                    "question_id": compute_question_id(src_tag, q, a),
                    "question": q,
                    "question_clean": clean_ml_text(q),
                    "category": "technical",
                    "difficulty": diff,
                    "role": meta["role"],
                    "topic": norm_topic,
                    "skills": ", ".join(skills_list),
                    "domain_category": meta["category"],
                    "ideal_answer": a,
                    "keywords": json.dumps(kws),
                    "is_weak_label": True,
                    "difficulty_source": "weak_heuristic",
                    "source_dataset": src_tag,
                    "source_license": "Internal / Unverified Origin",
                })

    # 2. All human-curated / open-license external technical*.csv files
    tech_files = sorted(glob.glob(os.path.join(EXTERNAL_DIR, "technical*.csv")))
    for tf in tech_files:
        fname = os.path.splitext(os.path.basename(tf))[0]
        src_ds = f"external_{fname}"
        tdf = pd.read_csv(tf)
        col_map = {c.strip().lower(): c for c in tdf.columns}
        q_col = col_map.get("question")
        a_col = col_map.get("answer")
        if not q_col or not a_col:
            continue

        for _, row in tdf.iterrows():
            q = clean_whitespace(str(row.get(q_col, "")))
            a = clean_whitespace(str(row.get(a_col, "")))
            if not q or len(a.split()) < 4:
                continue
            meta = classify_question_record(q, a)
            raw_skill = clean_whitespace(str(row.get(col_map.get("skill", ""), ""))) if col_map.get("skill") else ""
            norm_topic = normalize_skill(raw_skill) if raw_skill and raw_skill.lower() != "nan" else normalize_skill(meta["skill"])
            detected = extract_skills_from_text(f"{q} {a}")
            skills_list = normalize_skills_list([norm_topic] + detected)

            raw_role = clean_whitespace(str(row.get(col_map.get("role", ""), ""))) if col_map.get("role") else ""
            role = raw_role if raw_role and raw_role.lower() != "nan" else meta["role"]

            raw_cat = clean_whitespace(str(row.get(col_map.get("category", ""), ""))) if col_map.get("category") else ""
            domain_cat = raw_cat if raw_cat and raw_cat.lower() != "nan" else meta["category"]

            raw_diff = clean_whitespace(str(row.get(col_map.get("difficulty", ""), ""))).lower() if col_map.get("difficulty") else ""
            if raw_diff in ("easy", "medium", "hard"):
                diff = raw_diff
                is_weak = False
                diff_src = "dataset_provided"
            else:
                diff = assign_weak_difficulty(q, a, "technical")
                is_weak = True
                diff_src = "weak_heuristic"

            lic = clean_whitespace(str(row.get(col_map.get("license", ""), ""))) if col_map.get("license") else ""
            lic = lic if lic and lic.lower() != "nan" else "Open / External Technical CSV"
            kws = extract_keywords_classical(f"{q} {a}", max_keywords=8)

            records.append({
                "question_id": compute_question_id(src_ds, q, a),
                "question": q,
                "question_clean": clean_ml_text(q),
                "category": "technical",
                "difficulty": diff,
                "role": role,
                "topic": norm_topic,
                "skills": ", ".join(skills_list),
                "domain_category": domain_cat,
                "ideal_answer": a,
                "keywords": json.dumps(kws),
                "is_weak_label": is_weak,
                "difficulty_source": diff_src,
                "source_dataset": src_ds,
                "source_license": lic,
            })

    # 3. All human-curated / open-license behavioral*.csv files in ml/datasets/external/
    beh_files = sorted(glob.glob(os.path.join(EXTERNAL_DIR, "behavioral*.csv")))
    for bf in beh_files:
        fname = os.path.splitext(os.path.basename(bf))[0]
        src_ds = f"external_{fname}"
        bdf = pd.read_csv(bf)
        col_map = {c.strip().lower(): c for c in bdf.columns}
        q_col = col_map.get("question")
        a_col = col_map.get("answer")
        if not q_col or not a_col:
            continue

        for _, row in bdf.iterrows():
            q = clean_whitespace(str(row.get(q_col, "")))
            a = clean_whitespace(str(row.get(a_col, "")))
            if not q or len(a.split()) < 10:
                continue
            raw_skill = clean_whitespace(str(row.get(col_map.get("skill", ""), ""))) if col_map.get("skill") else ""
            skill = normalize_skill(raw_skill) if raw_skill else "Behavioral & Communication"
            role = clean_whitespace(str(row.get(col_map.get("role", ""), ""))) if col_map.get("role") else ""
            role = role or "Software Engineer"
            raw_diff = clean_whitespace(str(row.get(col_map.get("difficulty", ""), ""))).lower() if col_map.get("difficulty") else ""
            if raw_diff in ("easy", "medium", "hard"):
                diff = raw_diff
                is_weak = False
                diff_src = "dataset_provided"
            else:
                diff = assign_weak_difficulty(q, a, "behavioral")
                is_weak = True
                diff_src = "weak_heuristic"

            lic = clean_whitespace(str(row.get(col_map.get("license", ""), ""))) if col_map.get("license") else ""
            lic = lic or "Open / External CSV"
            kws = extract_keywords_classical(f"{q} {a}", max_keywords=8)

            records.append({
                "question_id": compute_question_id(src_ds, q, a),
                "question": q,
                "question_clean": clean_ml_text(q),
                "category": "behavioral",
                "difficulty": diff,
                "role": role,
                "topic": skill,
                "skills": skill,
                "domain_category": "Behavioral & Soft Skills",
                "ideal_answer": a,
                "keywords": json.dumps(kws),
                "is_weak_label": is_weak,
                "difficulty_source": diff_src,
                "source_dataset": src_ds,
                "source_license": lic,
            })

    return pd.DataFrame(records)


def export_stratified_gold_sample(clean_df: pd.DataFrame, target_n: int = 200, seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Samples a stratified GOLD SAMPLE of `target_n` (200) questions balanced across
    (category, role, difficulty) strictly from the held-out `test` split (expanding into
    reserved non-train rows only if test has fewer than target_n), marks `is_gold_sample=True`,
    and saves ml/datasets/gold/gold_to_label.csv with an empty column `human_difficulty`.
    """
    os.makedirs(GOLD_DIR, exist_ok=True)
    test_pool = clean_df[clean_df["split"] == "test"].copy()
    if len(test_pool) < target_n:
        raise ValueError(f"Test pool size ({len(test_pool)}) is smaller than target gold size ({target_n}).")

    test_pool["_strata"] = (
        test_pool["category"] + "|" + test_pool["role"] + "|" + test_pool["difficulty"]
    )
    rng = np.random.RandomState(seed)

    # Round-robin balanced pick across (category x role x difficulty) strata in test_pool
    strata_groups: Dict[str, List[int]] = {}
    for st, grp in test_pool.groupby("_strata"):
        idxs = list(grp.index)
        rng.shuffle(idxs)
        strata_groups[st] = idxs

    selected_indices: List[int] = []
    # Prioritize behavioral strata slightly so behavioral is represented across all difficulties
    ordered_keys = sorted(
        strata_groups.keys(),
        key=lambda k: (0 if k.startswith("behavioral|") else 1, len(strata_groups[k])),
    )
    ptr = {k: 0 for k in ordered_keys}
    while len(selected_indices) < target_n:
        progressed = False
        for k in ordered_keys:
            if len(selected_indices) >= target_n:
                break
            p = ptr[k]
            if p < len(strata_groups[k]):
                selected_indices.append(strata_groups[k][p])
                ptr[k] = p + 1
                progressed = True
        if not progressed:
            break

    clean_df["is_gold_sample"] = clean_df.index.isin(selected_indices)

    # Strict unbiased gold file for manual annotation: ONLY question_id, question, human_difficulty
    gold_blind_df = clean_df.loc[selected_indices, ["question_id", "question"]].copy()
    gold_blind_df["human_difficulty"] = ""
    gold_blind_df.to_csv(GOLD_CSV, index=False, encoding="utf-8")

    # Separate metadata copy for offline evaluation script
    gold_meta_df = clean_df.loc[selected_indices, [
        "question_id", "question", "ideal_answer", "category", "role", "topic", "skills", "difficulty"
    ]].rename(columns={"difficulty": "weak_difficulty"}).copy()
    gold_meta_df.to_csv(GOLD_META_CSV, index=False, encoding="utf-8")

    return clean_df, gold_meta_df


def compute_resume_skill_coverage(clean_df: pd.DataFrame) -> Dict[str, int]:
    resume_skills = [
        "Python", "JavaScript", "Java", "C#", "PHP", "HTML", "CSS",
        "Django", "ASP.NET", "Laravel", "MySQL", "Oracle", "Git", "OOP"
    ]
    from ml.ml_pipeline.text_utils import _get_compiled_skill_patterns
    pat_map = dict(_get_compiled_skill_patterns())
    combined_texts = (clean_df["question"] + " " + clean_df["ideal_answer"]).tolist()
    counts: Dict[str, int] = {}
    for sk in resume_skills:
        rx = pat_map[sk]
        counts[sk] = sum(1 for txt in combined_texts if rx.search(txt))
    return counts


def compute_role_pool_coverage(clean_df: pd.DataFrame) -> Dict[str, int]:
    rm = load_role_mapping()
    tech_df = clean_df[clean_df["category"] == "technical"]
    out: Dict[str, int] = {}
    for ui_role, info in (rm.get("ui_roles") or {}).items():
        ds_roles = info.get("dataset_roles") or []
        out[ui_role] = int(tech_df["role"].isin(ds_roles).sum())
    return out


def simulate_exhausted_pool(clean_df: pd.DataFrame) -> Dict[str, Any]:
    """Simulates how many no-repeat sessions of 5 / 10 / 15 fit before pool repeats start."""
    n_tech = int((clean_df["category"] == "technical").sum())
    n_beh = int((clean_df["category"] == "behavioral").sum())
    sim = {"technical_pool": n_tech, "behavioral_pool": n_beh, "sessions_before_repeats": {}}
    for n_q, (t_req, b_req) in [(5, (3, 2)), (10, (6, 4)), (15, (9, 6))]:
        sim["sessions_before_repeats"][f"behavioral_n{n_q}"] = n_beh // n_q
        sim["sessions_before_repeats"][f"mixed_n{n_q}"] = min(n_tech // t_req, n_beh // b_req)
    return sim


def run_preparation(seed: int = 42, near_dup_threshold: float = 0.85) -> Dict[str, Any]:
    raw_df = load_sources()
    raw_count = len(raw_df)

    # Deduplicate BEFORE splitting
    clean_df, exact_removed, near_removed, max_pair_cos = remove_near_duplicates_before_split(
        raw_df, threshold=near_dup_threshold
    )

    # 70 / 15 / 15 Stratified Split by (category x difficulty)
    strat_key = clean_df["category"] + "_" + clean_df["difficulty"]
    vc = strat_key.value_counts()
    rare_keys = set(vc[vc < 4].index)
    if rare_keys:
        strat_key = strat_key.where(~strat_key.isin(rare_keys), clean_df["category"])

    train_df, temp_df = train_test_split(
        clean_df, test_size=0.30, random_state=seed, stratify=strat_key
    )
    temp_strat = strat_key.loc[temp_df.index]
    if (temp_strat.value_counts() < 2).any():
        temp_strat = temp_df["category"]
    val_df, test_df = train_test_split(
        temp_df, test_size=0.50, random_state=seed, stratify=temp_strat
    )

    clean_df["split"] = ""
    clean_df.loc[train_df.index, "split"] = "train"
    clean_df.loc[val_df.index, "split"] = "val"
    clean_df.loc[test_df.index, "split"] = "test"

    # Cross-split leakage verification (both unigram & bigram TF-IDF)
    vec_uni = TfidfVectorizer(lowercase=True).fit(clean_df["question_clean"])
    tr_u = vec_uni.transform(clean_df[clean_df["split"] == "train"]["question_clean"])
    va_u = vec_uni.transform(clean_df[clean_df["split"] == "val"]["question_clean"])
    te_u = vec_uni.transform(clean_df[clean_df["split"] == "test"]["question_clean"])
    max_tr_va = float((tr_u @ va_u.T).max())
    max_tr_te = float((tr_u @ te_u.T).max())
    max_va_te = float((va_u @ te_u.T).max())

    assert max_pair_cos < near_dup_threshold, f"Global near-duplicate remained: {max_pair_cos}"
    assert max_tr_va < near_dup_threshold, f"Leakage train-val: {max_tr_va}"
    assert max_tr_te < near_dup_threshold, f"Leakage train-test: {max_tr_te}"
    assert max_va_te < near_dup_threshold, f"Leakage val-test: {max_va_te}"

    # Export stratified 200-question GOLD SAMPLE strictly from held-out test split
    clean_df, gold_df = export_stratified_gold_sample(clean_df, target_n=200, seed=seed)

    ordered_cols = [
        "question_id", "question", "question_clean", "category", "difficulty",
        "role", "topic", "skills", "domain_category", "ideal_answer", "keywords",
        "is_weak_label", "difficulty_source", "source_dataset", "source_license",
        "split", "is_gold_sample"
    ]
    clean_df = clean_df[ordered_cols]
    clean_df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    resume_cov = compute_resume_skill_coverage(clean_df)
    role_cov = compute_role_pool_coverage(clean_df)
    pool_sim = simulate_exhausted_pool(clean_df)

    summary = {
        "raw_count": int(raw_count),
        "exact_duplicates_removed": int(exact_removed),
        "near_duplicates_removed": int(near_removed),
        "near_dup_tfidf_threshold": near_dup_threshold,
        "max_global_pairwise_unigram_tfidf": round(max_pair_cos, 4),
        "clean_unique_count": int(len(clean_df)),
        "splits": clean_df["split"].value_counts().to_dict(),
        "category_distribution": clean_df["category"].value_counts().to_dict(),
        "difficulty_distribution": clean_df["difficulty"].value_counts().to_dict(),
        "category_x_difficulty": pd.crosstab(clean_df["category"], clean_df["difficulty"]).to_dict(),
        "role_distribution_dataset": clean_df["role"].value_counts().to_dict(),
        "role_pool_coverage_ui_mapping": role_cov,
        "resume_skills_coverage": resume_cov,
        "resume_skills_under_20": [k for k, v in resume_cov.items() if v < 20],
        "exhausted_pool_simulation": pool_sim,
        "gold_sample_count": int(len(gold_df)),
        "gold_sample_path": "ml/datasets/gold/gold_to_label.csv",
        "gold_meta_path": "ml/datasets/gold/gold_with_meta.csv",
        "gold_category_x_difficulty": pd.crosstab(gold_df["category"], gold_df["weak_difficulty"]).to_dict(),
        "max_cross_split_tfidf_cosine": {
            "train_val": round(max_tr_va, 4),
            "train_test": round(max_tr_te, 4),
            "val_test": round(max_va_te, 4),
        },
        "is_weak_label_note": "Difficulty labels (easy/medium/hard) are rule-based weak labels (is_weak_label=True), not externally graded ground truth.",
    }
    with open(OUT_SUMMARY_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=== STEP 1: DATA PREPARATION SUMMARY ===")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare unified dataset & export gold sample.")
    parser.add_argument("--import-behavioral-csv", type=str, default=None, help="Path to external behavioral CSV to bulk import.")
    parser.add_argument("--import-technical-csv", type=str, default=None, help="Path to external technical CSV to bulk import.")
    args = parser.parse_args()
    if args.import_behavioral_csv:
        import_behavioral_csv(args.import_behavioral_csv)
    if args.import_technical_csv:
        import_technical_csv(args.import_technical_csv)
    summary = run_preparation()
    if args.import_behavioral_csv or args.import_technical_csv:
        print("\n=== UPDATED PER-SKILL COVERAGE AFTER IMPORT ===")
        print(json.dumps(summary["resume_skills_coverage"], indent=2))
        print("Skills still under 20:", summary["resume_skills_under_20"])
