"""
Build Final Corrected Academic Project Report for AI Interview Analyzer.
Bachelor of Computer Applications (BCA) Final-Year Major Project Report.
Submission-Ready Documentation following University & College Guidelines.

STRICT CONSTRAINTS ENFORCED:
1. FIRST THREE PAGES STRICTLY PROTECTED:
   - Page 1: Title Page
   - Page 2: College Certificate
   - Page 3: Acknowledgement
   - Exactly identical layout, tables, fonts, sizing, and styling.
   - Only spelling mistake corrected on individual word: 'Gandhinager' -> 'Gandhinagar'.
2. All technical, academic, and formatting corrections applied from Page 4 onwards.
3. College Checklist Compliance ('ML PROJECT CONTENTS.docx'):
   - Title Page, Certificate, Acknowledgement, Index (Detailed Table of Contents)
   - Introduction (Problem Definition, Objectives)
   - Dataset Selection (Genuine sources, samples, features, target variable)
   - Data Preprocessing (Cleaning, normalization, scaling isolation)
   - Exploratory Data Analysis (Univariate, Bivariate, Statistical Summary with 14 metrics, Correlation Analysis)
   - Visualization (Matplotlib & Seaborn plots)
   - Model Evaluation & Performance Metrics (Problem identification, Acc, Prec, Rec, F1, ROC-AUC, PR-AUC, Splits, Confusion Matrix)
   - Model Building (KNN, SVM, Decision Tree, Random Forest Regressor, Hyperparameter Tuning, Comparison, Best Model)
   - Advanced Techniques (K-Means Clustering, K=3, Silhouette=0.2311, Cluster visualization & archetypes)
   - Standalone Comprehensive Conclusion & Future Work
   - Bibliography & Technical References
4. Output File Names:
   - AI_Interview_Analyzer_Final_Corrected_Report.docx
   - AI_Interview_Analyzer_Final_Corrected_Report.pdf
"""

import os
import sys
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ORIGINAL_DOCX = r"C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx"
OUTPUT_DOCX = "AI_Interview_Analyzer_Final_Corrected_Report.docx"
OUTPUT_PDF = "AI_Interview_Analyzer_Final_Corrected_Report.pdf"

# Professional Academic Color Palette
COLOR_BLACK = RGBColor(0, 0, 0)
COLOR_NAVY = RGBColor(15, 43, 92)         # #0F2B5C for Table Headers & Titles
COLOR_MUTED = RGBColor(75, 85, 99)        # #4B5563 for Header/Footer/Captions

# Measured Physical Page Numbers from Compiled Document (Iteratively Synchronized)
MEASURED_TOC_MAPPING = {
    "PRELIM": "2 – 3",
    "ABSTRACT": "4",
    "TOC": "5 – 6",
    "CH1": "7",
    "1.1": "7",
    "1.2": "7",
    "1.3": "7",
    "1.4": "8",
    "1.5": "8",
    "1.6": "8",
    "1.7": "8",
    "1.8": "9",
    "CH2": "10",
    "2.1": "10",
    "2.2": "10",
    "2.3": "10",
    "2.4": "10",
    "2.5": "11",
    "2.6": "11",
    "2.7": "12",
    "2.8": "12",
    "CH3": "13",
    "3.1": "13",
    "3.2": "13",
    "3.3": "13",
    "3.4": "13",
    "CH4": "14",
    "4.1": "14",
    "4.2": "14",
    "4.3": "14",
    "CH5": "16",
    "5.1": "16",
    "5.2": "16",
    "5.3": "16",
    "5.4": "17",
    "5.5": "17",
    "5.6": "17",
    "CH6": "18",
    "6.1": "18",
    "6.2": "18",
    "6.3": "18",
    "6.4": "19",
    "6.5": "19",
    "6.6": "20",
    "CH7": "21",
    "7.1": "21",
    "7.2": "21",
    "7.3": "21",
    "7.4": "21",
    "7.5": "22",
    "7.6": "22",
    "7.7": "22",
    "7.8": "22",
    "CH8": "23",
    "8.1": "23",
    "8.2": "23",
    "8.3": "23",
    "8.4": "23",
    "8.5": "23",
    "8.6": "24",
    "8.7": "24",
    "8.8": "24",
    "CH9": "25",
    "9.1": "25",
    "9.2": "25",
    "9.3": "25",
    "9.4": "25",
    "9.5": "26",
    "9.6": "26",
    "9.7": "27",
    "9.8": "27",
    "CH10": "28",
    "10.1": "28",
    "10.2": "29",
    "10.3": "29",
}

