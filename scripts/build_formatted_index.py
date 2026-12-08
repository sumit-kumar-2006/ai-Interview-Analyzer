"""
Generates reports/Index_LOF_LOT_Formatted.docx (and .pdf if MS Word COM is available)
with:
- Page headings & table header rows: Verdana, 10 pt, Bold
- Topic Index / Figure / Table entries: Times New Roman, 12 pt
- Clean column widths so 'Page No.' never wraps onto 2 lines
- Zero 'Error! Bookmark not defined.' entries
"""

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
OUT_DOCX = ROOT / "reports" / "Index_LOF_LOT_Formatted.docx"
OUT_PDF = ROOT / "reports" / "Index_LOF_LOT_Formatted.pdf"


def set_run_font(run, font_name="Times New Roman", size_pt=12, bold=False, color_rgb=(0, 0, 0)):
    run.font.name = font_name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rFonts.attrib:
            del rFonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.font.color.rgb = RGBColor(*color_rgb)


def add_section_heading(doc: Document, title: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(title), font_name="Verdana", size_pt=10, bold=True, color_rgb=(27, 54, 93))
    return p


def add_formatted_table(doc: Document, headers, rows, widths):
    tbl = doc.add_table(rows=1 + len(rows), cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tblBorders>'
    ))

    def style_row(row_obj, is_hdr=False, shaded=False):
        trPr = row_obj._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_hdr:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for idx in range(4):
            cell = row_obj.cells[idx]
            cell.width = Cm(widths[idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            if is_hdr:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B365D"/>'))
            elif shaded:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>'))
            tcPr.append(parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                '<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>'
                '</w:tcMar>'
            ))

    # Header row: Verdana 10pt Bold White
    style_row(tbl.rows[0], is_hdr=True)
    for idx, htxt in enumerate(headers):
        p = tbl.rows[0].cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in (0, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        set_run_font(p.add_run(htxt), font_name="Verdana", size_pt=10, bold=True, color_rgb=(255, 255, 255))

    # Data rows: Times New Roman 12pt
    for r_i, item in enumerate(rows, 1):
        c0_txt, c1_txt, c2_txt, is_bold = item
        style_row(tbl.rows[r_i], is_hdr=False, shaded=(r_i % 2 == 0 and not is_bold))
        for idx, val in enumerate((c0_txt, c1_txt, c2_txt, "")):
            p = tbl.rows[r_i].cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in (0, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            set_run_font(p.add_run(val), font_name="Times New Roman", size_pt=12, bold=is_bold)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)

    # 1. INDEX (TABLE OF CONTENTS)
    add_section_heading(doc, "INDEX (TABLE OF CONTENTS)")
    toc_rows = [
        ("", "Title Page", "i", True),
        ("", "College Certificate", "ii", True),
        ("", "Acknowledgement", "iii", True),
        ("", "Index (Table of Contents)", "iv", True),
        ("", "List of Figures", "vii", True),
        ("", "List of Tables", "viii", True),
        ("1", "CHAPTER 1: INTRODUCTION", "9", True),
        ("", "1.1 Overview", "9", False),
        ("", "1.2 Problem Definition", "9", False),
        ("", "1.3 Objectives of the Project", "9", False),
        ("", "1.4 Scope and Existing Systems Comparison", "9", False),
        ("2", "CHAPTER 2: DATASET SELECTION", "11", True),
        ("", "2.1 Dataset Sources and Selection Audit", "11", False),
        ("", "2.2 Number of Samples and Rule-Based Role Tagging", "12", False),
        ("", "2.3 Features (Columns) and Complete Data Dictionary", "12", False),
        ("", "2.4 Target Variables and Weak-Label Heuristic", "13", False),
        ("3", "CHAPTER 3: DATA PREPROCESSING", "15", True),
        ("", "3.1 Text Cleaning and Skill Normalization", "15", False),
        ("", "3.2 Deduplication, Missing Values, and Outliers", "15", False),
        ("", "3.3 Leakage-Free Pipeline Vectorization", "16", False),
        ("4", "CHAPTER 4: EXPLORATORY DATA ANALYSIS (EDA)", "17", True),
        ("", "4.1 Univariate Analysis", "17", False),
        ("", "4.2 Bivariate Analysis", "17", False),
        ("", "4.3 Statistical Summary", "17", False),
        ("", "4.4 Correlation Analysis", "18", False),
        ("5", "CHAPTER 5: VISUALIZATION USING MATPLOTLIB AND SEABORN", "19", True),
        ("", "5.1 Domain, Role, and Length Distributions", "19", False),
        ("", "5.2 Pearson Correlation Heatmap", "20", False),
        ("6", "CHAPTER 6: MODEL EVALUATION AND PERFORMANCE METRICS", "21", True),
        ("", "6.1 Problem Type and Evaluation Metrics", "21", False),
        ("", "6.2 Train-Validation-Test Split and Circular Target Note", "21", False),
        ("", "6.3 Answer Scorer Evaluation on Constructed Pairs", "21", False),
        ("", "6.4 Human-Graded Evaluation (Not Yet Performed)", "23", False),
        ("7", "CHAPTER 7: MODEL BUILDING", "24", True),
        ("", "7.1 Five Algorithms, Selection Protocol, and Overfitting Analysis", "24", False),
        ("", "7.2 Ablation Study and Probability Calibration (Analysis Only)", "28", False),
        ("", "7.3 Difficulty-Balanced Question Selection Engine", "29", False),
        ("8", "CHAPTER 8: CLUSTERING AND DIVERSITY ANALYSIS", "31", True),
        ("", "8.1 K-Means and DBSCAN Clustering", "31", False),
        ("", "8.2 Cluster Visualization and Interpretation", "32", False),
        ("", "8.3 MMR Diversity Experiment", "33", False),
        ("9", "CHAPTER 9: SYSTEM DESIGN AND IMPLEMENTATION", "35", True),
        ("", "9.1 Architecture, Data Flow, Database Schema, and Use Cases", "35", False),
        ("", "9.2 How Answer Scoring Works and Core API Endpoints", "36", False),
        ("", "9.3 Live Application Screenshots (1440x960)", "37", False),
        ("", "9.4 Result Page Scoring Formulas", "44", False),
        ("", "9.5 Visual Attention (MediaPipe)", "45", False),
        ("", "9.6 Database Data Dictionary", "45", False),
        ("", "9.7 Security and Privacy", "46", False),
        ("10", "CHAPTER 10: TESTING", "47", True),
        ("", "10.1 Automated Test Suite and Security Checks", "47", False),
        ("", "10.2 End-to-End QA Bug Log", "48", False),
        ("", "10.3 Functional Black-Box Test Cases", "48", False),
        ("11", "CHAPTER 11: CONCLUSION AND FUTURE WORK", "50", True),
        ("", "11.1 Conclusion", "50", False),
        ("", "11.2 Limitations", "50", False),
        ("", "11.3 Future Work", "51", False),
        ("12", "CHAPTER 12: BIBLIOGRAPHY", "52", True),
        ("A", "APPENDIX A: CODE LISTINGS, PUBLIC BENCHMARK, AND INSTALL STEPS", "53", True),
        ("", "A.1 Rule-Based Difficulty Heuristic Pseudocode", "53", False),
        ("", "A.2 Sentence Transformer Evaluator and 8 Guards", "53", False),
        ("", "A.3 Public Benchmark on UCI SMS Spam Collection [14]", "54", False),
        ("", "A.4 Installation and Run Steps (Windows & Linux/macOS)", "54", False),
    ]
    add_formatted_table(
        doc,
        ["Sr. No.", "Particulars (Chapter / Section)", "Page No.", "Sign"],
        toc_rows,
        [1.7, 10.3, 2.1, 2.4],
    )

    # 2. LIST OF FIGURES
    doc.add_page_break()
    add_section_heading(doc, "LIST OF FIGURES")
    lof_rows = [
        ("Figure 5.1", "Question Counts Across 10 Domains and 6 Official Roles (N = 2,810)", "19", False),
        ("Figure 5.2", "Question and Reference Answer Length Distributions by Difficulty", "19", False),
        ("Figure 5.3", "Pearson Correlation Heatmap of Length Features and Difficulty", "20", False),
        ("Figure 6.1", "Constructed-Pair Confusion Matrices for MiniLM Evaluator (0.85/0.60 vs. 0.95/0.55)", "22", False),
        ("Figure 7.1", "Validation Macro-F1, Test Macro-F1, and Test Accuracy Across Models", "25", False),
        ("Figure 7.2", "Hyperparameter Tuning (Decision Tree Heatmap and Logistic Regression C Curve)", "25", False),
        ("Figure 7.3", "Test Confusion Matrices for All 5 Classifiers and Majority Baseline", "27", False),
        ("Figure 7.4", "Macro-Average and Per-Class ROC Curves for Logistic Regression", "27", False),
        ("Figure 7.5", "Learning Curve for Logistic Regression (Train vs. 5-Fold CV)", "27", False),
        ("Figure 7.6", "Top 15 Positive TF-IDF Terms per Difficulty Class in Logistic Regression", "28", False),
        ("Figure 7.7", "Probability Calibration Curves and Brier Scores for Logistic Regression", "29", False),
        ("Figure 8.1", "K-Means Elbow and Silhouette Curves Across k = 2..40", "31", False),
        ("Figure 8.2", "K-Means Clusters (k = 15) vs. Domain Categories Heatmap", "32", False),
        ("Figure 8.3", "2D TruncatedSVD Projection Colored by Cluster and by Domain", "32", False),
        ("Figure 8.4", "Pairwise Similarity Comparison (Random vs. Top-K vs. MMR)", "34", False),
        ("Figure 9.1", "Production System Architecture", "35", False),
        ("Figure 9.2", "Level-0 Context Data Flow Diagram (DFD)", "35", False),
        ("Figure 9.3", "Level-1 Data Flow Diagram (DFD)", "35", False),
        ("Figure 9.4", "Entity-Relationship Diagram (Crow's Foot Notation)", "35", False),
        ("Figure 9.5", "System Use Case Diagram", "35", False),
        ("Figure 9.6", "Candidate Login Screen", "38", False),
        ("Figure 9.7", "Candidate Registration Screen", "38", False),
        ("Figure 9.8", "Candidate Profile and Resume Upload Screen", "39", False),
        ("Figure 9.9", "Technical Interview Setup Screen", "39", False),
        ("Figure 9.10", "Microphone and Camera Hardware Readiness Check", "40", False),
        ("Figure 9.11", "Live Technical Interview Question Screen", "40", False),
        ("Figure 9.12", "Answer Transcript and Semantic Score (MiniLM) Evaluation", "40", False),
        ("Figure 9.13", "Interview Session Result Summary", "41", False),
        ("Figure 9.14", "Candidate Performance History and Analytics", "42", False),
        ("Figure 9.15", "Admin Overview Dashboard (Live MySQL Counts)", "42", False),
        ("Figure 9.16", "Admin Question Bank Management", "43", False),
        ("Figure 9.17", "Admin Candidate Management (Masked Emails)", "43", False),
        ("Figure 9.18", "Admin Audit Log Screen", "43", False),
        ("Figure 10.1", "Terminal Output Showing All Automated Pytest Cases Passing", "47", False),
    ]
    add_formatted_table(
        doc,
        ["Figure No.", "Figure Caption", "Page No.", "Sign"],
        lof_rows,
        [2.7, 9.3, 2.1, 2.4],
    )

    # 3. LIST OF TABLES
    doc.add_page_break()
    add_section_heading(doc, "LIST OF TABLES")
    lot_rows = [
        ("Table 1.1", "Comparison of Existing Platforms and AI Interview Analyzer", "10", False),
        ("Table 1.2", "Hardware and Software Requirements", "10", False),
        ("Table 2.1", "External Dataset Selection Audit (Downloaded: 2026-12-05)", "11", False),
        ("Table 2.2", "Clean Question Distribution Across the 6 Official Roles (Rule-Tagged, N = 2,810)", "12", False),
        ("Table 2.3", "Complete Data Dictionary for clean_technical_dataset.csv (13 Columns)", "13", False),
        ("Table 2.4", "Sample Rule-Based Difficulty Discrepancies in clean_technical_dataset.csv", "14", False),
        ("Table 3.1", "Missing Values and IQR Outlier Summary (N = 2,810)", "16", False),
        ("Table 4.1", "Statistical Summary of Text Length Features (N = 2,810)", "17", False),
        ("Table 6.1", "10-Case Answer Scorer Check on Constructed Pairs (Not Human-Graded Data)", "22", False),
        ("Table 7.1", "Multi-Model Train, 5-Fold CV, Validation, and Test Comparison (N_test = 415)", "24", False),
        ("Table 7.2", "Overfitting Sweep Across C (min_df = 1, max_features = 8,000; Train CV and Validation Only)", "26", False),
        ("Table 7.3", "Per-Class Held-Out Test Metrics for Logistic Regression (N_test = 415)", "26", False),
        ("Table 7.4", "Feature Ablation Study on Held-Out Test Split (N_test = 415, Analysis Only)", "28", False),
        ("Table 7.5", "Test Brier Scores vs. Constant Prevalence-Only Baseline p(1-p) (Analysis Only)", "29", False),
        ("Table 7.6", "Configured Difficulty Mix Matrix (config/difficulty_mix.yaml)", "29", False),
        ("Table 8.1", "K-Means Sweep Across k = 2..40 on 100D TruncatedSVD Embeddings", "31", False),
        ("Table 8.2", "DBSCAN Grid Search Across eps = 0.4..1.0 (min_samples = 5)", "32", False),
        ("Table 8.3", "K-Means (k = 15) Cluster Sizes and Top 8 Representative TF-IDF Terms", "33", False),
        ("Table 9.1", "Core FastAPI Backend Endpoints and Modules", "36", False),
        ("Table 9.2", "Result Page Component Formulas, Weights, and Practice Readiness Thresholds", "44", False),
        ("Table 9.3", "Core MySQL Database Schema (8 Core Tables from backend/app/models.py)", "45", False),
        ("Table 10.1", "Automated Test Modules, UI Flows, and Negative Security Cases", "47", False),
        ("Table 10.2", "End-to-End QA Bug Log and Fixes (BUG-01 to BUG-05)", "48", False),
        ("Table 10.3", "Functional Black-Box Test Cases", "48", False),
        ("Table A.1", "Pipeline Benchmark Results on Public UCI SMS Spam Collection [14]", "54", False),
    ]
    add_formatted_table(
        doc,
        ["Table No.", "Table Caption", "Page No.", "Sign"],
        lot_rows,
        [2.5, 9.5, 2.1, 2.4],
    )

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Saved DOCX: {OUT_DOCX}")

    try:
        import win32com.client
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        try:
            wdoc = word.Documents.Open(str(OUT_DOCX.resolve()))
            wdoc.SaveAs(str(OUT_PDF.resolve()), FileFormat=17)
            wdoc.Close(False)
            print(f"Exported PDF: {OUT_PDF}")
        finally:
            word.Quit()
    except Exception as e:
        print(f"PDF export skipped (MS Word COM unavailable): {e}")


if __name__ == "__main__":
    main()
