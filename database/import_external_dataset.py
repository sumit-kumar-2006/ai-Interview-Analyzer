"""
================================================================================
EXTERNAL DATASET IMPORTER
Part of: AI Interview Analyzer (Dataset Quality & Coverage Framework)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Ingests authorized, human-curated external interview datasets from:
    ml/datasets/external/ (or custom path via --input-dir / --file)

Rules & Invariants:
1. NO AI-Generated Questions: Only import human-curated datasets.
2. Exact Text Preservation: Never modify the text of a question or an answer.
3. Strict Column Validation: Requires 'question' and 'answer'. Optional: 'skill', 'difficulty', 'category'.
4. Deduplication: Removes exact duplicates and near-duplicates via normalized text fingerprinting.
5. Whole-Word Skill Tagging: Transparent taxonomy matching rules using SKILL_TAXONOMY.
6. Provenance & Quarantine: Sets source_dataset="external_<filename>", source_id="external_<filename>_<hash>", is_active=1.
7. Idempotence: Safely re-runnable; existing source_ids are skipped.
8. Dry-Run Support: Use --dry-run to audit without modifying database records.
"""

import os
import sys
import glob
import json
import re
import hashlib
import argparse
from typing import Dict, List, Tuple, Any, Optional, Set
from pathlib import Path
import pandas as pd

# Add repository root to Python path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.database import SessionLocal
import backend.app.models as models
from backend.app.services.resume_parser import SKILL_TAXONOMY

# Category to Default Role Mapping
CATEGORY_ROLE_MAP: Dict[str, str] = {
    "Programming Languages": "Software Engineer",
    "Frameworks & Web Technologies": "Full Stack Engineer",
    "Databases & Caching": "Backend Engineer",
    "Cloud & DevOps": "DevOps Engineer",
    "AI, ML & Data Science": "Machine Learning Engineer",
    "Cybersecurity": "Security Engineer",
    "Developer Tools & Practices": "Software Engineer"
}

# Reverse lookup: Skill -> Category
SKILL_TO_CATEGORY: Dict[str, str] = {}
for cat, skills in SKILL_TAXONOMY.items():
    for s in skills:
        SKILL_TO_CATEGORY[s.lower()] = cat


# ============================================================================
# TRANSPARENT SKILL MATCHING RULES (Whole-Word Boundaries)
# ============================================================================
def build_skill_matcher(skill: str) -> re.Pattern:
    """
    Transparent whole-word regex matching rules for skills in SKILL_TAXONOMY:
    - Single letter languages ('C', 'R'): Case-sensitive with lookahead/lookbehind
      ensuring no attached alphanumeric characters, '++', or '#'.
    - 'Go': Case-sensitive whole word boundary so 'go' / 'going' / 'good' are rejected.
    - Dotted / symbol names ('C++', 'C#', 'CI/CD', 'Node.js', 'Express.js', 'React.js',
      'Vue.js', 'ASP.NET', 'ASP.NET Core', 'Scikit-Learn'): Escaped with non-alphanumeric boundaries.
    - All other skills: Case-insensitive \\b boundary matching.
    """
    if skill == "C":
        return re.compile(r'(?<![A-Za-z0-9])C(?![+#A-Za-z0-9])')
    elif skill == "R":
        return re.compile(r'(?<![A-Za-z0-9])R(?![A-Za-z0-9\'])')
    elif skill == "Go":
        return re.compile(r'(?<![A-Za-z0-9])Go(?![A-Za-z0-9])')
    elif skill in ["C++", "C#", "CI/CD", "Node.js", "Express.js", "React.js", "Vue.js", "ASP.NET", "ASP.NET Core", "Scikit-Learn"]:
        escaped = re.escape(skill)
        return re.compile(rf'(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])', re.IGNORECASE)
    else:
        escaped = re.escape(skill)
        return re.compile(rf'\b{escaped}\b', re.IGNORECASE)


# Precompile all taxonomy patterns for high-throughput tagging
COMPILED_SKILL_PATTERNS: List[Tuple[str, str, re.Pattern]] = []
for _cat, _skills in SKILL_TAXONOMY.items():
    for _skill in _skills:
        COMPILED_SKILL_PATTERNS.append((_cat, _skill, build_skill_matcher(_skill)))


