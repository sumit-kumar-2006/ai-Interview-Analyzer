"""
================================================================================
DATASET COVERAGE AUDIT TOOL
Part of: AI Interview Analyzer (Dataset Quality & Coverage Framework)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Audits question coverage for every skill in SKILL_TAXONOMY across processed
dataset files (ml/datasets/processed/*.csv).

Uses whole-word boundary regex matching to ensure:
- "Go" does not match "going" or lowercase "go"
- "C" does not match inside "C++", "C#", or non-isolated letters
- "R" does not match possessives or isolated letters
- Symbols like "C++", "C#", "CI/CD", "Node.js", "ASP.NET" are accurately matched
"""

import os
import sys
import glob
import re
import argparse
from typing import Dict, List, Tuple, Any, Optional
import pandas as pd

# Add repository root to Python path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.services.resume_parser import SKILL_TAXONOMY


def get_skill_regex(skill: str) -> re.Pattern:
    """
    Build safe regex pattern with word boundaries for technical skills.
    Handles single-letter languages, symbols (+, #, /), dots (.js, .NET), and casing.
    """
    if skill == "C":
        # Case-sensitive C, not followed by +, #, or alphanumeric characters
        return re.compile(r'(?<![A-Za-z0-9])C(?![+#A-Za-z0-9])')
    elif skill == "R":
        # Case-sensitive R, not followed by 's or alphanumeric characters
        return re.compile(r'(?<![A-Za-z0-9])R(?![A-Za-z0-9\'])')
    elif skill == "Go":
        # Case-sensitive Go, ensuring whole word boundary (no 'going', 'good', etc.)
        return re.compile(r'(?<![A-Za-z0-9])Go(?![A-Za-z0-9])')
    elif skill in ["C++", "C#", "CI/CD", "Node.js", "Express.js", "React.js", "Vue.js", "ASP.NET", "ASP.NET Core", "Scikit-Learn"]:
        # Symbols and dots: negative lookahead/lookbehind for word characters
        escaped = re.escape(skill)
        return re.compile(rf'(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])', re.IGNORECASE)
    else:
        escaped = re.escape(skill)
        return re.compile(rf'\b{escaped}\b', re.IGNORECASE)


def load_dataset_questions(data_dir: str, file_pattern: str = "*.csv") -> pd.DataFrame:
    """Load all processed dataset CSV files into a unified DataFrame."""
    search_path = os.path.join(data_dir, file_pattern)
    matched_files = sorted(glob.glob(search_path))
    if not matched_files:
        raise FileNotFoundError(f"No files matching '{search_path}' found.")

    dfs = []
    for fp in matched_files:
        try:
            df = pd.read_csv(fp)
            df["_source_file"] = os.path.basename(fp)
            dfs.append(df)
        except Exception as e:
            print(f"Warning: Failed to read {fp}: {e}", file=sys.stderr)

    if not dfs:
        raise ValueError(f"Could not load any data from {search_path}")

    combined = pd.concat(dfs, ignore_index=True)
    if "question" not in combined.columns:
        raise KeyError("Expected 'question' column in dataset files.")

    return combined


