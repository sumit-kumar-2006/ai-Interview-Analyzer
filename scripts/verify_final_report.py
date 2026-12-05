"""
Automated Cross-Reference, Forbidden-Term, TOC/LOF/LOT Sign-Column,
and Chapter Page-Break Checker for reports/AI_Interview_Analyzer_Final_Report.docx & .pdf.
"""

import re
import sys
from pathlib import Path

import pymupdf
from docx import Document

ROOT = Path(__file__).resolve().parent.parent
DOCX_PATH = ROOT / "reports" / "AI_Interview_Analyzer_Final_Report.docx"
PDF_PATH = ROOT / "reports" / "AI_Interview_Analyzer_Final_Report.pdf"

FORBIDDEN = [
    "Phase 1",
    "Post-Cleanup",
    "Honest",
    "Examiner-Proof",
    "real users",
    "fake_device",
    "gold_to_label",
    "gold_eval",
    "Cohen",
    "Mohler",
    "ASAP-SAS",
    "1,768",
    "1,584",
    "new_questions_for_review",
    "unverified origin",
    "&amp;",
    "&lt;",
]


def main():
    doc = Document(str(DOCX_PATH))
    pdf = pymupdf.open(str(PDF_PATH))
    full_pdf_text = "\n".join((p.get_text("text") or "") for p in pdf)

    errors = []

    # 1. Forbidden-term check
    for term in FORBIDDEN:
        hits = len(re.findall(re.escape(term), full_pdf_text, flags=re.IGNORECASE))
        if hits > 0:
            errors.append(f"Forbidden term '{term}' found {hits} time(s) in PDF.")

    # 2. Cross-reference check (captions vs mentions in PDF)
    fig_caps = set(re.findall(r"Figure\s+(\d+\.\d+):", full_pdf_text))
    tab_caps = set(re.findall(r"Table\s+(\d+\.\d+):", full_pdf_text))

    # Mentions excluding LOF/LOT lines (body mentions like "Figure 5.1 shows" or "(Table 7.1)")
    body_text = "\n".join((p.get_text("text") or "") for p in pdf[6:])
    fig_mentions = set(re.findall(r"Figure\s+(\d+\.\d+)(?!:)", body_text))
    tab_mentions = set(re.findall(r"Table\s+(\d+\.\d+)(?!:)", body_text))

    for fm in sorted(fig_mentions - fig_caps):
        errors.append(f"Figure {fm} mentioned in text but has no caption.")
    for tm in sorted(tab_mentions - tab_caps):
        errors.append(f"Table {tm} mentioned in text but has no caption.")

    # 3. Sign column check in TOC, LOF, LOT (first 3 tables in doc)
    for idx, name in [(0, "TOC"), (1, "LOF"), (2, "LOT")]:
        hdrs = [c.text.strip() for c in doc.tables[idx].rows[0].cells]
        if "Sign" not in hdrs:
            errors.append(f"{name} missing 'Sign' column (headers={hdrs}).")

    # 4. Every CHAPTER heading starts at top of a main-body PDF page (after header/footer lines)
    for p_idx, page in enumerate(pdf, 1):
        if p_idx <= 8:
            continue
        lines = [l.strip() for l in (page.get_text("text") or "").splitlines() if l.strip()]
        # Skip 2 header lines + 2 footer lines
        body_lines = [ln for ln in lines if ln not in ("AI Interview Analyzer", "Navgujarat BCA College, Gandhinagar", "BCA (Hons.) — Machine Learning System Design & Implementation") and not re.match(r"^Page\s+\d+$", ln)]
        for l_idx, ln in enumerate(body_lines):
            if re.match(r"^CHAPTER\s+\d+:", ln) and l_idx > 0:
                errors.append(f"'{ln}' did not start on a new page (Page {p_idx}, body line {l_idx}).")
        if len(" ".join(body_lines)) < 20 and len(page.get_images()) == 0:
            errors.append(f"PDF Page {p_idx} is blank (no body text and no images).")

    print(f"PDF Pages: {len(pdf)} | Figure Captions: {len(fig_caps)} | Table Captions: {len(tab_caps)}")
    if errors:
        print("FAIL:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: All cross-references, forbidden terms, Sign columns, and chapter page breaks verified.")


if __name__ == "__main__":
    main()