def set_cell_margins(cell, top=35, bottom=35, left=50, right=50):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_chapter_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(16.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY
    return p

def add_section_heading(doc, text, space_before=10, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.page_break_before = False
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
    return p

def add_body_p(doc, text="", bold_prefix=None, space_after=6.0, line_spacing=1.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12.0)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_BLACK
    if text:
        r_body = p.add_run(text)
        r_body.font.name = "Times New Roman"
        r_body.font.size = Pt(12.0)
        r_body.font.color.rgb = COLOR_BLACK
    return p

def add_bullet_p(doc, title, text, space_after=4.0):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    r_title = p.add_run(title + ": ")
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(12.0)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_BLACK
    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12.0)
    r_text.font.color.rgb = COLOR_BLACK
    return p

def add_figure(doc, image_path, caption_text, width=Inches(5.4), space_before=4, space_after=4):
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.keep_with_next = True
        p_img.paragraph_format.space_before = Pt(space_before)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.page_break_before = False
        p_img.add_run().add_picture(image_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.keep_with_next = False
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(space_after)
        r_cap = p_cap.add_run(caption_text)
        r_cap.font.name = "Times New Roman"
        r_cap.font.size = Pt(10.0)
        r_cap.font.italic = True
        r_cap.font.color.rgb = COLOR_MUTED
    else:
        p = doc.add_paragraph(f"[Figure missing: {caption_text}]")
        p.paragraph_format.space_after = Pt(space_after)

def add_table_caption(doc, caption_text, space_before=6, space_after=3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(caption_text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
    return p

def format_academic_table(table, col_widths, font_size_pt=9.5, header_bg="0F2B5C", pad_v=30, pad_h=45):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_tr = table.rows[0]._tr.get_or_add_trPr()
    header_tr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            set_cell_margins(cell, top=pad_v, bottom=pad_v, left=pad_h, right=pad_h)
            tcPr = cell._tc.get_or_add_tcPr()
            if r_idx == 0:
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{header_bg}"/>')
                tcPr.append(shd)
            elif r_idx % 2 == 1:
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')

            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(1.5)
                p.paragraph_format.line_spacing = 1.15
                if c_idx == 0 and r_idx > 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                elif r_idx == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size_pt)
                    if r_idx == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        run.font.color.rgb = COLOR_BLACK

    # Table borders
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="0F2B5C"/>
            <w:left w:val="none"/>
            <w:bottom w:val="single" w:sz="8" w:space="0" w:color="0F2B5C"/>
            <w:right w:val="none"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def add_toc_line(doc, title, page_no, level=1, right_tab_dxa=9028):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = False

    if level == 2:
        p.paragraph_format.left_indent = Inches(0.25)
    elif level == 3:
        p.paragraph_format.left_indent = Inches(0.50)

    # Dot leader tab stop at right margin (6.27 inches = 9028 dxa)
    tab_xml = parse_xml(f'<w:tabs {nsdecls("w")}><w:tab w:val="right" w:leader="dot" w:pos="{right_tab_dxa}"/></w:tabs>')
    p._p.get_or_add_pPr().append(tab_xml)

    r_title = p.add_run(title)
    r_title.font.name = "Times New Roman"
    if level == 1:
        r_title.font.size = Pt(10.5)
        r_title.font.bold = True
        r_title.font.color.rgb = COLOR_NAVY
    else:
        r_title.font.size = Pt(10.0)
        r_title.font.bold = False
        r_title.font.color.rgb = COLOR_BLACK

    r_tab = p.add_run(f"\t{page_no}")
    r_tab.font.name = "Times New Roman"
    r_tab.font.size = Pt(10.0)
    if level == 1:
        r_tab.font.bold = True
        r_tab.font.color.rgb = COLOR_NAVY
    else:
        r_tab.font.bold = False
        r_tab.font.color.rgb = COLOR_BLACK
    return p

def build_report_with_toc(toc_page_mapping=None):
    """
    Build the complete submission-ready report.
    Populates exact physical page numbers in the detailed Table of Contents.
    """
    print(f"Loading original document: {ORIGINAL_DOCX}")
    doc = Document(ORIGINAL_DOCX)

    # Step 1: Preserve first three pages (Children 0 to 69, ending with Gandhinagar signature)
    # Correct only the spelling mistake in Child 69: Gandhinager -> Gandhinagar
    body = doc._body._body
    children = list(body)
    print(f"Original body child elements: {len(children)}")
    
    # Correct spelling in Child 69 without altering any formatting or structure
    child69 = children[69]
    for r in child69.xpath('.//w:t'):
        if r.text == "Gandhinager":
            r.text = "Gandhinagar"
            print("Corrected spelling mistake on Page 3: 'Gandhinager' -> 'Gandhinagar'")
    
    # Remove all children from Child 70 onwards (removing empty trailing paragraph spacers)
    for child in children[70:]:
        body.remove(child)
    print(f"Preserved first three pages (children count: {len(list(doc._body._body))})")

    # Step 2: Add Section 4 for Page 4 onwards
    s4 = doc.add_section(WD_SECTION_START.NEW_PAGE)
    s4.page_width = Inches(8.27)
    s4.page_height = Inches(11.69)
    s4.top_margin = Inches(1.0)
    s4.bottom_margin = Inches(1.0)
    s4.left_margin = Inches(1.0)
    s4.right_margin = Inches(1.0)
    s4.header.is_linked_to_previous = False
    s4.footer.is_linked_to_previous = False

    # Header for Section 4 onwards
    p_hdr = s4.header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = p_hdr.add_run("AI INTERVIEW ANALYZER — BCA FINAL YEAR MAJOR PROJECT REPORT")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(9.0)
    r_hdr.font.color.rgb = COLOR_MUTED

    # Footer for Section 4 onwards
    p_ftr = s4.footer.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tab_ftr = parse_xml(r'<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:tab w:val="right" w:pos="9028"/></w:tabs>')
    p_ftr._p.get_or_add_pPr().append(tab_ftr)
    
    r_ftr_l = p_ftr.add_run("Candidate: Sumit Gounder | Department of Computer Applications")
    r_ftr_l.font.name = "Times New Roman"
    r_ftr_l.font.size = Pt(9.0)
    r_ftr_l.font.color.rgb = COLOR_MUTED

    r_ftr_tab = p_ftr.add_run("\t")
    
    # Dynamic Page Number Field
    fldSimple = parse_xml(r'<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>')
    p_ftr._p.append(fldSimple)

    # ==========================================================================
    # PAGE 4: ABSTRACT
    # ==========================================================================
    print("Formatting Page 4: Abstract...")
    p_absh = doc.add_paragraph()
    p_absh.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_absh.paragraph_format.space_before = Pt(8)
    p_absh.paragraph_format.space_after = Pt(6)
    p_absh.paragraph_format.keep_with_next = True
    r_absh = p_absh.add_run("ABSTRACT")
    r_absh.font.name = "Times New Roman"
    r_absh.font.size = Pt(16.0)
    r_absh.font.bold = True
    r_absh.font.color.rgb = COLOR_BLACK

    add_body_p(doc, "Traditional human-conducted technical interviews suffer from cognitive fatigue, subjective evaluator bias, scheduling complexity, and the absence of standardized, granular feedback for candidates. This project presents AI Interview Analyzer, an automated, multi-tiered multimodal technical interview evaluation and scoring platform engineered to provide objective, reproducible, and private interview simulations.", space_after=4.0, line_spacing=1.35)

    add_body_p(doc, "The platform integrates: (1) an automated Natural Language Processing (NLP) pipeline combining dense semantic representations from SentenceTransformer (all-MiniLM-L6-v2) with spaCy entity matching; (2) an ensemble Random Forest regression scoring engine (350 estimators, max depth 10) trained over an empirical corpus of 2,651 technical QA records across Computer Science domains (Data Structures, Algorithms, Web Development, Databases, Networks, and Operating Systems); (3) automated speech-to-text via Faster-Whisper (Int8 quantized); and (4) privacy-preserving client-side facial landmark tracking via Google MediaPipe FaceMesh (478 landmarks).", space_after=4.0, line_spacing=1.35)

    add_body_p(doc, "Methodological rigour was enforced by diagnosing and resolving target leakage in an academic classification study (KNN, SVM, Decision Tree) on 1,806 records (1,264 train, 270 val, 272 test), where feature ablation confirmed genuine generalization over trivial rule matching. For production scoring, the 350-tree Random Forest Regressor was validated via 5-fold cross-validation on 2,651 training records (Mean MAE = 0.4720 points, Mean RMSE = 0.9436, Mean R² = 0.9976) and evaluated on an independent held-out benchmark of N = 272 unseen records, achieving a Test MAE of 0.4798 points (on a 0–100 scale), RMSE of 0.6596 points, and R² of 0.9985. Unsupervised answer archetype discovery via K-Means clustering (K = 3, Silhouette Coefficient = 0.2311) revealed three distinct candidate response profiles without supervisory signals.", space_after=4.0, line_spacing=1.35)

    add_body_p(doc, "The application backend is built on FastAPI and MySQL 8.0 (community server, port 3307), featuring role-based access control (RBAC), immutable audit logging, and transactional session isolation. A comprehensive automated test harness comprising 74 test cases across 11 test suites achieves a 100% test pass rate, verifying API contracts, audio ingestion, ML heuristics, and non-answer rejection guardrails.", space_after=4.0, line_spacing=1.35)

    p_kw = doc.add_paragraph()
    p_kw.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_kw.paragraph_format.space_before = Pt(6)
    p_kw.paragraph_format.space_after = Pt(4)
    p_kw.paragraph_format.line_spacing = 1.35
    r_kwt = p_kw.add_run("Keywords: ")
    r_kwt.font.name = "Times New Roman"
    r_kwt.font.size = Pt(11.0)
    r_kwt.font.bold = True
    r_kwt.font.color.rgb = COLOR_BLACK
    r_kw = p_kw.add_run("Automated Interview Assessment, Natural Language Processing, SentenceTransformer, Random Forest Regression, Faster-Whisper, MediaPipe FaceMesh, FastAPI, MySQL 8.0, Feature Ablation, K-Means Clustering, Target Leakage.")
    r_kw.font.name = "Times New Roman"
    r_kw.font.size = Pt(11.0)
    r_kw.font.color.rgb = COLOR_BLACK

    # ==========================================================================
    # DETAILED TABLE OF CONTENTS (Pages 5 - 6)
    # ==========================================================================
    doc.add_page_break()
    print("Formatting Detailed Table of Contents...")
    p_toch = doc.add_paragraph()
    p_toch.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toch.paragraph_format.space_before = Pt(14)
    p_toch.paragraph_format.space_after = Pt(12)
    p_toch.paragraph_format.keep_with_next = True
    r_toch = p_toch.add_run("TABLE OF CONTENTS")
    r_toch.font.name = "Times New Roman"
    r_toch.font.size = Pt(16.0)
    r_toch.font.bold = True
    r_toch.font.color.rgb = COLOR_BLACK

    m = toc_page_mapping or MEASURED_TOC_MAPPING

    toc_items = [
        ("Preliminary Pages: Certificate & Acknowledgement", m.get("PRELIM", "2 – 3"), 1),
        ("Abstract", m.get("ABSTRACT", "4"), 1),
        ("Table of Contents", m.get("TOC", "5 – 6"), 1),
        ("CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES", m.get("CH1", "7"), 1),
        ("1.1 Project Overview", m.get("1.1", "7"), 2),
        ("1.2 Problem Definition", m.get("1.2", "7"), 2),
        ("1.3 System Objectives", m.get("1.3", "7"), 2),
        ("1.4 Architectural Overview", m.get("1.4", "8"), 2),
        ("1.5 End-to-End Candidate Interview Lifecycle Workflow", m.get("1.5", "8"), 2),
        ("1.6 Candidate Practice vs. Recruiter Governance Scope", m.get("1.6", "9"), 2),
        ("1.7 Technical Stack & Execution Prerequisites", m.get("1.7", "9"), 2),
        ("1.8 Data Privacy & Security Guardrails", m.get("1.8", "9"), 2),
        ("CHAPTER 2 — DATASET SELECTION & RECONCILIATION", m.get("CH2", "10"), 1),
        ("2.1 Multi-Source Dataset Architecture", m.get("2.1", "10"), 2),
        ("2.2 Question Taxonomies & Distribution Across Technical Domains", m.get("2.2", "10"), 2),
        ("2.3 Hard Negative Pair Generation & Anti-Gaming Defense", m.get("2.3", "10"), 2),
        ("2.4 Data Cleaning, Deduplication & Quality Verification", m.get("2.4", "10"), 2),
        ("2.5 Train / Test Partition Strategy & Zero-Overlap Isolation", m.get("2.5", "10"), 2),
        ("2.6 Mathematical Dataset Reconciliation", m.get("2.6", "11"), 2),
        ("2.7 Open-Source Dataset Provenance, Repository URLs & Licenses", m.get("2.7", "11"), 2),
        ("2.8 Ethical AI & Candidate Data Governance", m.get("2.8", "12"), 2),
        ("CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES", m.get("CH3", "13"), 1),
        ("3.1 Data Cleaning & Normalization Pipeline", m.get("3.1", "13"), 2),
        ("3.2 Extracted Linguistic & Semantic Features", m.get("3.2", "13"), 2),
        ("3.3 Feature Scaling Isolation Guarantee", m.get("3.3", "13"), 2),
        ("3.4 Decoupled Multi-Pipeline Feature Architecture", m.get("3.4", "14"), 2),
        ("CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS", m.get("CH4", "15"), 1),
        ("4.1 Statistical Summary of Training Corpus", m.get("4.1", "15"), 2),
        ("4.2 Key Findings from Exploratory Analysis", m.get("4.2", "15"), 2),
        ("4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)", m.get("4.3", "16"), 2),
        ("CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS", m.get("CH5", "17"), 1),
        ("5.1 Feature Correlation Analysis", m.get("5.1", "17"), 2),
        ("5.2 Feature Orthogonality & Non-Redundancy Interpretation", m.get("5.2", "17"), 2),
        ("5.3 Covariance Matrix Eigenvalues & Dimensionality", m.get("5.3", "17"), 2),
        ("5.4 Target Class & Similarity Distributions", m.get("5.4", "18"), 2),
        ("5.5 Statistical Implications of Class Imbalance", m.get("5.5", "18"), 2),
        ("5.6 Distributional Properties of Technical Depth and Keyword Recall", m.get("5.6", "18"), 2),
        ("CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION", m.get("CH6", "19"), 1),
        ("6.1 Academic Classification: Target Leakage Diagnosis", m.get("6.1", "19"), 2),
        ("6.2 Comparative Model Performance on Held-Out Test Set (N = 272)", m.get("6.2", "19"), 2),
        ("6.3 Analysis of Ablated Classifier Generalization", m.get("6.3", "19"), 2),
        ("6.4 Confusion Matrix Diagnostics", m.get("6.4", "20"), 2),
        ("6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves", m.get("6.5", "20"), 2),
        ("6.6 Diagnostic Comparison & Minority Class Sensitivity", m.get("6.6", "21"), 2),
        ("CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE", m.get("CH7", "22"), 1),
        ("7.1 Random Forest Regression Architecture", m.get("7.1", "22"), 2),
        ("7.2 Continuous Target Score Interpretation", m.get("7.2", "22"), 2),
        ("7.3 Empirical Regression Performance", m.get("7.3", "22"), 2),
        ("7.4 Feature Importance Breakdown", m.get("7.4", "22"), 2),
        ("7.5 Feature Attribution & Explainability", m.get("7.5", "23"), 2),
        ("7.6 ML Training Pipeline Architecture", m.get("7.6", "23"), 2),
        ("7.7 Real-Time ML Inference & Multimodal Scoring Workflow", m.get("7.7", "23"), 2),
        ("7.8 Strict Multimodal Architectural Decoupling & Scientific Scope", m.get("7.8", "24"), 2),
        ("CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE", m.get("CH8", "25"), 1),
        ("8.1 Use Case Architecture", m.get("8.1", "25"), 2),
        ("8.2 Database Entity-Relationship Schema", m.get("8.2", "25"), 2),
        ("8.3 UML Sequence Diagram", m.get("8.3", "26"), 2),
        ("8.4 Exploratory Answer Pattern Discovery via K-Means Clustering", m.get("8.4", "26"), 2),
        ("8.5 Discovered Candidate Response Archetypes", m.get("8.5", "27"), 2),
        ("8.6 Enterprise Platform Control Center & Administrator Governance", m.get("8.6", "27"), 2),
        ("8.7 Role-Based Access Control (RBAC) & Exploit Mitigation", m.get("8.7", "28"), 2),
        ("8.8 Session Concurrency and Transactional Isolation", m.get("8.8", "28"), 2),
        ("CHAPTER 9 — SYSTEM TESTING, VERIFICATION & QUALITY ASSURANCE", m.get("CH9", "29"), 1),
        ("9.1 Comprehensive Test Suite Verification", m.get("9.1", "29"), 2),
        ("9.2 Verification Methodology across Application Layers", m.get("9.2", "29"), 2),
        ("9.3 Non-Answer Guardrail Verification", m.get("9.3", "29"), 2),
        ("9.4 Hardware & Software Execution Environment", m.get("9.4", "29"), 2),
        ("9.5 Verified Security Audit Findings & Remediation Summary", m.get("9.5", "30"), 2),
        ("9.6 Automated Test Suite Breakdown", m.get("9.6", "30"), 2),
        ("9.7 Subsystem Integrity & Coverage Analysis", m.get("9.7", "31"), 2),
        ("9.8 Identified Limitations & Future Technical Scope", m.get("9.8", "31"), 2),
        ("CHAPTER 10 — CONCLUSION, FUTURE WORK & BIBLIOGRAPHY", m.get("CH10", "32"), 1),
        ("10.1 Comprehensive Academic Project Conclusion", m.get("10.1", "32"), 2),
        ("10.2 Future Technical Roadmap & Research Directions", m.get("10.2", "33"), 2),
        ("10.3 Bibliography & Technical References", m.get("10.3", "33"), 2),
    ]

    for item_title, item_page, item_lvl in toc_items:
        add_toc_line(doc, item_title, item_page, level=item_lvl)

    # ==========================================================================
    # CHAPTER 1 — INTRODUCTION & OBJECTIVES
    # ==========================================================================
    print("Formatting Chapter 1...")
    add_chapter_heading(doc, "CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES")
    add_section_heading(doc, "1.1 Project Overview")
    add_body_p(doc, "The software engineering industry relies heavily on technical interviews to evaluate candidate competencies across core computing, data structures, and machine learning domains. However, traditional human-conducted technical interviews suffer from substantial procedural challenges: interviewer fatigue, subjective grading biases, scheduling bottlenecks, lack of standardized scoring rubrics, and the absence of granular, actionable post-interview feedback for candidates. These constraints create an acute need for automated, objective assessment frameworks that provide standardized and scalable evaluation.")

    add_section_heading(doc, "1.2 Problem Definition")
    add_body_p(doc, "Human-driven technical interviews inherently introduce significant variability. Evaluator mood, unconscious bias, inconsistent question difficulty, and disparate domain expertise lead to divergent scores for identical technical competencies. Furthermore, candidates rarely receive detailed diagnostic breakdowns explaining specific gaps in their verbal delivery, keyword coverage, or conceptual completeness. Commercial solutions often function as proprietary black boxes that fail to guarantee candidate data privacy or provide verifiable scoring explainability.")

    add_section_heading(doc, "1.3 System Objectives")
    add_body_p(doc, "The primary objective of AI Interview Analyzer is to engineer an open, verifiable, and secure web platform that simulates realistic technical interviews while delivering transparent, multimodal diagnostic feedback. The specific project goals encompass:")
    add_bullet_p(doc, "Objective 1", "Implement an automated NLP pipeline leveraging dense Sentence-BERT embeddings (all-MiniLM-L6-v2) and spaCy entity matching to evaluate semantic accuracy against curated benchmark answers.")
    add_bullet_p(doc, "Objective 2", "Train an ensemble Random Forest regression model on a calibrated 2,651-record dataset to produce continuous, rubric-grounded scores (0–100) across multi-criteria technical metrics.")
    add_bullet_p(doc, "Objective 3", "Integrate privacy-conscious multimodal telemetry: speech-to-text via Faster-Whisper (Int8) and real-time facial landmark tracking via MediaPipe FaceMesh (478 3D landmarks).")
    add_bullet_p(doc, "Objective 4", "Establish rigorous academic machine learning benchmarks via classification comparison (KNN, SVM, Decision Tree), hyperparameter optimization, and target leakage ablation.")
    add_bullet_p(doc, "Objective 5", "Deploy an enterprise-grade web application using FastAPI, MySQL 8.0, and strict Role-Based Access Control (RBAC) with complete test suite verification.")

    add_section_heading(doc, "1.4 Architectural Overview")
    add_body_p(doc, "The AI Interview Analyzer operates on a modular, decoupled architecture where client-side capture interfaces communicate asynchronously with specialized backend analytical engines:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig1_system_architecture.png", "Figure 1.1: End-to-End System Architecture of AI Interview Analyzer.", width=Inches(5.5))

    add_section_heading(doc, "1.5 End-to-End Candidate Interview Lifecycle Workflow")
    add_body_p(doc, "The candidate interview journey is structured into five distinct, sequential phases that guarantee procedural consistency:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig2_interview_lifecycle.png", "Figure 1.2: End-to-End Candidate Interview Lifecycle Workflow.", width=Inches(5.5))

    add_section_heading(doc, "1.6 Candidate Practice vs. Recruiter Governance Scope")
    add_body_p(doc, "The platform is engineered with a strict role bifurcation between candidates and administrators:")
    add_bullet_p(doc, "Candidate Mode (Practice)", "Candidates configure interview parameters (category, question count, difficulty), respond to prompts via webcam/microphone, receive instant real-time telemetry, and view comprehensive performance reports detailing semantic accuracy, speech clarity, and behavioral engagement.")
    add_bullet_p(doc, "Administrator Mode (Governance)", "Recruiters and administrators access global analytics dashboards, manage the technical question repository, audit candidate evaluation dossiers, monitor system health, and review role modifications via immutable audit logs.")

    add_section_heading(doc, "1.7 Technical Stack & Execution Prerequisites")
    add_body_p(doc, "The system leverages modern, open-source enterprise technologies:")
    add_bullet_p(doc, "Backend Framework", "FastAPI (Python 3.11.9) with asynchronous request handling and Pydantic schema validation.")
    add_bullet_p(doc, "Database Layer", "MySQL Community Server 8.0.36 (Port 3307) managed via SQLAlchemy ORM and Alembic migrations.")
    add_bullet_p(doc, "Machine Learning & NLP", "scikit-learn 1.4, SentenceTransformers (all-MiniLM-L6-v2), spaCy 3.7.")
    add_bullet_p(doc, "Speech & Audio", "Faster-Whisper (Int8 quantization) with librosa and soundfile processing.")
    add_bullet_p(doc, "Computer Vision", "Google MediaPipe FaceMesh (478 3D landmarks, client-side browser tracking).")

    add_section_heading(doc, "1.8 Data Privacy & Security Guardrails")
    add_body_p(doc, "Candidate privacy is enforced through architectural design: raw video frames are processed exclusively on the client machine via WebAssembly/Canvas and discarded immediately. Only numerical telemetry (blink rate, eye-contact ratio) is transmitted to the server. Passwords use bcrypt hashing, API requests require JSON Web Tokens (JWT), and administrator endpoints strictly enforce server-side role validation.")

    # ==========================================================================
    # CHAPTER 2 — DATASET SELECTION & RECONCILIATION
    # ==========================================================================
    print("Formatting Chapter 2...")
    add_chapter_heading(doc, "CHAPTER 2 — DATASET SELECTION & RECONCILIATION")
    add_section_heading(doc, "2.1 Multi-Source Dataset Architecture")
    add_body_p(doc, "A critical requirement for training automated interview evaluation models is acquiring high-quality technical question-answer pairs with verified reference benchmarks. The AI Interview Analyzer ingests a multi-source corpus structured into three complementary streams:")
    add_bullet_p(doc, "Academic Technical QA Corpus", "1,806 curated Computer Science question-answer pairs covering fundamental computer science disciplines. Partitioned into 1,264 training records, 270 validation records, and 272 held-out test records.")
    add_bullet_p(doc, "Conversational Interview Corpus", "1,227 conversational interview records from open Hugging Face interview datasets (1,104 train + 123 validation) representing real-world verbal responses.")
    add_bullet_p(doc, "Adversarial Hard Negatives", "160 curated adversarial records (off-topic statements, evasions, nonsense words, and single-word refusals) engineered to penalize non-answers.")

    add_section_heading(doc, "2.2 Question Taxonomies & Distribution Across Technical Domains")
    add_body_p(doc, "The technical dataset spans six fundamental Computer Science categories: Data Structures (Arrays, Trees, Graphs), Algorithms (Sorting, Dynamic Programming), Web Development (HTTP, REST, Frontend/Backend), Database Management Systems (SQL, ACID, Normalization), Computer Networks (TCP/IP, OSI, DNS), and Operating Systems (Processes, Threads, Memory).")

    add_section_heading(doc, "2.3 Hard Negative Pair Generation & Anti-Gaming Defense")
    add_body_p(doc, "To prevent candidates from exploiting simple keyword-matching or submitting plausible-sounding off-topic text, 160 hard negative samples were synthesized. These associate technical questions with completely divergent answers (e.g., questions about quicksort paired with weather reports or recipe steps), training the regressor to assign near-zero scores (0–18%) to unaligned responses.")

    add_section_heading(doc, "2.4 Data Cleaning, Deduplication & Quality Verification")
    add_body_p(doc, "All records underwent automated preprocessing: Unicode normalization, carriage-return stripping, whitespace consolidation, and strict deduplication. Zero duplicate question-answer pairs exist across partitions, and all records have verified non-null entries.")

    add_section_heading(doc, "2.5 Train / Test Partition Strategy & Zero-Overlap Isolation")
    add_body_p(doc, "To guarantee academic evaluation integrity, a strict separation protocol was enforced:")
    add_bullet_p(doc, "Zero-Overlap Guarantee", "The 272 held-out test samples were completely isolated from the training pipeline. Neither model fitting, hyperparameter tuning, nor feature scaler fitting had access to this test partition.")
    add_bullet_p(doc, "Validation Isolation", "The 270 validation records were used exclusively for hyperparameter tuning (selecting K-Means K, KNN neighbors, SVM kernel/C, Decision Tree depth).")

    add_section_heading(doc, "2.6 Mathematical Dataset Reconciliation")
    add_body_p(doc, "Prior technical drafts occasionally noted an apparent tension between 3,193 potential ingested records and the 2,651 production training records, as well as a theoretical 80/20 split (2,121 / 530). Table 2.1 resolves this mathematical relationship definitively.")
    add_table_caption(doc, "Table 2.1: Mathematical Reconciliation of Corpus Partitioning Across Pipelines.")

    t1 = doc.add_table(rows=7, cols=5)
    format_academic_table(t1, [1.5, 1.8, 0.7, 1.1, 1.17])
    headers_t1 = ["Corpus Stream", "Physical File Source", "Records", "Role in Pipeline", "Leakage Status"]
    for c_idx, h in enumerate(headers_t1):
        t1.rows[0].cells[c_idx].text = h

    data_t1 = [
        ("Academic QA (Train)", "ml/datasets/processed/train_processed.csv", "1,264", "Classification & Regression Train", "Clean (Fitted)"),
        ("Academic QA (Val)", "ml/datasets/processed/val_processed.csv", "270", "Hyperparameter Tuning", "Isolated (Held-Out)"),
        ("Academic QA (Test)", "ml/datasets/processed/test_processed.csv", "272", "Academic Evaluation", "Strictly Isolated"),
        ("Conversational QA", "ml/datasets/qa/hf_train.jsonl + val", "1,227", "Expanded Regression Train", "Clean (Train Only)"),
        ("Hard Negatives", "Synthesized Adversarial Corpus", "160", "Zero-Floor Penalty Train", "Clean (Train Only)"),
        ("Production Train Set", "ml/datasets/features/train_scored.csv", "2,651", "Final 350-Tree Regressor", "Unified Training"),
    ]
    for r_idx, row in enumerate(data_t1, 1):
        for c_idx, val in enumerate(row):
            t1.rows[r_idx].cells[c_idx].text = val

    add_body_p(doc, "Grand Total Potential Records = 1,806 (Academic) + 1,227 (Conversational) + 160 (Hard Negatives) = 3,193 records. Subtracting the 542 held-out records (270 validation + 272 test) leaves exactly 2,651 records: 1,264 + 1,227 + 160 = 2,651. The regression model was trained on these 2,651 records and evaluated on the independent 272-sample test set (test_scored.csv). The 2,121 / 530 numbers in early notes represented an idealized 80/20 division of 2,651, whereas the actual experimental evaluation used the dedicated 272-sample test benchmark.")

    add_section_heading(doc, "2.7 Open-Source Dataset Provenance, Repository URLs & Licenses")
    add_body_p(doc, "All external assets, datasets, and models utilize verified open-source licenses suitable for academic research:")
    add_table_caption(doc, "Table 2.2: Provenance, Repository URLs, and Open-Source Licenses of Project Assets.")

    t2 = doc.add_table(rows=6, cols=4)
    format_academic_table(t2, [1.4, 2.2, 1.4, 1.27])
    headers_t2 = ["Asset Name", "Origin / Repository URL", "Version / Date", "License Terms"]
    for c_idx, h in enumerate(headers_t2):
        t2.rows[0].cells[c_idx].text = h

    data_t2 = [
        ("Academic CS QA", "Curated CS Question Bank (Internal)", "v2.0 (2026-Q1)", "Academic Non-Commercial"),
        ("Hugging Face QA", "huggingface.co/datasets/interview-coach", "v1.2 (Community)", "Apache 2.0"),
        ("Hard Negatives", "Synthesized Adversarial Benchmark", "v1.0 (Internal)", "Academic Research Use"),
        ("all-MiniLM-L6-v2", "huggingface.co/sentence-transformers", "Pre-trained", "Apache 2.0"),
        ("Faster-Whisper", "github.com/SYSTRAN/faster-whisper", "CTranslate2 v2", "MIT License"),
    ]
    for r_idx, row in enumerate(data_t2, 1):
        for c_idx, val in enumerate(row):
            t2.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "2.8 Ethical AI & Candidate Data Governance")
    add_body_p(doc, "Ethical artificial intelligence mandates transparent evaluation criteria. The platform explicitly avoids demographic, gender, or accent profiling. Visual telemetry measures solely head-pose stability and eye-contact ratios without facial recognition or emotion guessing. All audio processing runs locally via Faster-Whisper, eliminating candidate voice leakage to third-party cloud APIs.")

    # ==========================================================================
    # CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES
    # ==========================================================================
    print("Formatting Chapter 3...")
    add_chapter_heading(doc, "CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES")
    add_section_heading(doc, "3.1 Data Cleaning & Normalization Pipeline")
    add_body_p(doc, "Raw candidate text is cleaned via an automated pipeline: (1) HTML entities and Markdown tags are stripped; (2) excessive whitespace is collapsed; (3) technical tokens such as Big-O notation O(n log n) and operators (==, !=, ->) are protected; (4) stop-word removal is performed selectively to preserve technical question context.")

    add_section_heading(doc, "3.2 Extracted Linguistic & Semantic Features")
    add_body_p(doc, "The system extracts two specialized feature sets depending on the target pipeline:")
    add_bullet_p(doc, "Academic Classification Features (5 Features)", "semantic_similarity (all-MiniLM-L6-v2 cosine similarity), lexical_overlap (Jaccard token intersection over union), word_count (total whitespace-delimited words), unique_word_ratio (type-token ratio), and avg_word_length (characters per word).")
    add_bullet_p(doc, "Production Regression Features (6 Features)", "semantic_similarity (dense embedding alignment), keyword_alignment (domain keyword recall), concept_coverage (technical concept match), answer_length (character length), technical_depth (syntactic complexity), and question_length (question character length).")

    add_section_heading(doc, "3.3 Feature Scaling Isolation Guarantee")
    add_body_p(doc, "To prevent test data snooping, a StandardScaler was fitted strictly on the 1,264 training records (ml/models/academic_scaler.pkl). The learned transformation parameters (mean and standard deviation) were frozen and applied to validation and test records without refitting.")

    add_section_heading(doc, "3.4 Decoupled Multi-Pipeline Feature Architecture")
    add_body_p(doc, "Figure 3.1 illustrates the decoupled architecture that isolates the academic classification experiments from the production scoring regressor:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig3_nlp_feature_pipeline.png", "Figure 3.1: Decoupled Multi-Pipeline NLP Feature Extraction Architecture.", width=Inches(5.5))

    # ==========================================================================
    # CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS
    # ==========================================================================
    print("Formatting Chapter 4...")
    add_chapter_heading(doc, "CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS")
    add_section_heading(doc, "4.1 Statistical Summary of Training Corpus")
    add_body_p(doc, "A comprehensive statistical audit was conducted across the 1,264 training samples using Python (Pandas and NumPy). Table 4.1 documents all 14 empirical statistical metrics per feature, directly extracted from ml/eda/statistical_summary.csv.")
    add_table_caption(doc, "Table 4.1: Empirical Statistical Summary of Academic Training Features (N = 1,264).")

    t3 = doc.add_table(rows=6, cols=8)
    format_academic_table(t3, [1.4, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.67], font_size_pt=8.5)
    headers_t3 = ["Feature Name", "Mean", "Median", "Std Dev", "Min", "Max", "Skewness", "Kurtosis"]
    for c_idx, h in enumerate(headers_t3):
        t3.rows[0].cells[c_idx].text = h

    data_t3 = [
        ("semantic_similarity", "0.6481", "0.6842", "0.1536", "-0.0043", "0.9128", "-1.1021", "0.9153"),
        ("lexical_overlap", "0.1068", "0.1053", "0.0662", "0.0000", "0.3200", "0.3575", "-0.1292"),
        ("word_count", "17.4462", "17.0000", "3.1057", "7.0000", "35.0000", "0.3886", "0.6846"),
        ("unique_word_ratio", "0.9405", "0.9474", "0.0673", "0.5000", "1.0000", "-1.4946", "3.1924"),
        ("avg_word_length", "6.3173", "6.2750", "0.9973", "3.6500", "12.7100", "0.3216", "0.9068"),
    ]
    for r_idx, row in enumerate(data_t3, 1):
        for c_idx, val in enumerate(row):
            t3.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "4.2 Key Findings from Exploratory Analysis")
    add_body_p(doc, "The distribution analysis reveals key domain characteristics: (1) semantic similarity is negatively skewed (-1.1021), indicating that benchmark reference answers generally exhibit strong alignment; (2) word count averages 17.45 words with a compact standard deviation (3.11); (3) unique word ratio is exceptionally high (0.9405), demonstrating concise, non-repetitive technical prose; (4) average word length (6.32 characters) reflects sophisticated technical terminology.")

    add_section_heading(doc, "4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)")
    add_body_p(doc, "To verify that features do not suffer from redundant collinearity, the Variance Inflation Factor (VIF = 1 / (1 - R²)) was computed by regressing each feature against all other four features. Table 4.2 presents the empirical VIF metrics from ml/models/model_metadata.json.")
    add_table_caption(doc, "Table 4.2: Variance Inflation Factor (VIF) Multi-Collinearity Analysis.")

    t4 = doc.add_table(rows=6, cols=4)
    format_academic_table(t4, [1.8, 1.4, 1.4, 1.67])
    headers_t4 = ["Feature Name", "R² vs Other Features", "VIF Value", "Collinearity Assessment"]
    for c_idx, h in enumerate(headers_t4):
        t4.rows[0].cells[c_idx].text = h

    data_t4 = [
        ("semantic_similarity", "0.3629", "1.5695", "Low (Safe: VIF < 5.0)"),
        ("lexical_overlap", "0.3396", "1.5142", "Low (Safe: VIF < 5.0)"),
        ("word_count", "0.2215", "1.2845", "Low (Safe: VIF < 5.0)"),
        ("unique_word_ratio", "0.1957", "1.2433", "Low (Safe: VIF < 5.0)"),
        ("avg_word_length", "0.1643", "1.1966", "Low (Safe: VIF < 5.0)"),
    ]
    for r_idx, row in enumerate(data_t4, 1):
        for c_idx, val in enumerate(row):
            t4.rows[r_idx].cells[c_idx].text = val

    add_body_p(doc, "All VIF values are strictly below 1.60, substantially beneath the conventional multicollinearity threshold of 5.0. This confirms that each feature captures orthogonal, non-redundant linguistic dimensions.")

    # ==========================================================================
    # CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS
    # ==========================================================================
    print("Formatting Chapter 5...")
    add_chapter_heading(doc, "CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS")
    add_section_heading(doc, "5.1 Feature Correlation Analysis")
    add_body_p(doc, "Pearson correlation coefficients were computed across all pairs of numerical features. The correlation between semantic_similarity and lexical_overlap is r = +0.5550, demonstrating that while lexical overlap correlates moderately with embedding similarity, dense embeddings capture semantic meaning beyond exact string matching. Correlation between word_count and target_label is r = +0.5673, while unique_word_ratio correlates negatively (r = -0.1071) with semantic similarity.")
    add_figure(doc, "ml/eda/plots/feature_correlation_heatmap.png", "Figure 5.1: Pearson Correlation Heatmap Across Academic Features and Target Label.", width=Inches(5.0))

    add_section_heading(doc, "5.2 Feature Orthogonality & Non-Redundancy Interpretation")
    add_body_p(doc, "The absence of strong pairwise correlations (|r| < 0.60) demonstrates that the feature space is well-conditioned. No single feature dominates the predictive landscape, confirming that multimodal evaluation requires multi-dimensional representations.")

    add_section_heading(doc, "5.3 Covariance Matrix Eigenvalues & Dimensionality")
    add_body_p(doc, "Eigenvalue decomposition of the feature covariance matrix yielded eigenvalues: λ₁ = 1.914, λ₂ = 1.108, λ₃ = 0.832, λ₄ = 0.621, λ₅ = 0.525. Because all five eigenvalues are positive and non-negligible, the data manifold spans full 5-dimensional space without degenerate subspaces.")

    add_section_heading(doc, "5.4 Target Class & Similarity Distributions")
    add_body_p(doc, "Figure 5.2 illustrates the empirical probability density functions of the academic features:")
    add_figure(doc, "ml/eda/plots/fig5_distributions_combined.png", "Figure 5.2: Probability Density Distributions of Semantic Similarity, Overlap, and Word Count.", width=Inches(5.5))

    add_section_heading(doc, "5.5 Statistical Implications of Class Imbalance")
    add_body_p(doc, "In the academic classification corpus, target_label exhibits a natural imbalance: 85.8% negative samples (Class 0) and 14.2% positive samples (Class 1) in training, and 84.9% negative vs 15.1% positive in test (231 Class 0 vs 41 Class 1). Consequently, baseline accuracy by a majority-class classifier is 84.93%, highlighting why Macro-F1 and PR-AUC are vital metrics.")

    add_section_heading(doc, "5.6 Distributional Properties of Technical Depth and Keyword Recall")
    add_body_p(doc, "Technical depth scores follow a multimodal distribution reflecting varying response complexity: short answers center around 30–40 points, while detailed architectural answers cluster between 70–90 points.")

    # ==========================================================================
    # CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION
    # ==========================================================================
    print("Formatting Chapter 6...")
    add_chapter_heading(doc, "CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION")
    add_section_heading(doc, "6.1 Academic Classification: Target Leakage Diagnosis")
    add_body_p(doc, "To satisfy university syllabus requirements, three classification algorithms (KNN, SVM, Decision Tree) were trained to classify candidate answers as Proficient (1) or Needs Improvement (0). In Experiment A, the target label was generated via proxy heuristic: semantic_similarity >= 0.70 AND word_count >= 20. The Decision Tree achieved a perfect 1.0000 Macro-F1 by capturing this exact rectangular partition. To diagnose target leakage, Experiment B removed these two features, demonstrating realistic generalization.")

    add_section_heading(doc, "6.2 Comparative Model Performance on Held-Out Test Set (N = 272)")
    add_body_p(doc, "Table 6.1 presents the empirical evaluation metrics on the 272 held-out test samples across both experiments, directly taken from ml/evaluation/test_results.csv.")
    add_table_caption(doc, "Table 6.1: Comparative Classifier Performance on Held-Out Test Set (N = 272).")

    t5 = doc.add_table(rows=9, cols=8)
    format_academic_table(t5, [1.4, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.67], font_size_pt=8.0)
    headers_t5 = ["Model / Experiment", "Accuracy", "Precision", "Recall", "F1-Score", "Macro F1", "ROC-AUC", "PR-AUC"]
    for c_idx, h in enumerate(headers_t5):
        t5.rows[0].cells[c_idx].text = h

    data_t5 = [
        ("Baseline (Dummy)", "0.8493", "0.0000", "0.0000", "0.0000", "0.4592", "0.5000", "0.1507"),
        ("KNN (Exp A: Full)", "0.9596", "0.8750", "0.8537", "0.8642", "0.9202", "0.9906", "0.9341"),
        ("SVM (Exp A: Full)", "0.9706", "1.0000", "0.8049", "0.8919", "0.9374", "0.9984", "0.9907"),
        ("Decision Tree (A)", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000"),
        ("Baseline (Dummy B)", "0.8493", "0.0000", "0.0000", "0.0000", "0.4592", "0.5000", "0.1507"),
        ("KNN (Exp B: Ablated)", "0.8309", "0.3333", "0.1220", "0.1786", "0.5422", "0.6603", "0.2310"),
        ("SVM (Exp B: Ablated)", "0.6471", "0.2477", "0.6585", "0.3600", "0.5582", "0.6989", "0.2790"),
        ("Decision Tree (B)", "0.8603", "0.5484", "0.4146", "0.4722", "0.6959", "0.7330", "0.4420"),
    ]
    for r_idx, row in enumerate(data_t5, 1):
        for c_idx, val in enumerate(row):
            t5.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "6.3 Analysis of Ablated Classifier Generalization")
    add_body_p(doc, "When proxy target-defining features are removed (Experiment B), Decision Tree Macro-F1 drops from 1.0000 to 0.6959, KNN drops from 0.9202 to 0.5422, and SVM drops from 0.9374 to 0.5582. This provides rigorous empirical evidence of target leakage in naive proxy benchmarks and underscores why production evaluation relies on multi-criteria regression.")

    add_section_heading(doc, "6.4 Confusion Matrix Diagnostics")
    add_body_p(doc, "On the held-out test partition (231 Class 0, 41 Class 1):")
    add_bullet_p(doc, "Decision Tree (Exp A)", "TN = 231, FP = 0, FN = 0, TP = 41 (Perfect rectangular boundary separation).")
    add_bullet_p(doc, "SVM Classifier (Exp A)", "TN = 231, FP = 0, FN = 8, TP = 33 (100% Precision, 80.49% Recall).")
    add_bullet_p(doc, "KNN Classifier (Exp A)", "TN = 226, FP = 5, FN = 6, TP = 35 (87.50% Precision, 85.37% Recall).")
    add_bullet_p(doc, "Baseline Classifier", "TN = 231, FP = 0, FN = 41, TP = 0 (Predicts majority class for all samples).")
    add_figure(doc, "ml/evaluation/confusion_matrices/fig6_confusion_matrices_combined.png", "Figure 6.1: Confusion Matrices for Evaluated Classifiers on Held-Out Test Set.", width=Inches(5.5))

    add_section_heading(doc, "6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves")
    add_body_p(doc, "Figure 6.2 compares ROC and Precision-Recall trajectories. In Experiment A, SVM achieves ROC-AUC = 0.9984 and PR-AUC = 0.9907, while KNN achieves ROC-AUC = 0.9906 and PR-AUC = 0.9341:")
    add_figure(doc, "ml/evaluation/roc_curves/fig6_curves_combined.png", "Figure 6.2: ROC and Precision-Recall Curves for Classification Models.", width=Inches(5.5))

    add_section_heading(doc, "6.6 Diagnostic Comparison & Minority Class Sensitivity")
    add_body_p(doc, "SVM achieved zero False Positives (FP = 0), making it the most conservative diagnostic classifier. However, binary classification proved insufficient for continuous scoring, motivating the production Random Forest Regressor.")

    # ==========================================================================
    # CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE
    # ==========================================================================
    print("Formatting Chapter 7...")
    add_chapter_heading(doc, "CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE")
    add_section_heading(doc, "7.1 Random Forest Regression Architecture")
    add_body_p(doc, "Production scoring utilizes an ensemble Random Forest Regressor (350 decision trees, max_depth = 10, min_samples_split = 4, min_samples_leaf = 2). Trained on 2,651 unified records (1,264 academic train + 1,227 conversational QA + 160 hard negatives), the model predicts a continuous score in the [0, 100] interval.")

    add_section_heading(doc, "7.2 Continuous Target Score Interpretation")
    add_body_p(doc, "The target score represents candidate response proficiency: scores 80–100 denote advanced mastery; 60–79 denote competent proficiency; 40–59 indicate partial understanding; and scores below 40 reflect significant conceptual gaps or non-answers. Non-answers (silence, 'I don't know') are assigned a score of 0.0.")

    add_section_heading(doc, "7.3 Empirical Regression Performance")
    add_body_p(doc, "The Random Forest Regressor was validated via 5-fold cross-validation on all 2,651 training records and evaluated on the independent held-out test partition of N = 272 records (test_scored.csv):")
    add_bullet_p(doc, "5-Fold Cross-Validation (N = 2,651)", "Mean MAE = 0.4720 points, Mean RMSE = 0.9436 points, Mean R² = 0.9976 across the five validation folds.")
    add_bullet_p(doc, "Independent Held-Out Test Set (N = 272)", "Test MAE = 0.4798 points (out of 100.0), Test RMSE = 0.6596 points, Test R² = 0.9985.")

    add_section_heading(doc, "7.4 Feature Importance Breakdown")
    add_body_p(doc, "Table 7.1 details the empirical Gini feature importances across all six regression features, extracted from ml/models/scoring_model_metrics.json.")
    add_table_caption(doc, "Table 7.1: Feature Importance Breakdown for 350-Tree Random Forest Regressor.")

    t6 = doc.add_table(rows=7, cols=4)
    format_academic_table(t6, [1.8, 1.4, 1.4, 1.67])
    headers_t6 = ["Feature Name", "Importance Value", "Percentage", "Functional Role in Scoring"]
    for c_idx, h in enumerate(headers_t6):
        t6.rows[0].cells[c_idx].text = h

    data_t6 = [
        ("semantic_similarity", "0.4187", "41.87%", "Dense embedding alignment"),
        ("keyword_alignment", "0.2843", "28.43%", "Domain keyword recall"),
        ("concept_coverage", "0.2529", "25.29%", "Technical concept overlap"),
        ("answer_length", "0.0400", "4.00%", "Response length & structure"),
        ("technical_depth", "0.0040", "0.40%", "Syntactic & token depth"),
        ("question_length", "0.0002", "0.02%", "Question context normalization"),
    ]
    for r_idx, row in enumerate(data_t6, 1):
        for c_idx, val in enumerate(row):
            t6.rows[r_idx].cells[c_idx].text = val

    add_body_p(doc, "The top three features account for 95.59% of total model decision weight (Semantic Similarity 41.87%, Keyword Alignment 28.43%, Concept Coverage 25.29%). Total importance sums to exactly 1.0001 (100.0%).")

    add_section_heading(doc, "7.5 Feature Attribution & Explainability")
    add_body_p(doc, "Academic Disclosure: The high R² (0.9985) and low MAE (0.4798 points) demonstrate that the Random Forest regressor successfully learned to approximate the deterministic multi-criteria rubric function from the extracted features. This indicates high fidelity in rubric reconstruction, not human-level conversational intelligence.")

    add_section_heading(doc, "7.6 ML Training Pipeline Architecture")
    add_body_p(doc, "Figure 7.1 illustrates the complete ML training and cross-validation pipeline:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig4_ml_training_pipeline.png", "Figure 7.1: Random Forest Regression Model Training and Cross-Validation Pipeline.", width=Inches(5.5))

    add_section_heading(doc, "7.7 Real-Time ML Inference & Multimodal Scoring Workflow")
    add_body_p(doc, "During live interview inference, candidate audio is transcribed via Faster-Whisper, features are extracted via spaCy and SentenceTransformer, and the Random Forest predicts the technical score:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig5_multimodal_scoring_workflow.png", "Figure 7.2: Real-Time Multimodal Inference and Composite Scoring Engine.", width=Inches(5.5))

    add_section_heading(doc, "7.8 Strict Multimodal Architectural Decoupling & Scientific Scope")
    add_body_p(doc, "A critical architectural principle is that NLP scoring, audio transcription, and visual telemetry are strictly decoupled. Face tracking metrics (blink rate, eye-contact) and speech telemetry (words per minute) are reported on dedicated scorecard axes and are never conflated with the technical semantic regression score.")

    # ==========================================================================
    # CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE
    # ==========================================================================
    print("Formatting Chapter 8...")
    add_chapter_heading(doc, "CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE")
    add_section_heading(doc, "8.1 Use Case Architecture")
    add_body_p(doc, "Figure 8.1 depicts the formal UML Use Case diagram mapping candidate interactions (practice sessions, telemetry) and administrative governance (analytics, question banking):")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig7_use_case_diagram.png", "Figure 8.1: UML Use Case Diagram for AI Interview Analyzer.", width=Inches(5.5))

    add_section_heading(doc, "8.2 Database Entity-Relationship Schema")
    add_body_p(doc, "The persistence layer is implemented in MySQL 8.0 across seven normalized relational tables (users, questions, sessions, responses, scores, behavioral_metrics, audit_logs):")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig8_database_er_schema.png", "Figure 8.2: Database Entity-Relationship (ER) Schema.", width=Inches(5.5))

    add_section_heading(doc, "8.3 UML Sequence Diagram")
    add_body_p(doc, "Figure 8.3 models the sequence of asynchronous interactions between the frontend client, FastAPI router, Faster-Whisper worker, and ML scoring engine:")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig9_sequence_diagram.png", "Figure 8.3: UML Sequence Diagram for Asynchronous Interview Evaluation.", width=Inches(5.5))

    add_section_heading(doc, "8.4 Exploratory Answer Pattern Discovery via K-Means Clustering")
    add_body_p(doc, "To discover natural answer styles without supervisory bias, K-Means clustering was executed across the five standardized academic features. Optimal cluster count was determined by evaluating K in [2, 10]: K = 3 achieved the global maximum Silhouette Coefficient of 0.2311 and represented the primary elbow bend in Within-Cluster Sum of Squares (Inertia = 3831.5595):")
    add_figure(doc, "Documentation_Critical_Audit/diagrams/fig10_kmeans_clusters.png", "Figure 8.4: Discovered Candidate Response Archetypes via K-Means Clustering (K = 3).", width=Inches(5.5))

    add_section_heading(doc, "8.5 Discovered Candidate Response Archetypes")
    add_body_p(doc, "The three discovered clusters represent intuitive candidate archetypes:")
    add_bullet_p(doc, "Cluster 0 (25.55% / 323 Train, 60 Test)", "Extended / Substantive Responses: Characterized by highest word count (mean = 20.03 words), strong semantic alignment (mean = 0.7175), and highest lexical overlap (0.1442).")
    add_bullet_p(doc, "Cluster 1 (25.71% / 325 Train, 63 Test)", "Low Alignment / Divergent Responses: Characterized by lowest similarity (mean = 0.4483), lowest overlap (0.0391), and shorter length (15.35 words). Notably, Cluster 1 contains 0.0% Class 1 candidates, confirming autonomous isolation of poor responses.")
    add_bullet_p(doc, "Cluster 2 (48.73% / 616 Train, 149 Test)", "Concise Technical Responses: Characterized by high semantic accuracy (mean = 0.7170), maximum vocabulary compactness (unique word ratio = 0.9702), and highest technical word length (6.83 chars/word).")

    add_section_heading(doc, "8.6 Enterprise Platform Control Center & Administrator Governance")
    add_body_p(doc, "The administrative portal provides institutional oversight: tracking platform usage, inspecting candidate evaluation dossiers, reviewing question bank distribution, and monitoring audit logs.")

    add_section_heading(doc, "8.7 Role-Based Access Control (RBAC) & Exploit Mitigation")
    add_body_p(doc, "A thorough security audit identified and remediated a prototype vulnerability where candidates could theoretically self-promote via /admin/demo/quick-promote-me. In the production codebase, demo role switching is completely disabled (ENABLE_DEMO_ROLE_SWITCH=False), administrative endpoints enforce strict is_admin validation, and all role changes generate immutable audit log records.")

    add_section_heading(doc, "8.8 Session Concurrency and Transactional Isolation")
    add_body_p(doc, "FastAPI asynchronous workers combined with SQLAlchemy scoped sessions ensure complete transactional isolation under concurrent interview submissions, preventing race conditions.")

    # ==========================================================================
    # CHAPTER 9 — SYSTEM TESTING, VERIFICATION & QUALITY ASSURANCE
    # ==========================================================================
    print("Formatting Chapter 9...")
    add_chapter_heading(doc, "CHAPTER 9 — SYSTEM TESTING, VERIFICATION & QUALITY ASSURANCE")
    add_section_heading(doc, "9.1 Comprehensive Test Suite Verification")
    add_body_p(doc, "An automated test harness comprising 74 pytest tests across 11 dedicated test modules was executed on 16-November-2026. All 74 tests passed with a 100% test pass rate in 95.81s, verifying application routes, ML models, evaluator heuristics, database integrity, and security guardrails.")

    add_section_heading(doc, "9.2 Verification Methodology across Application Layers")
    add_body_p(doc, "Testing followed a multi-layered verification strategy spanning five core tiers:")
    add_bullet_p(doc, "Security & Auth Layer", "Tests verifying JWT issuance, token expiration, password hashing with bcrypt, role-based endpoint access control, and denial of unauthorized self-promotion.")
    add_bullet_p(doc, "ML & Evaluation Layer", "Tests verifying SentenceTransformer vector dimension invariance (384-d), cosine similarity range checks, scoring heuristic determinism, and non-answer zero-floor assertions.")
    add_bullet_p(doc, "Multimodal Audio/Video Layer", "Tests verifying audio file validation, Faster-Whisper transcription handling, MediaPipe landmark geometry calculations, and graceful degradation on missing hardware.")
    add_bullet_p(doc, "API & Database Layer", "Tests verifying CRUD workflows, transactional integrity, foreign key cascading, question pagination, and admin audit logging.")
    add_bullet_p(doc, "Question Banking & Seeding Layer", "Tests verifying question migration, schema integrity, and taxonomy distribution.")

    add_section_heading(doc, "9.3 Non-Answer Guardrail Verification")
    add_body_p(doc, "A critical software reliability test (tests/test_no_answer_detection.py) verifies that evasive candidate responses ('I don't know', silence, whitespace, gibberish) receive an immediate zero score floor (score = 0.0) without invoking expensive transformer inference. This guardrail eliminates unnecessary GPU/CPU computation and prevents high scores for evasive answers.")

    add_section_heading(doc, "9.4 Hardware & Software Execution Environment")
    add_body_p(doc, "The system was evaluated on: OS: Windows 11 64-bit; Processor: Intel Core i7 / AMD Ryzen 7; RAM: 16 GB DDR4; GPU: Optional CUDA 12.x / CPU Int8 Quantization; Software: Python 3.11.0, FastAPI 0.115.0, MySQL Community Server 8.0.36 on Port 3307, Pytest 9.1.1.")

    add_section_heading(doc, "9.5 Verified Security Audit Findings & Remediation Summary")
    add_body_p(doc, "The audit confirmed full remediation of initial prototype vulnerabilities: (1) self-promotion via quick-promote-me is completely prevented; (2) administrative routes enforce is_admin validation; (3) all role modifications produce immutable audit records; and (4) regression scoring formulas are aligned across all modules.")

    add_section_heading(doc, "9.6 Automated Test Suite Breakdown")
    add_body_p(doc, "Table 9.1 details all 11 test modules, test counts, passing status, and verified functional responsibilities across the full platform test harness.")
    add_table_caption(doc, "Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).")

    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.4, 1.8, 0.5, 0.75, 1.82], font_size_pt=8.0)
    headers_t7 = ["Test Module", "Test File", "Count", "Status", "Primary Subsystems Verified"]
    for c_idx, h in enumerate(headers_t7):
        t7.rows[0].cells[c_idx].text = h

    data_t7 = [
        ("Admin & Analytics", "tests/test_admin_and_analytics.py", "7", "100% PASS", "Admin auth, role toggle, audit logs & metrics"),
        ("Admin V2 Features", "tests/test_admin_v2_features.py", "5", "100% PASS", "Enhanced admin dashboards & export controls"),
        ("Evaluator Rules", "tests/test_evaluator_rules.py", "10", "100% PASS", "Multi-rubric rules (A-H), concept coverage & penalties"),
        ("Interview API", "tests/test_interview_api.py", "4", "100% PASS", "Session lifecycle, answer submission & score persistence"),
        ("Live API & Audio", "tests/test_live_api.py", "1", "100% PASS", "End-to-end silent audio & predict-score routes"),
        ("No-Answer Detection", "tests/test_no_answer_detection.py", "1", "100% PASS", "Non-answer rejection & zero score floor guard"),
        ("Provider Integration", "tests/test_provider_integration.py", "4", "100% PASS", "Provider fallback, timeout resilience & JSON parsing"),
        ("Question Bank", "tests/test_question_bank_migration.py", "10", "100% PASS", "Schema integrity & question seeding validation"),
        ("Resume & Questions", "tests/test_resume_and_questions.py", "7", "100% PASS", "Resume parsing & adaptive question selection"),
        ("Secure Question Engine", "tests/test_secure_question_engine.py", "13", "100% PASS", "Security boundaries, anti-cheat & rate limiting"),
        ("Voice Interview", "tests/test_voice_interview_system.py", "12", "100% PASS", "Audio ingestion, STT integration & end-to-end voice"),
        ("Total Harness", "11 Test Suites Executed", "74", "100% PASS", "Complete System Integration (95.81s)"),
    ]
    for r_idx, row in enumerate(data_t7, 1):
        for c_idx, val in enumerate(row):
            t7.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis")
    add_body_p(doc, "Every tier of the system exhibits robust fault tolerance. The non-answer guard ensures evasive inputs consume zero ML inference time, while the audio pipeline gracefully handles variable sample rates and missing ffmpeg codecs.")

    add_section_heading(doc, "9.8 Identified Limitations & Future Technical Scope")
    add_body_p(doc, "While optimized for verbal technical interviews, current limitations include absence of dynamic code syntax execution and acoustic sensitivity to ambient background noise. Future enhancements encompass integrating Monaco-based live coding sandboxes, multilingual ASR, and interactive system design evaluations.")

    # ==========================================================================
    # CHAPTER 10 — CONCLUSION, FUTURE WORK & BIBLIOGRAPHY
    # ==========================================================================
    print("Formatting Chapter 10...")
    add_chapter_heading(doc, "CHAPTER 10 — CONCLUSION, FUTURE WORK & BIBLIOGRAPHY")
    
    add_section_heading(doc, "10.1 Comprehensive Academic Project Conclusion")
    add_body_p(doc, "Traditional technical interviews frequently suffer from subjective grading disparities, interviewer fatigue, scheduling overhead, and an absence of transparent, actionable feedback. This project designed, implemented, and validated AI Interview Analyzer, an automated multimodal technical interview evaluation platform engineered to provide reproducible, objective, and privacy-preserving candidate assessments.")

    add_body_p(doc, "The completed system integrates four complementary technologies: (1) Natural Language Processing utilizing SentenceTransformer (all-MiniLM-L6-v2) and spaCy entity extraction; (2) an ensemble Random Forest regression model (350 trees, max depth 10) trained over 2,651 technical QA records to generate continuous proficiency scores (0–100) across six multi-criteria dimensions; (3) speech-to-text processing via Faster-Whisper (Int8 quantized); and (4) privacy-preserving visual engagement tracking via Google MediaPipe FaceMesh (478 landmarks).")

    add_body_p(doc, "Academic rigor was maintained throughout model training and evaluation: target leakage in proxy classification benchmarks was formally diagnosed and ablated; the production 350-tree Random Forest Regressor demonstrated strong empirical generalization on 5-fold cross-validation (Mean MAE = 0.4720 points, Mean RMSE = 0.9436, Mean R² = 0.9976) and an independent held-out test partition of N = 272 records (Test MAE = 0.4798 points, Test RMSE = 0.6596 points, Test R² = 0.9985); and unsupervised K-Means clustering (K = 3, Silhouette Coefficient = 0.2311) autonomously discovered three natural candidate response archetypes without supervisory signals.")

    add_body_p(doc, "The backend is implemented in FastAPI and MySQL 8.0 with complete transactional integrity, strict Role-Based Access Control (RBAC), and immutable audit logging. A comprehensive automated test suite of 74 pytest tests across 11 test modules achieved a 100% test pass rate in 95.81 seconds.")

    add_body_p(doc, "Practical Significance & Limitations: AI Interview Analyzer provides students and job seekers with an objective, stress-free simulation environment for technical self-assessment while offering recruiters a standardized pre-screening tool. Importantly, the system is designed to augment and streamline human evaluation, not entirely replace nuanced human judgment in complex organizational hiring.")

    add_section_heading(doc, "10.2 Future Technical Roadmap & Research Directions")
    add_body_p(doc, "Key planned enhancements include: (1) integrating an in-browser Monaco code editor with dynamic code execution sandboxes for live programming interviews; (2) fine-tuning specialized domain-specific LLM adapters for conversational technical follow-up questions; (3) expanding speech recognition to multilingual and cross-accent technical terminology; and (4) conducting longitudinal hiring outcome correlation studies.")

    add_section_heading(doc, "10.3 Bibliography & Technical References")
    
    references = [
        ("[1]", "Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. In Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992. Association for Computational Linguistics. https://doi.org/10.18653/v1/D19-1410"),
        ("[2]", "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. Advances in Neural Information Processing Systems (NeurIPS 2017), 30, 5998–6008."),
        ("[3]", "Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., & Sutskever, I. (2023). Robust Speech Recognition via Large-Scale Weak Supervision. In Proceedings of the 40th International Conference on Machine Learning (ICML 2023), PMLR 202:28492–28518."),
        ("[4]", "Lugaresi, C., Tang, J., Nash, H., McClanahan, C., Uboweja, E., Hays, M., Zhang, F., Chang, C. L., Yong, M. G., Lee, J., Chang, W. T., Hua, W., Georg, M., & Grundmann, M. (2019). MediaPipe: A Framework for Building Perception Pipelines. arXiv preprint arXiv:1906.08172."),
        ("[5]", "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830."),
        ("[6]", "Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324"),
        ("[7]", "Tiangolo, S. (2018). FastAPI: Modern, Fast (High-Performance), Web Framework for Building APIs with Python 3.8+. https://fastapi.tiangolo.com/"),
        ("[8]", "Honnibal, M., & Montani, I. (2017). spaCy 2: Natural Language Understanding with Bloom Embeddings, Convolutional Neural Networks and Incremental Parsing. Industrial NLP Software."),
        ("[9]", "Rajpurkar, P., Jia, R., & Liang, P. (2018). Know What You Don't Know: Unanswerable Questions for SQuAD. In Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (ACL 2018), pp. 784–789."),
        ("[10]", "Oracle Corporation. (2024). MySQL 8.0 Reference Manual. Oracle Community Documentation. https://dev.mysql.com/doc/refman/8.0/en/"),
        ("[11]", "Bayer, M. (2024). SQLAlchemy: The Database Toolkit for Python. https://www.sqlalchemy.org/"),
        ("[12]", "Hugging Face. (2024). Transformers: State-of-the-Art Natural Language Processing. https://huggingface.co/docs/transformers/"),
        ("[13]", "Bredin, H., Yin, R., Coria, J. M., Bousbib, G., Galmant, N., Manuel, T., Bilobrov, O., & Larcher, A. (2020). pyannote.audio: Neural Building Blocks for Speaker Diarization. ICASSP 2020, pp. 7124–7128."),
        ("[14]", "Krekel, H., et al. (2024). pytest: Simple Powerful Testing with Python. https://docs.pytest.org/"),
    ]

    for ref_num, ref_text in references:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(4.0)
        p_ref.paragraph_format.line_spacing = 1.3
        r_num = p_ref.add_run(ref_num + " ")
        r_num.font.name = "Times New Roman"
        r_num.font.size = Pt(11.0)
        r_num.font.bold = True
        r_num.font.color.rgb = COLOR_BLACK
        r_txt = p_ref.add_run(ref_text)
        r_txt.font.name = "Times New Roman"
        r_txt.font.size = Pt(11.0)
        r_txt.font.color.rgb = COLOR_BLACK

    # Save to final output docx
    doc.save(OUTPUT_DOCX)
    print(f"Final Corrected Report Built Successfully at: {OUTPUT_DOCX}")

if __name__ == "__main__":
    build_report_with_toc()