def audit_skill_coverage(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Audit question coverage for all skills in SKILL_TAXONOMY."""
    has_difficulty = "difficulty" in df.columns
    records = []

    questions = df["question"].fillna("").astype(str).tolist()
    difficulties = df["difficulty"].fillna("").astype(str).str.capitalize().tolist() if has_difficulty else []

    for category, skills in SKILL_TAXONOMY.items():
        for skill in skills:
            pattern = get_skill_regex(skill)
            
            # Find matching question indices
            matched_indices = [idx for idx, q in enumerate(questions) if pattern.search(q)]
            total_count = len(matched_indices)

            if has_difficulty:
                easy_c = sum(1 for idx in matched_indices if difficulties[idx] == "Easy")
                med_c = sum(1 for idx in matched_indices if difficulties[idx] == "Medium")
                hard_c = sum(1 for idx in matched_indices if difficulties[idx] == "Hard")
                easy_str = str(easy_c)
                med_str = str(med_c)
                hard_str = str(hard_c)
            else:
                # Per Rule 3: Unknown value -> show "--"
                easy_str = "--"
                med_str = "--"
                hard_str = "--"

            records.append({
                "Category": category,
                "Skill": skill,
                "Total_Questions": total_count,
                "Easy": easy_str,
                "Medium": med_str,
                "Hard": hard_str
            })

    return records


def format_console_table(records: List[Dict[str, Any]]) -> str:
    """Format audit records into a clean, aligned console table."""
    col_w_cat = 32
    col_w_skill = 28
    col_w_total = 8
    col_w_easy = 6
    col_w_med = 6
    col_w_hard = 6

    sep_line = "+" + "-" * (col_w_cat + 2) + "+" + "-" * (col_w_skill + 2) + "+" + "-" * (col_w_total + 2) + "+" + "-" * (col_w_easy + 2) + "+" + "-" * (col_w_med + 2) + "+" + "-" * (col_w_hard + 2) + "+"
    header = f"| {'Category':<{col_w_cat}} | {'Skill':<{col_w_skill}} | {'Questions':>{col_w_total}} | {'Easy':>{col_w_easy}} | {'Med':>{col_w_med}} | {'Hard':>{col_w_hard}} |"

    lines = [sep_line, header, sep_line]
    current_cat = None

    for r in records:
        cat_display = r["Category"] if r["Category"] != current_cat else ""
        current_cat = r["Category"]
        row = f"| {cat_display:<{col_w_cat}} | {r['Skill']:<{col_w_skill}} | {r['Total_Questions']:>{col_w_total}} | {r['Easy']:>{col_w_easy}} | {r['Medium']:>{col_w_med}} | {r['Hard']:>{col_w_hard}} |"
        lines.append(row)

    lines.append(sep_line)
    return "\n".join(lines)


def run_audit(data_dir: str = "ml/datasets/processed", output_csv: str = "coverage_report.csv"):
    """Execute coverage report and output CSV + console table."""
    full_data_dir = os.path.join(REPO_ROOT, data_dir) if not os.path.isabs(data_dir) else data_dir
    print(f"Loading datasets from: {full_data_dir}")
    df = load_dataset_questions(full_data_dir)
    print(f"Loaded {len(df)} total rows across {df['_source_file'].nunique()} file(s): {', '.join(df['_source_file'].unique())}\n")

    records = audit_skill_coverage(df)

    # Output CSV
    full_output_csv = os.path.join(REPO_ROOT, output_csv) if not os.path.isabs(output_csv) else output_csv
    out_df = pd.DataFrame(records)
    out_df.to_csv(full_output_csv, index=False)
    print(f"Coverage report exported to: {full_output_csv}\n")

    # Console Table
    table_str = format_console_table(records)
    print(table_str)

    # Summary Statistics
    total_skills = len(records)
    ge_5 = [r for r in records if r["Total_Questions"] >= 5]
    one_to_four = [r for r in records if 1 <= r["Total_Questions"] < 5]
    zero_cov = [r for r in records if r["Total_Questions"] == 0]

    print("\n" + "=" * 80)
    print("COVERAGE AUDIT SUMMARY")
    print("=" * 80)
    print(f"Total skills in taxonomy:        {total_skills}")
    print(f"Skills with >= 5 questions:      {len(ge_5)} ({len(ge_5)/total_skills*100:.1f}%)")
    print(f"Skills with 1 - 4 questions:     {len(one_to_four)} ({len(one_to_four)/total_skills*100:.1f}%)")
    print(f"Skills with 0 questions (ZERO):  {len(zero_cov)} ({len(zero_cov)/total_skills*100:.1f}%)")
    print("=" * 80)

    print("\nSkills with >= 5 questions:")
    for r in sorted(ge_5, key=lambda x: x["Total_Questions"], reverse=True):
        print(f"  • {r['Skill']:<28} [{r['Category']}]: {r['Total_Questions']} questions")

    print("\nZero-coverage skills:")
    by_cat: Dict[str, List[str]] = {}
    for r in zero_cov:
        by_cat.setdefault(r["Category"], []).append(r["Skill"])
    for cat, skills in by_cat.items():
        print(f"\n  [{cat}] ({len(skills)} skills):")
        print("    " + ", ".join(skills))
    print("=" * 80)

    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Skill coverage audit for AI Interview Analyzer")
    parser.add_argument("--data-dir", default="ml/datasets/processed", help="Path to processed datasets directory")
    parser.add_argument("--output-csv", default="coverage_report.csv", help="Output CSV path")
    args = parser.parse_args()

    run_audit(args.data_dir, args.output_csv)