def normalize_text_for_dedup(text: str) -> str:
    """
    Normalizes text for near-duplicate collision detection:
    - Lowercase
    - Strip trailing punctuation
    - Collapse whitespace
    """
    if not text:
        return ""
    t = text.lower().strip()
    t = re.sub(r'[^\w\s]', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def compute_deterministic_fingerprint(q_text: str, a_text: str) -> str:
    """
    Computes a 16-hex character SHA-256 fingerprint from normalized question & answer text.
    Ensures identical questions across runs produce the exact same source_id.
    """
    norm_q = normalize_text_for_dedup(q_text)
    norm_a = normalize_text_for_dedup(a_text)
    payload = f"{norm_q}||{norm_a}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def tag_skill_for_question(q_text: str, a_text: str, user_skill: Optional[str] = None) -> Tuple[str, str, str]:
    """
    Determines the primary skill, category, and role for a question-answer pair.
    Uses whole-word taxonomy matching against question text first, then answer text.
    """
    # 1. If explicit skill provided, validate against taxonomy
    if user_skill and str(user_skill).strip():
        clean_skill = str(user_skill).strip()
        matched_cat = SKILL_TO_CATEGORY.get(clean_skill.lower())
        if matched_cat:
            role = CATEGORY_ROLE_MAP.get(matched_cat, "Software Engineer")
            return clean_skill, matched_cat, role
        # Custom recognized skill
        return clean_skill, "Technical", "Software Engineer"

    # 2. Check question text against transparent whole-word rules
    for cat, skill, pattern in COMPILED_SKILL_PATTERNS:
        if pattern.search(q_text):
            role = CATEGORY_ROLE_MAP.get(cat, "Software Engineer")
            return skill, cat, role

    # 3. Check answer text against transparent whole-word rules
    for cat, skill, pattern in COMPILED_SKILL_PATTERNS:
        if pattern.search(a_text):
            role = CATEGORY_ROLE_MAP.get(cat, "Software Engineer")
            return skill, cat, role

    # 4. Fallback if no specific skill matched
    return "General Software", "Software Engineering & Architecture", "Software Engineer"


def load_file_records(file_path: str) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    Loads raw records from a CSV or JSON/JSONL file.
    Validates required columns, strips empty rows, and performs initial in-memory deduplication.
    """
    stats = {
        "raw_rows": 0,
        "empty_stripped": 0,
        "exact_duplicates": 0,
        "near_duplicates": 0,
        "valid_records": 0
    }
    
    ext = os.path.splitext(file_path)[1].lower()
    raw_items = []

    if ext == ".csv":
        df = pd.read_csv(file_path)
        # Normalize column names (strip whitespace and lowercase for detection)
        col_map = {c: c.strip().lower() for c in df.columns}
        inv_map = {v: k for k, v in col_map.items()}

        if "question" not in col_map.values() or "answer" not in col_map.values():
            raise ValueError(f"File '{file_path}' must contain 'question' and 'answer' columns. Found: {list(df.columns)}")

        q_col = inv_map["question"]
        a_col = inv_map["answer"]
        s_col = inv_map.get("skill")
        d_col = inv_map.get("difficulty")
        c_col = inv_map.get("category")
        r_col = inv_map.get("role")

        for _, row in df.iterrows():
            raw_items.append({
                "question": str(row[q_col]) if pd.notna(row[q_col]) else "",
                "answer": str(row[a_col]) if pd.notna(row[a_col]) else "",
                "skill": str(row[s_col]).strip() if s_col and pd.notna(row[s_col]) else None,
                "difficulty": str(row[d_col]).strip() if d_col and pd.notna(row[d_col]) else None,
                "category": str(row[c_col]).strip() if c_col and pd.notna(row[c_col]) else None,
                "role": str(row[r_col]).strip() if r_col and pd.notna(row[r_col]) else None
            })

    elif ext in [".json", ".jsonl"]:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return [], stats
            if content.startswith("["):
                raw_items = json.loads(content)
            else:
                for line in content.splitlines():
                    if line.strip():
                        raw_items.append(json.loads(line))
    else:
        print(f"Skipping unsupported file type: {file_path}")
        return [], stats

    stats["raw_rows"] = len(raw_items)

    valid_records = []
    seen_exact: Set[Tuple[str, str]] = set()
    seen_fingerprints: Set[str] = set()

    for item in raw_items:
        q_raw = str(item.get("question") or "").strip()
        a_raw = str(item.get("answer") or "").strip()

        # Strip empty rows
        if not q_raw or not a_raw:
            stats["empty_stripped"] += 1
            continue

        # Exact duplicate detection
        exact_key = (q_raw, a_raw)
        if exact_key in seen_exact:
            stats["exact_duplicates"] += 1
            continue
        seen_exact.add(exact_key)

        # Near-duplicate detection via normalized text
        fp = compute_deterministic_fingerprint(q_raw, a_raw)
        if fp in seen_fingerprints:
            stats["near_duplicates"] += 1
            continue
        seen_fingerprints.add(fp)

        # Difficulty normalization (Easy / Medium / Hard)
        diff = item.get("difficulty")
        if diff and str(diff).strip().capitalize() in ["Easy", "Medium", "Hard"]:
            valid_diff = str(diff).strip().capitalize()
        else:
            valid_diff = "Medium"

        # Preserve exact raw text
        valid_records.append({
            "question_text": q_raw,
            "reference_answer": a_raw,
            "user_skill": item.get("skill"),
            "difficulty": valid_diff,
            "user_category": item.get("category"),
            "user_role": item.get("role"),
            "fingerprint": fp
        })

    stats["valid_records"] = len(valid_records)
    return valid_records, stats


def import_dataset_file(file_path: str, dry_run: bool = False) -> Dict[str, Any]:
    """
    Processes a single external dataset file, applies whole-word skill tagging,
    and idempotently commits records to the MySQL questions table.
    """
    fname = os.path.basename(file_path)
    clean_stem = re.sub(r'[^a-zA-Z0-9_]', '_', os.path.splitext(fname)[0])
    source_dataset = f"external_{clean_stem}"

    print(f"\nProcessing file: {fname}")
    print(f"Assigned source_dataset: {source_dataset}")

    valid_records, stats = load_file_records(file_path)
    print(f"  • Raw rows:          {stats['raw_rows']}")
    print(f"  • Empty stripped:    {stats['empty_stripped']}")
    print(f"  • Exact duplicates:  {stats['exact_duplicates']}")
    print(f"  • Near duplicates:   {stats['near_duplicates']}")
    print(f"  • Valid records:     {stats['valid_records']}")

    if not valid_records:
        print("  • No valid records to import.")
        return {
            "file": fname,
            "source_dataset": source_dataset,
            "new_inserted": 0,
            "already_existing": 0,
            "skill_counts": {}
        }

    # Fetch existing source_ids from database for idempotency
    db = SessionLocal()
    existing_ids = set()
    try:
        rows = db.query(models.Question.source_id).filter(
            models.Question.source_dataset == source_dataset
        ).all()
        existing_ids = {r[0] for r in rows}
    finally:
        db.close()

    new_records_to_insert = []
    already_existing = 0
    skill_distribution: Dict[str, int] = {}

    for r in valid_records:
        source_id = f"{source_dataset}_{r['fingerprint']}"
        skill, cat, role = tag_skill_for_question(r["question_text"], r["reference_answer"], r["user_skill"])
        
        # Override with explicit values if provided
        final_cat = r["user_category"] if r.get("user_category") else cat
        final_role = r["user_role"] if r.get("user_role") else role

        skill_distribution[skill] = skill_distribution.get(skill, 0) + 1

        if source_id in existing_ids:
            already_existing += 1
            continue

        new_records_to_insert.append({
            "source_id": source_id,
            "question_text": r["question_text"],
            "reference_answer": r["reference_answer"],
            "skill": skill,
            "role": final_role,
            "difficulty": r["difficulty"],
            "category": final_cat,
            "source_dataset": source_dataset,
            "source_version": "1.0",
            "is_active": 1
        })

    print(f"  • Already existing in DB (skipped): {already_existing}")
    print(f"  • New records to insert:            {len(new_records_to_insert)}")
    print(f"  • Distinct skills tagged:           {len(skill_distribution)}")

    print("\n  Skill Breakdown for file:")
    for sk, cnt in sorted(skill_distribution.items(), key=lambda x: -x[1])[:20]:
        print(f"    - {sk:<28}: {cnt}")
    if len(skill_distribution) > 20:
        print(f"    ... and {len(skill_distribution) - 20} more skills.")

    if dry_run:
        print("\n  [DRY RUN] Database write skipped.")
    else:
        if new_records_to_insert:
            db = SessionLocal()
            try:
                for item in new_records_to_insert:
                    q_obj = models.Question(**item)
                    db.add(q_obj)
                db.commit()
                print(f"  [SUCCESS] Successfully committed {len(new_records_to_insert)} records to 'questions' table.")
            except Exception as e:
                db.rollback()
                print(f"  [ERROR] Database insert failed, rolled back: {e}", file=sys.stderr)
                raise
            finally:
                db.close()
        else:
            print("  [IDEMPOTENT] No new records to insert. Database is already up to date.")

    return {
        "file": fname,
        "source_dataset": source_dataset,
        "new_inserted": len(new_records_to_insert),
        "already_existing": already_existing,
        "skill_counts": skill_distribution
    }


def run_importer(input_dir: str = "ml/datasets/external", single_file: Optional[str] = None, dry_run: bool = False):
    """
    Main entry point for external dataset ingestion.
    """
    print("=" * 80)
    print("EXTERNAL DATASET INGESTION PIPELINE")
    print("=" * 80)
    print(f"Mode: {'DRY RUN (Read-Only)' if dry_run else 'LIVE IMPORT'}")

    target_files = []
    if single_file:
        if not os.path.exists(single_file):
            print(f"Specified file does not exist: {single_file}", file=sys.stderr)
            sys.exit(1)
        target_files = [single_file]
    else:
        full_dir = os.path.join(REPO_ROOT, input_dir) if not os.path.isabs(input_dir) else input_dir
        if not os.path.exists(full_dir):
            print(f"External datasets directory '{full_dir}' does not exist.")
            print("Skipping import.")
            return

        patterns = [os.path.join(full_dir, "*.csv"), os.path.join(full_dir, "*.json"), os.path.join(full_dir, "*.jsonl")]
        for p in patterns:
            target_files.extend(sorted(glob.glob(p)))

    if not target_files:
        print(f"No external dataset files found in '{input_dir}'.")
        print("Directory is empty or only contains README.md.")
        print("Skipping import cleanly.")
        return

    print(f"Found {len(target_files)} dataset file(s) to process:\n" + "\n".join(f"  - {f}" for f in target_files))

    overall_inserted = 0
    overall_existing = 0
    aggregated_skills: Dict[str, int] = {}

    for tf in target_files:
        res = import_dataset_file(tf, dry_run=dry_run)
        overall_inserted += res["new_inserted"]
        overall_existing += res["already_existing"]
        for sk, cnt in res["skill_counts"].items():
            aggregated_skills[sk] = aggregated_skills.get(sk, 0) + cnt

    print("\n" + "=" * 80)
    print("IMPORT PIPELINE SUMMARY")
    print("=" * 80)
    print(f"Total files processed:        {len(target_files)}")
    print(f"Total new records inserted:   {overall_inserted} {'(simulated)' if dry_run else ''}")
    print(f"Total records skipped (exist):{overall_existing}")
    print(f"Total distinct skills tagged: {len(aggregated_skills)}")
    print("=" * 80)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="External Dataset Importer for AI Interview Analyzer")
    parser.add_argument("--input-dir", default="ml/datasets/external", help="Directory containing external datasets")
    parser.add_argument("--file", default=None, help="Import a single specific dataset file")
    parser.add_argument("--dry-run", action="store_true", help="Simulate import and print metrics without writing to database")
    args = parser.parse_args()

    run_importer(input_dir=args.input_dir, single_file=args.file, dry_run=args.dry_run)
