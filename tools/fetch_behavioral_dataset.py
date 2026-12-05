"""
Fetches and parses the open-source behavioral interview Q&A dataset from:
  Repository: https://github.com/ashishps1/awesome-behavioral-interviews
  License:    GNU General Public License v3.0 (GPL-3.0)

Rules:
- Zero AI generation, paraphrasing, or rewriting.
- Strips only HTML formatting tags (<details>, <ul>, <li>, <b>) to plain text.
- Excludes empty/template placeholders lacking a real example answer.
- Saves verified CSV to ml/datasets/external/behavioral_awesome_gpl3.csv.
"""

import os
import re
import html
import urllib.request
import pandas as pd

REPO_URL = "https://github.com/ashishps1/awesome-behavioral-interviews"
RAW_README_URL = "https://raw.githubusercontent.com/ashishps1/awesome-behavioral-interviews/main/README.md"
OUTPUT_CSV = os.path.join("ml", "datasets", "external", "behavioral_awesome_gpl3.csv")


def strip_html(raw: str) -> str:
    s = re.sub(r"</?(ul|ol|p|br|li|b|strong|i|em)[^>]*>", " ", raw, flags=re.IGNORECASE)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def infer_behavioral_skill(q_text: str) -> str:
    ql = q_text.lower()
    if any(k in ql for k in ("conflict", "disagree", "difficult person", "argument")):
        return "Conflict Resolution"
    if any(k in ql for k in ("lead", "leadership", "mentor", "junior", "manage")):
        return "Leadership & Mentoring"
    if any(k in ql for k in ("team", "collaborat", "cross-functional", "stakeholder")):
        return "Teamwork & Collaboration"
    if any(k in ql for k in ("fail", "mistake", "critical feedback", "criticism", "weakness")):
        return "Growth Mindset & Accountability"
    if any(k in ql for k in ("deadline", "pressure", "prioriti", "time management", "ambiguit")):
        return "Adaptability & Time Management"
    return "Behavioral & Communication"


def fetch_and_save() -> pd.DataFrame:
    req = urllib.request.Request(RAW_README_URL, headers={"User-Agent": "AI-Interview-Analyzer"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw_md = resp.read().decode("utf-8")

    pairs = re.findall(
        r"<details>\s*<summary><b>(.*?)</b></summary>(.*?)</details>",
        raw_md,
        flags=re.DOTALL,
    )

    rows = []
    skipped_templates = 0
    for q_raw, a_raw in pairs:
        q_clean = strip_html(q_raw)
        a_clean = strip_html(a_raw)
        # Exclude empty or unfilled placeholder templates (e.g. "Situation: Task: Action: Result:")
        if not q_clean or len(a_clean.split()) < 15:
            skipped_templates += 1
            continue

        rows.append({
            "question": q_clean,
            "answer": a_clean,
            "category": "Behavioral",
            "skill": infer_behavioral_skill(q_clean),
            "role": "Software Engineer",
            "source_repo": REPO_URL,
            "license": "GPL-3.0",
        })

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    print(f"Fetched {len(pairs)} blocks -> kept {len(df)} valid behavioral Q&As (skipped {skipped_templates} placeholder).")
    print(f"Saved: {OUTPUT_CSV}")
    return df


if __name__ == "__main__":
    fetch_and_save()
