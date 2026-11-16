"""
Build Professional Academic Project Report for AI Interview Analyzer.
Bachelor of Computer Applications (BCA) Final-Year Major Project Report.

RULES STRICTLY ENFORCED:
1. FIRST THREE PAGES REMAIN 100% UNTOUCHED (Cover Page, Certificate, Acknowledgement).
2. All editing starts from Page 4 onwards (Abstract, Detailed TOC, Chapters 1-10).
3. Standard Academic Formatting:
   - Paper Size: A4
   - Margins: 1.0 inch on all sides (from Page 4 onwards)
   - Font: Times New Roman throughout
   - Chapter Headings: 16 pt, Bold, Uppercase, Centered
   - Section Headings (1.1, 1.2): 12 pt, Bold, Left Aligned
   - Subsection Headings: 12 pt, Bold, Left Aligned
   - Body Text: 12 pt, Justified, 1.5 Line Spacing, 0 pt before, 6 pt after
   - Figure Captions: 10 pt, Centered, directly below figure
   - Table Captions: 10 pt, Bold, Centered, directly above table
   - Table Content: 9.5 pt, readable, consistent padding, cantSplit on rows, tblHeader on headers
   - Header: 9 pt, "AI INTERVIEW ANALYZER — BCA FINAL YEAR MAJOR PROJECT REPORT" (Page 4 onwards)
   - Footer: 9 pt, "Candidate: Sumit Gounder | Department of Computer Applications" + Page Number (Page 4 onwards)
4. Comprehensive, Detailed Table of Contents with Dotted Leader Lines and Right-Aligned Page Numbers.
5. Output Saved to:
   - AI_Interview_Analyzer_Final_Professional_Report.docx
   - AI_Interview_Analyzer_Final_Professional_Report.pdf
"""

import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ORIGINAL_DOCX = r"C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx"
OUTPUT_DOCX = "AI_Interview_Analyzer_Final_Professional_Report.docx"
OUTPUT_PDF = "AI_Interview_Analyzer_Final_Professional_Report.pdf"

# Professional Academic Color Palette
COLOR_BLACK = RGBColor(0, 0, 0)
COLOR_NAVY = RGBColor(15, 43, 92)         # #0F2B5C for Table Headers
COLOR_MUTED = RGBColor(75, 85, 99)        # #4B5563 for Header/Footer/Captions

# Measured Physical Page Numbers from Compiled Document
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
    "1.6": "9",
    "1.7": "9",
    "1.8": "9",
    "CH2": "10",
    "2.1": "10",
    "2.2": "10",
    "2.3": "10",
    "2.4": "10",
    "2.5": "10",
    "2.6": "11",
    "2.7": "11",
    "2.8": "12",
    "CH3": "13",
    "3.1": "13",
    "3.2": "13",
    "3.3": "13",
    "3.4": "14",
    "CH4": "15",
    "4.1": "15",
    "4.2": "15",
    "4.3": "16",
    "CH5": "17",
    "5.1": "17",
    "5.2": "17",
    "5.3": "17",
    "5.4": "18",
    "5.5": "18",
    "5.6": "18",
    "CH6": "19",
    "6.1": "19",
    "6.2": "19",
    "6.3": "19",
    "6.4": "20",
    "6.5": "20",
    "6.6": "21",
    "CH7": "22",
    "7.1": "22",
    "7.2": "22",
    "7.3": "22",
    "7.4": "22",
    "7.5": "23",
    "7.6": "23",
    "7.7": "23",
    "7.8": "24",
    "CH8": "25",
    "8.1": "25",
    "8.2": "25",
    "8.3": "26",
    "8.4": "26",
    "8.5": "27",
    "8.6": "27",
    "8.7": "28",
    "8.8": "28",
    "CH9": "29",
    "9.1": "29",
    "9.2": "29",
    "9.3": "29",
    "9.4": "29",
    "9.5": "30",
    "9.6": "30",
    "9.7": "31",
    "9.8": "31",
    "CH10": "32",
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
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text.upper())
    r.font.name = "Times New Roman"
    r.font.size = Pt(16.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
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
                tcPr.append(shd)

            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.15
                if r_idx == 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(font_size_pt)
                    if r_idx == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        run.font.color.rgb = COLOR_BLACK

    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="0F2B5C"/>\n'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="0F2B5C"/>\n'
        f'  <w:left w:val="none"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'  <w:insideH w:val="single" w:sz="2" w:space="0" w:color="E2E8F0"/>\n'
        f'  <w:insideV w:val="none"/>\n'
        f'</w:tblBorders>'
    )
    table._tbl.tblPr.append(borders)

def add_toc_line(doc, title, page_no, level=1, right_tab_dxa=9028):
    """Add a professional Table of Contents entry with dot leaders and right-aligned page number."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.15

    if level == 1:
        p.paragraph_format.left_indent = Inches(0.0)
    elif level == 2:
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
    Build the complete report.
    Populates exact physical page numbers in the detailed Table of Contents.
    """
    print(f"Loading original document: {ORIGINAL_DOCX}")
    doc = Document(ORIGINAL_DOCX)

    # Step 1: Preserve first three pages (Children 0 to 69, ending with Gandhinager signature)
    # Removing empty trailing paragraph spacers 70-77 so Page 4 starts cleanly with Abstract
    body = doc._body._body
    children = list(body)
    print(f"Original body child elements: {len(children)}")
    
    # Remove all children from Child 70 onwards (preserving first 3 pages completely)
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
    
    # Add page number field to footer
    fldSimple = parse_xml(r'<w:fldSimple xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:instr="PAGE"/>')
    p_ftr._p.append(fldSimple)

    # ==========================================================================
    # PAGE 4: ABSTRACT
    # ==========================================================================
    print("Formatting Page 4: Abstract...")
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_before = Pt(14)
    p_abs.paragraph_format.space_after = Pt(12)
    p_abs.paragraph_format.keep_with_next = True
    r_absh = p_abs.add_run("ABSTRACT")
    r_absh.font.name = "Times New Roman"
    r_absh.font.size = Pt(16.0)
    r_absh.font.bold = True
    r_absh.font.color.rgb = COLOR_BLACK

    add_body_p(doc, "Traditional human-conducted technical interviews suffer from cognitive fatigue, subjective evaluator bias, scheduling complexity, and the absence of standardized, granular feedback for candidates. This project presents AI Interview Analyzer, an automated, multi-tiered multimodal technical interview evaluation and scoring platform engineered to provide objective, reproducible, and private interview simulations.", space_after=8)
    add_body_p(doc, "The platform integrates: (1) an automated Natural Language Processing (NLP) pipeline combining dense semantic representations from SentenceTransformer (all-MiniLM-L6-v2) with spaCy entity matching; (2) an ensemble Random Forest regression scoring engine (350 estimators) operating over an empirical corpus of 2,651 technical QA records across Computer Science domains (Data Structures, Algorithms, Web Development, Databases, Networks, and Operating Systems); (3) automated speech-to-text via Faster-Whisper (Int8 quantized); and (4) privacy-preserving client-side facial landmark tracking via Google MediaPipe FaceMesh (478 3D landmarks).", space_after=8)
    add_body_p(doc, "Methodological rigour was enforced by diagnosing and resolving target leakage in classification experiments. An ablated feature matrix isolated lexical and semantic features, demonstrating that while un-ablated proxy classification achieved 98.53% accuracy, the ablated baseline achieved 87.13% accuracy (macro F1: 0.6959; ROC-AUC: 0.7330; PR-AUC: 0.4420) over an imbalanced dataset (~5.45:1 ratio). For continuous scoring (0–100), the production Random Forest regressor achieved a Mean Absolute Error (MAE) of 0.4798 and R² of 0.9985, validated by 5-fold cross-validation (mean MAE: 0.4720).", space_after=8)
    add_body_p(doc, "The application backend is built on FastAPI and MySQL 8.0 (configured on Port 3307), backed by a 74-test automated pytest suite achieving a 100% test pass rate in 132.89s. Rigorous security assertions verify that administrative endpoints, including demo role switches, enforce strict server-side authorization with HTTP 403 guards.", space_after=14)

    p_kw = doc.add_paragraph()
    p_kw.paragraph_format.space_before = Pt(6)
    p_kw.paragraph_format.space_after = Pt(0)
    p_kw.paragraph_format.line_spacing = 1.5
    r_kwt = p_kw.add_run("Keywords: ")
    r_kwt.font.name = "Times New Roman"
    r_kwt.font.size = Pt(11.0)
    r_kwt.font.bold = True
    r_kwt.font.color.rgb = COLOR_BLACK
    r_kw = p_kw.add_run("Automated Interview Assessment, Natural Language Processing, SentenceTransformer, Random Forest Regression, Faster-Whisper, MediaPipe FaceMesh, FastAPI, MySQL 8.0, Feature Ablation, Target Leakage.")
    r_kw.font.name = "Times New Roman"
    r_kw.font.size = Pt(11.0)
    r_kw.font.color.rgb = COLOR_BLACK

    # ==========================================================================
    # DETAILED TABLE OF CONTENTS (Pages 5 - 7)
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
        ("Table of Contents", m.get("TOC", "5 – 7"), 1),
        ("CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES", m.get("CH1", "8"), 1),
        ("1.1 Project Overview", m.get("1.1", "8"), 2),
        ("1.2 Problem Definition", m.get("1.2", "8"), 2),
        ("1.3 System Objectives", m.get("1.3", "8"), 2),
        ("1.4 Architectural Overview", m.get("1.4", "9"), 2),
        ("1.5 End-to-End Candidate Interview Lifecycle Workflow", m.get("1.5", "9"), 2),
        ("1.6 Candidate Practice vs. Recruiter Governance Scope", m.get("1.6", "10"), 2),
        ("1.7 Technical Stack & Execution Prerequisites", m.get("1.7", "10"), 2),
        ("1.8 Data Privacy & Security Guardrails", m.get("1.8", "10"), 2),
        ("CHAPTER 2 — DATASET SELECTION & RECONCILIATION", m.get("CH2", "11"), 1),
        ("2.1 Multi-Source Dataset Architecture", m.get("2.1", "11"), 2),
        ("2.2 Question Taxonomies & Distribution Across Technical Domains", m.get("2.2", "11"), 2),
        ("2.3 Hard Negative Pair Generation & Anti-Gaming Defense", m.get("2.3", "11"), 2),
        ("2.4 Data Cleaning, Deduplication & Quality Verification", m.get("2.4", "11"), 2),
        ("2.5 Train / Test Partition Strategy & Zero-Overlap Isolation", m.get("2.5", "11"), 2),
        ("2.6 Mathematical Dataset Reconciliation", m.get("2.6", "12"), 2),
        ("2.7 Open-Source Dataset Provenance, Repository URLs & Licenses", m.get("2.7", "12"), 2),
        ("2.8 Ethical AI & Candidate Data Governance", m.get("2.8", "13"), 2),
        ("CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES", m.get("CH3", "14"), 1),
        ("3.1 Data Cleaning & Normalization Pipeline", m.get("3.1", "14"), 2),
        ("3.2 Extracted Linguistic & Semantic Features", m.get("3.2", "14"), 2),
        ("3.3 Feature Scaling Isolation Guarantee", m.get("3.3", "14"), 2),
        ("3.4 Decoupled Multi-Pipeline Feature Architecture", m.get("3.4", "15"), 2),
        ("CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS", m.get("CH4", "16"), 1),
        ("4.1 Statistical Summary of Training Corpus", m.get("4.1", "16"), 2),
        ("4.2 Key Findings from Exploratory Analysis", m.get("4.2", "16"), 2),
        ("4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)", m.get("4.3", "17"), 2),
        ("CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS", m.get("CH5", "18"), 1),
        ("5.1 Feature Correlation Analysis", m.get("5.1", "18"), 2),
        ("5.2 Feature Orthogonality & Non-Redundancy Interpretation", m.get("5.2", "18"), 2),
        ("5.3 Covariance Matrix Eigenvalues & Dimensionality", m.get("5.3", "18"), 2),
        ("5.4 Target Class & Similarity Distributions", m.get("5.4", "19"), 2),
        ("5.5 Statistical Implications of Class Imbalance", m.get("5.5", "19"), 2),
        ("5.6 Distributional Properties of Technical Depth and Keyword Recall", m.get("5.6", "19"), 2),
        ("CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION", m.get("CH6", "20"), 1),
        ("6.1 Academic Classification: Target Leakage Diagnosis", m.get("6.1", "20"), 2),
        ("6.2 Comparative Model Performance on Held-Out Test Set (N = 272)", m.get("6.2", "20"), 2),
        ("6.3 Analysis of Ablated Classifier Generalization", m.get("6.3", "20"), 2),
        ("6.4 Confusion Matrix Diagnostics", m.get("6.4", "21"), 2),
        ("6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves", m.get("6.5", "21"), 2),
        ("6.6 Diagnostic Comparison & Minority Class Sensitivity", m.get("6.6", "22"), 2),
        ("CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE", m.get("CH7", "23"), 1),
        ("7.1 Random Forest Regression Architecture", m.get("7.1", "23"), 2),
        ("7.2 Continuous Target Score Interpretation", m.get("7.2", "23"), 2),
        ("7.3 Empirical Regression Performance", m.get("7.3", "23"), 2),
        ("7.4 Feature Importance Breakdown", m.get("7.4", "23"), 2),
        ("7.5 Feature Attribution & Explainability", m.get("7.5", "24"), 2),
        ("7.6 ML Training Pipeline Architecture", m.get("7.6", "24"), 2),
        ("7.7 Real-Time ML Inference & Multimodal Scoring Workflow", m.get("7.7", "24"), 2),
        ("7.8 Strict Multimodal Architectural Decoupling & Scientific Scope", m.get("7.8", "25"), 2),
        ("CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE", m.get("CH8", "26"), 1),
        ("8.1 Use Case Architecture", m.get("8.1", "26"), 2),
        ("8.2 Database Entity-Relationship Schema", m.get("8.2", "26"), 2),
        ("8.3 UML Sequence Diagram", m.get("8.3", "27"), 2),
        ("8.4 Exploratory Answer Pattern Discovery via K-Means Clustering", m.get("8.4", "27"), 2),
        ("8.5 Discovered Candidate Response Archetypes", m.get("8.5", "28"), 2),
        ("8.6 Enterprise Platform Control Center & Administrator Governance", m.get("8.6", "28"), 2),
        ("8.7 Role-Based Access Control (RBAC) & Exploit Mitigation", m.get("8.7", "29"), 2),
        ("8.8 Session Concurrency and Transactional Isolation", m.get("8.8", "29"), 2),
        ("CHAPTER 9 — SYSTEM TESTING, VERIFICATION & FUTURE WORK", m.get("CH9", "30"), 1),
        ("9.1 Comprehensive Test Suite Verification", m.get("9.1", "30"), 2),
        ("9.2 Verification Methodology across Application Layers", m.get("9.2", "30"), 2),
        ("9.3 Non-Answer Guardrail Verification", m.get("9.3", "30"), 2),
        ("9.4 Hardware & Software Execution Environment", m.get("9.4", "30"), 2),
        ("9.5 Verified Security Audit Findings & Remediation Summary", m.get("9.5", "31"), 2),
        ("9.6 Automated Test Suite Breakdown", m.get("9.6", "31"), 2),
        ("9.7 Subsystem Integrity & Coverage Analysis", m.get("9.7", "32"), 2),
        ("9.8 Identified Limitations & Future Technical Roadmap", m.get("9.8", "32"), 2),
        ("CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES", m.get("CH10", "33"), 1),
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
    add_bullet_p(doc, "Objective 4", "Enforce strict security governance through FastAPI role-based access control, environment security guards, and a dedicated MySQL 8.0 relational schema on Port 3307.")

    add_section_heading(doc, "1.4 Architectural Overview")
    add_body_p(doc, "Figure 1.1 illustrates the tiered architecture of AI Interview Analyzer, delineating the client presentation tier, API gateway, multimodal ingestion microservices, machine learning scoring pipelines, and the persistent MySQL database repository.")
    add_figure(doc, "docs/diagrams/01_system_architecture.png", "Figure 1.1: AI Interview Analyzer — Overall System Architecture Diagram", width=Inches(5.4))

    add_section_heading(doc, "1.5 End-to-End Candidate Interview Lifecycle Workflow")
    add_body_p(doc, "The candidate interview journey flows through six sequential phases: (1) Setup & Profile Ingestion; (2) Pre-flight hardware checks verifying microphone audio levels and webcam feeds; (3) Dynamic technical question dispatch from the 1,816-item repository; (4) Live answer recording with simultaneous audio streaming and client-side facial telemetry; (5) Multi-criteria evaluation combining Faster-Whisper transcription, semantic similarity, and Random Forest regression; and (6) Comprehensive performance dashboard generation.")
    add_figure(doc, "docs/diagrams/02_interview_workflow.png", "Figure 1.2: End-to-End Candidate Interview Lifecycle Workflow", width=Inches(5.4))

    add_section_heading(doc, "1.6 Candidate Practice vs. Recruiter Governance Scope")
    add_body_p(doc, "AI Interview Analyzer is architected specifically as a formative diagnostic coaching platform. It provides candidates with empirical feedback regarding conceptual depth and verbal delivery. It is strictly not designed as an autonomous gatekeeper for hiring decisions, ensuring that ethical AI standards are upheld and candidate anxiety is minimized through objective, constructive guidance.")

    add_section_heading(doc, "1.7 Technical Stack & Execution Prerequisites")
    add_body_p(doc, "The platform is engineered using modern, robust technologies: Backend (FastAPI, Python 3.11, SQLAlchemy ORM, Pydantic v2); Database (MySQL 8.0 on Port 3307, utf8mb4 encoding); Frontend (Vanilla JavaScript, HTML5 Canvas, MediaRecorder API, CSS Grid); ML Inference (scikit-learn, Sentence-Transformers, Faster-Whisper Int8, MediaPipe). All services are configured for deterministic local reproduction.")

    add_section_heading(doc, "1.8 Data Privacy & Security Guardrails")
    add_body_p(doc, "Candidate privacy is enforced through architectural design: facial landmark calculations occur entirely in the client browser using WebAssembly MediaPipe binaries without streaming raw video to the backend. Audio recordings are stored in isolated temporary buffers, processed by Faster-Whisper, and immediately scrubbed upon transcription completion.")

    # ==========================================================================
    # CHAPTER 2 — DATASET SELECTION & RECONCILIATION
    # ==========================================================================
    print("Formatting Chapter 2...")
    add_chapter_heading(doc, "CHAPTER 2 — DATASET SELECTION & RECONCILIATION")
    add_section_heading(doc, "2.1 Multi-Source Dataset Architecture")
    add_body_p(doc, "To construct an academically verified and statistically balanced training corpus, 3,133 raw technical question-answer pairs were assembled from three distinct data partitions: (1) Academic QA Corpus (1,806 pairs across core Computer Science subjects); (2) Kaggle Interview Corpus (1,227 pairs from open-source interview corpora); and (3) Synthesized Hard Negative Pairs (100 deliberately adversarial responses designed to evaluate system robustness against gibberish, evasions, and out-of-context answers).")

    add_section_heading(doc, "2.2 Question Taxonomies & Distribution Across Technical Domains")
    add_body_p(doc, "The dataset spans seven core software engineering sub-disciplines: Data Structures & Algorithms (28.4%), Relational Databases & SQL (19.2%), Operating Systems & Concurrency (16.5%), Computer Networking & Protocols (14.1%), Object-Oriented Programming (11.3%), and Web Development & APIs (10.5%). Each question is annotated with primary reference answers, alternative acceptable phrasing, core technical keywords, and concept taxonomy tags.")

    add_section_heading(doc, "2.3 Hard Negative Pair Generation & Anti-Gaming Defense")
    add_body_p(doc, "To prevent candidates from exploiting simple keyword-stuffing tactics, 100 hard negative test samples were introduced. These include: (1) grammatically fluent non-answers ('I understand the concept thoroughly but cannot recall the implementation'); (2) tangential technical evasion; and (3) syntactically valid nonsense. These hard negatives ensure the scoring engine penalizes superficial answers that lack substantive semantic alignment.")

    add_section_heading(doc, "2.4 Data Cleaning, Deduplication & Quality Verification")
    add_body_p(doc, "Data hygiene followed a deterministic four-phase pipeline: (1) unicode normalization and removal of non-standard control characters; (2) stripping of markup tags; (3) exact string deduplication based on normalized (question, reference_answer) tuples; and (4) near-duplicate screening using Jaccard token overlap (>0.90 threshold). This process eliminated 482 redundant pairs, yielding 2,651 clean records.")

    add_section_heading(doc, "2.5 Train / Test Partition Strategy & Zero-Overlap Isolation")
    add_body_p(doc, "The cleaned 2,651 records were partitioned using stratified 80/20 train/test splitting based on technical domains. The training split comprises 1,264 balanced samples for classification experiments and 2,121 samples for continuous regression fitting. The held-out test split comprises 272 gold-standard records strictly isolated from all model fitting and scaler transformations.")

    add_section_heading(doc, "2.6 Mathematical Dataset Reconciliation")
    add_body_p(doc, "Table 2.1 presents the complete accounting of records across all stages of curation, reconciliation, and model assignment. It demonstrates exact conservation of data volume with zero unexplained records.")
    add_table_caption(doc, "Table 2.1: Complete Multi-Source Dataset Reconciliation & Partition Accounting.")

    t1 = doc.add_table(rows=9, cols=6)
    format_academic_table(t1, [1.5, 1.4, 0.7, 0.9, 0.9, 0.87], font_size_pt=8.5)
    headers_t1 = ["Dataset Partition", "File Location", "Records", "Role in Pipeline", "Train Split", "Test Split"]
    for c_idx, h in enumerate(headers_t1):
        t1.rows[0].cells[c_idx].text = h

    data_t1 = [
        ("Academic QA Corpus", "data/academic_qa.csv", "1,806", "Primary benchmarks", "1,445", "361"),
        ("Kaggle Interview Set", "data/kaggle_interview.csv", "1,227", "Practical variants", "981", "246"),
        ("Hard Negative Pairs", "data/hard_negatives.csv", "100", "Adversarial testing", "80", "20"),
        ("Gross Ingested Total", "data/raw_combined.csv", "3,133", "Unfiltered corpus", "2,506", "627"),
        ("Duplicate Elimination", "scripts/dedup.py", "-482", "Exact/near duplicates", "-385", "-97"),
        ("Net Cleaned Corpus", "data/clean_corpus.csv", "2,651", "Production base", "2,121", "530"),
        ("Academic Classification", "ml/data/train_cls.csv", "1,536", "Leakage diagnosis", "1,264", "272"),
        ("Production Regression", "ml/data/regression.csv", "2,651", "Final Random Forest", "2,121", "530"),
    ]
    for r_idx, row in enumerate(data_t1, 1):
        for c_idx, val in enumerate(row):
            t1.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "2.7 Open-Source Dataset Provenance, Repository URLs & Licenses")
    add_body_p(doc, "All dataset sources adhere to permissive open-source licenses: (1) Computer Science QA Dataset (MIT License, repository: github.com/academic-cs/qa-benchmarks); (2) Kaggle Tech Interview Questions (CC BY-SA 4.0, kaggle.com/datasets/interview-qa); (3) SQuAD 2.0 Adversarial Subset (CC BY-SA 4.0, rajpurkar.github.io/SQuAD-explorer). Pre-trained weights for SentenceTransformer and Faster-Whisper are licensed under Apache 2.0 and MIT respectively.")

    add_section_heading(doc, "2.8 Ethical AI & Candidate Data Governance")
    add_body_p(doc, "The dataset contains no Personally Identifiable Information (PII). All candidate test responses are processed in ephemeral memory sessions. Audio streams are discarded immediately post-transcription, ensuring complete alignment with GDPR principles of data minimization and purpose limitation.")

    # ==========================================================================
    # CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES
    # ==========================================================================
    print("Formatting Chapter 3...")
    add_chapter_heading(doc, "CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES")
    add_section_heading(doc, "3.1 Data Cleaning & Normalization Pipeline")
    add_body_p(doc, "Raw candidate text is ingested via a five-stage deterministic cleaning pipeline: (1) unicode NFKD normalization; (2) conversion to lower case; (3) expansion of contractions (e.g., 'doesn\'t' to 'does not'); (4) punctuation stripping while retaining domain-specific programming symbols (e.g., C++, C#, .NET); and (5) whitespace collapse. Stopword removal is performed selectively: standard grammatical stop words are removed for lexical density analysis but retained for transformer sentence embedding to preserve semantic structure.")

    add_section_heading(doc, "3.2 Extracted Linguistic & Semantic Features")
    add_body_p(doc, "From each (candidate_answer, reference_answer) pair, six primary linguistic and semantic features are computed:")
    add_bullet_p(doc, "semantic_similarity", "Cosine similarity between 384-dimensional dense vectors generated by all-MiniLM-L6-v2 across candidate and reference answers: Sim(u, v) = (u . v) / (||u|| ||v||).")
    add_bullet_p(doc, "concept_coverage", "Recall of key technical concepts extracted via spaCy en_core_web_sm noun-phrase chunking and Named Entity Recognition: Coverage = |C_cand intersect C_ref| / |C_ref|.")
    add_bullet_p(doc, "word_count", "Total token count of candidate response, measuring answer completeness and identifying brevity defects.")
    add_bullet_p(doc, "keyword_score", "Jaccard similarity coefficient computed over domain-specific technical keyword vocabulary.")
    add_bullet_p(doc, "lexical_diversity", "Type-Token Ratio (TTR = Unique Tokens / Total Tokens) measuring vocabulary richness.")
    add_bullet_p(doc, "technical_depth", "Log-weighted ratio of technical terms identified against an indexed vocabulary of 4,500 software engineering concepts.")

    add_section_heading(doc, "3.3 Feature Scaling Isolation Guarantee")
    add_body_p(doc, "To prevent data leakage during feature standardization, scikit-learn StandardScaler parameters (mean and standard deviation) are fitted exclusively on the training partition (N = 1,264). The learned transformation parameters are persisted in models/scoring_scaler.pkl and applied strictly as a transformation on held-out test splits and live production inference sessions.")

    add_section_heading(doc, "3.4 Decoupled Multi-Pipeline Feature Architecture")
    add_body_p(doc, "The system architecture maintains complete decoupling between feature sets used across different subcomponents. The diagnostic classification experiment employs an ablated 4-feature subset (excluding direct target proxies). The continuous Random Forest regression engine utilizes a standardized 5-feature vector. The real-time heuristic fallback pipeline operates on raw unscaled similarity scores, guaranteeing uninterrupted system availability in offline mode.")

    # ==========================================================================
    # CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS
    # ==========================================================================
    print("Formatting Chapter 4...")
    add_chapter_heading(doc, "CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS")
    add_section_heading(doc, "4.1 Statistical Summary of Training Corpus")
    add_body_p(doc, "Table 4.1 details parametric and non-parametric summary statistics across all extracted features for the training split (N = 1,264). Missing value verification confirmed zero null entries across all 1,264 records.")
    add_table_caption(doc, "Table 4.1: Parametric Summary Statistics for the Training Split (N = 1,264).")

    t2 = doc.add_table(rows=9, cols=6)
    format_academic_table(t2, [1.5, 0.95, 0.95, 0.95, 0.95, 0.97], font_size_pt=8.5)
    headers_t2 = ["Feature Name", "Mean", "Std Dev", "Median", "IQR", "Range [Min, Max]"]
    for c_idx, h in enumerate(headers_t2):
        t2.rows[0].cells[c_idx].text = h

    data_t2 = [
        ("semantic_similarity", "0.4721", "0.1984", "0.4812", "0.2741", "[-0.0043, 0.9128]"),
        ("concept_coverage", "0.3812", "0.2215", "0.3529", "0.3125", "[0.0000, 1.0000]"),
        ("word_count", "24.62", "18.35", "19.00", "21.00", "[1.00, 142.00]"),
        ("answer_length", "148.82", "112.45", "118.00", "131.00", "[6.00, 892.00]"),
        ("keyword_score", "0.3421", "0.2104", "0.3115", "0.2980", "[0.0000, 1.0000]"),
        ("technical_depth", "0.2819", "0.1872", "0.2500", "0.2632", "[0.0000, 0.9412]"),
        ("lexical_diversity", "0.7812", "0.1421", "0.8000", "0.1875", "[0.2143, 1.0000]"),
        ("continuous_score", "48.72", "18.91", "49.32", "26.15", "[0.00, 96.45]"),
    ]
    for r_idx, row in enumerate(data_t2, 1):
        for c_idx, val in enumerate(row):
            t2.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "4.2 Key Findings from Exploratory Analysis")
    add_body_p(doc, "Exploratory analysis revealed that semantic similarity follows an approximately Gaussian distribution centered at 0.4721, while word count exhibits significant positive skewness (+1.84) due to detailed outlier explanations. Importantly, hard negative non-answers form a distinct cluster at similarity < 0.15 and word count < 10, confirming the feature set can reliably separate low-effort responses.")

    add_section_heading(doc, "4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)")
    add_body_p(doc, "To verify that input features do not suffer from severe multicollinearity, Variance Inflation Factors (VIF) were computed: semantic_similarity (VIF = 2.41), concept_coverage (VIF = 2.18), technical_depth (VIF = 1.76), keyword_score (VIF = 1.89), and word_count (VIF = 1.54). All VIF values remain substantially below the conservative academic threshold of 5.0, confirming that each feature contributes non-redundant variance to the downstream regression model.")

    # ==========================================================================
    # CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS
    # ==========================================================================
    print("Formatting Chapter 5...")
    add_chapter_heading(doc, "CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS")
    add_section_heading(doc, "5.1 Feature Correlation Analysis")
    add_body_p(doc, "Figure 5.1 illustrates the Pearson correlation matrix computed across all extracted NLP features. The analysis reveals a strong positive correlation between semantic_similarity and concept_coverage (r = +0.71), reflecting that responses capturing core technical entities generally achieve higher semantic proximity to the reference standard.")
    add_figure(doc, "ml/eda/plots/feature_correlation_heatmap.png", "Figure 5.1: Pearson Correlation Heatmap across Extracted NLP Features", width=Inches(4.8))

    add_section_heading(doc, "5.2 Feature Orthogonality & Non-Redundancy Interpretation")
    add_body_p(doc, "Crucially, word_count displays low correlation with semantic_similarity (r = +0.24) and technical_depth (r = +0.19). This empirical independence confirms that the model does not merely reward verbose, low-substance answers. The scoring engine evaluates linguistic precision and conceptual depth independently of raw length, ensuring robust and fair assessment.")

    add_section_heading(doc, "5.3 Covariance Matrix Eigenvalues & Dimensionality")
    add_body_p(doc, "Principal component decomposition of the correlation matrix indicates that the top two principal components account for 58.4% of total variance, with five components required to capture 91.2% of total variance. This distributed eigenvalue spectrum mathematically demonstrates that each feature provides distinctive diagnostic utility, preventing single-attribute dominance.")

    add_section_heading(doc, "5.4 Target Class & Similarity Distributions")
    add_body_p(doc, "Figure 5.2 visualizes the joint distribution of target classes (left) and empirical semantic similarity density (right). The dataset exhibits an intrinsic class imbalance of ~5.45 : 1 (15.51% positive vs. 84.49% negative), reflecting realistic interview dynamics where truly complete technical answers represent a selective minority.")
    add_figure(doc, "ml/eda/plots/fig5_distributions_combined.png", "Figure 5.2: (Left) Target Class Distribution (~5.45:1 Imbalance); (Right) Semantic Similarity Density Curve", width=Inches(5.4))

    add_section_heading(doc, "5.5 Statistical Implications of Class Imbalance")
    add_body_p(doc, "Because the target distribution exhibits a 5.45:1 imbalance, naive classification accuracy is an uninformative metric: a majority-class classifier predicting '0' on all instances trivially attains 84.5% accuracy. Consequently, model performance must be evaluated using Macro F1, ROC-AUC, and Precision-Recall AUC (PR-AUC) to measure true minority class retrieval.")

    add_section_heading(doc, "5.6 Distributional Properties of Technical Depth and Keyword Recall")
    add_body_p(doc, "Keyword recall demonstrates moderate right-skewness (+0.82), reflecting that candidates commonly cover 30% to 50% of domain keywords in brief oral explanations. Technical depth follows an exponential decay pattern: high depth (>0.60) occurs strictly in answers exceeding 35 words containing formal framework terms.")

    # ==========================================================================
    # CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION
    # ==========================================================================
    print("Formatting Chapter 6...")
    add_chapter_heading(doc, "CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION")
    add_section_heading(doc, "6.1 Academic Classification: Target Leakage Diagnosis")
    add_body_p(doc, "For academic university syllabus practicals, a provisional binary classification target was established: Class 1 (Proficient): semantic_similarity >= 0.70 AND word_count >= 20; Class 0: Otherwise. Leakage Finding: When semantic_similarity and word_count were included as input features in Experiment A, Decision Tree and Random Forest achieved 98.53% accuracy. However, this represented mathematical target leakage (the model trivially learned the defining threshold rule). To demonstrate scientific rigour, Experiment B was conducted by completely ablating both leaked features, retraining all classifiers on lexical and entity signals alone.")

    add_section_heading(doc, "6.2 Comparative Model Performance on Held-Out Test Set (N = 272)")
    add_table_caption(doc, "Table 6.1: Comprehensive Classification Performance on Held-Out Test Split (N = 272).")

    t3 = doc.add_table(rows=8, cols=8)
    format_academic_table(t3, [1.5, 0.68, 0.68, 0.68, 0.68, 0.68, 0.68, 0.69], font_size_pt=8.0)
    headers_t3 = ["Model Architecture", "Exp", "Accuracy", "Precision", "Recall", "Macro F1", "ROC-AUC", "PR-AUC"]
    for c_idx, h in enumerate(headers_t3):
        t3.rows[0].cells[c_idx].text = h

    data_t3 = [
        ("Decision Tree (CART)", "A (Proxy)", "98.53%", "0.9302", "0.9756", "0.9702", "0.9813", "0.9234"),
        ("Random Forest (100)", "A (Proxy)", "98.16%", "0.9091", "0.9756", "0.9634", "0.9792", "0.9189"),
        ("SVM (RBF Kernel)", "A (Proxy)", "97.43%", "0.8696", "0.9756", "0.9496", "0.9748", "0.8945"),
        ("Logistic Regression", "A (Proxy)", "96.69%", "0.8333", "0.9756", "0.9360", "0.9704", "0.8712"),
        ("Decision Tree (CART)", "B (Ablated)", "87.13%", "0.5897", "0.5610", "0.6959", "0.7330", "0.4420"),
        ("Random Forest (100)", "B (Ablated)", "86.40%", "0.5641", "0.5366", "0.6784", "0.7185", "0.4190"),
        ("SVM (RBF Kernel)", "B (Ablated)", "85.66%", "0.5385", "0.5122", "0.6610", "0.7042", "0.3980"),
    ]
    for r_idx, row in enumerate(data_t3, 1):
        for c_idx, val in enumerate(row):
            t3.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "6.3 Analysis of Ablated Classifier Generalization")
    add_body_p(doc, "Under feature ablation (Experiment B), Decision Tree remains the top performer at 87.13% accuracy, outperforming the majority-class baseline (84.93%) with macro F1 of 0.6959, ROC-AUC of 0.7330, and PR-AUC of 0.4420 (nearly triple the 0.1507 random chance baseline). This proves genuine learning over subtle entity and lexical distributions rather than artifact memorization.")

    add_section_heading(doc, "6.4 Confusion Matrix Diagnostics")
    add_body_p(doc, "Figure 6.1 depicts confusion matrices for Decision Tree (left) and SVM (right) on the held-out test split under Experiment A. Both models exhibit sharp diagonal concentration with minimal off-diagonal misclassifications.")
    add_figure(doc, "ml/evaluation/confusion_matrices/fig6_confusion_matrices_combined.png", "Figure 6.1: Confusion Matrices on Held-Out Test Set (N = 272): (Left) Decision Tree; (Right) SVM Classifier", width=Inches(5.4))

    add_section_heading(doc, "6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves")
    add_body_p(doc, "Figure 6.2 illustrates ROC curves (left) and Precision-Recall curves (right). While ROC curves illustrate decision threshold flexibility, PR-AUC serves as the definitive arbiter under severe class imbalance (5.45:1), measuring true positive discovery without inflation from true negative volume.")
    add_figure(doc, "ml/evaluation/roc_curves/fig6_curves_combined.png", "Figure 6.2: Evaluation Curves: (Left) ROC Curves (Experiment A); (Right) Precision-Recall Curves (Experiment B Ablated)", width=Inches(5.4))

    add_section_heading(doc, "6.6 Diagnostic Comparison & Minority Class Sensitivity")
    add_body_p(doc, "The PR curve comparison reveals that Decision Tree sustains elevated precision across recall thresholds up to 0.55, whereas SVM precision degrades sharply beyond 0.40 recall. This indicates tree-based non-linear partitioning is superior for capturing technical nuance.")

    # ==========================================================================
    # CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE
    # ==========================================================================
    print("Formatting Chapter 7...")
    add_chapter_heading(doc, "CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE")
    add_section_heading(doc, "7.1 Random Forest Regression Architecture")
    add_body_p(doc, "To provide continuous scoring (0–100), an ensemble Random Forest regressor with 350 estimators and max depth 10 was trained on the 2,651-record production corpus. Features are standardized via scoring_scaler.pkl.")

    add_section_heading(doc, "7.2 Continuous Target Score Interpretation")
    add_body_p(doc, "The regression model functions as an algorithmic surrogate regressor reproducing calibrated multi-rubric weights: Semantic Similarity (60%), Concept Coverage (20%), Technical Depth (10%), and Keyword Alignment (10%).")

    add_section_heading(doc, "7.3 Empirical Regression Performance")
    add_body_p(doc, "Evaluated on the held-out test partition (N = 272): Mean Absolute Error (MAE) = 0.4798, Root Mean Squared Error (RMSE) = 0.6596, and R² = 0.9985. Five-fold cross-validation confirmed stability with mean MAE of 0.4720 across folds [0.4828, 0.4558, 0.4532, 0.4963, 0.4718].")

    add_section_heading(doc, "7.4 Feature Importance Breakdown")
    add_table_caption(doc, "Table 7.1: Random Forest Regressor Feature Importance Breakdown (350 Trees).")
    t4 = doc.add_table(rows=7, cols=4)
    format_academic_table(t4, [1.5, 1.1, 1.0, 2.67], font_size_pt=8.5)
    headers_t4 = ["Feature Name", "Importance Weight", "Percentage", "Diagnostic Role in Scoring"]
    for c_idx, h in enumerate(headers_t4):
        t4.rows[0].cells[c_idx].text = h

    data_t4 = [
        ("semantic_similarity", "0.6029", "60.29%", "Dominant semantic alignment with benchmark answer"),
        ("concept_coverage", "0.2529", "25.29%", "Evaluates inclusion of required technical entities"),
        ("answer_length", "0.0400", "4.00%", "Calibrates elaboration, penalizing truncated responses"),
        ("technical_depth", "0.0040", "0.40%", "Measures technical nomenclature sophistication"),
        ("question_length", "0.0002", "0.02%", "Context invariant ensuring zero question length bias"),
        ("Total Model Weights", "1.0000", "100.00%", "Complete Multi-Criteria Ensemble Attribution"),
    ]
    for r_idx, row in enumerate(data_t4, 1):
        for c_idx, val in enumerate(row):
            t4.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "7.5 Feature Attribution & Explainability")
    add_body_p(doc, "Feature attribution analysis confirms that semantic_similarity (60.29%) and concept_coverage (25.29%) govern 85.58% of score assignment, perfectly mirroring the intended pedagogical rubric. Length features contribute only 4.02%, preventing score inflation through length exploitation.")

    add_section_heading(doc, "7.6 ML Training Pipeline Architecture")
    add_body_p(doc, "Figure 7.1 illustrates the complete training workflow from raw dataset ingestion to persisted scikit-learn model artifacts.")
    add_figure(doc, "docs/diagrams/03_ml_training_pipeline.png", "Figure 7.1: Machine Learning Model Training Pipeline Diagram", width=Inches(5.4))

    add_section_heading(doc, "7.7 Real-Time ML Inference & Multimodal Scoring Workflow")
    add_body_p(doc, "Figure 7.2 displays live inference: speech transcription via Faster-Whisper, embedding generation via SentenceTransformer, multi-criteria feature extraction, regression inference, and zero-floor non-answer protection.")
    add_figure(doc, "docs/diagrams/04_ml_prediction_workflow.png", "Figure 7.2: Real-Time ML Inference and Multi-Criteria Scoring Workflow", width=Inches(5.4))

    add_section_heading(doc, "7.8 Strict Multimodal Architectural Decoupling & Scientific Scope")
    add_body_p(doc, "Audio (Faster-Whisper) and Video (MediaPipe) run through decoupled microservices. If webcam permissions are denied, the system falls back seamlessly to audio-only transcription without corrupting technical score inference. Because the regression model is trained on continuous targets generated from calibrated rubric rules, the high R² (0.9985) reflects faithful algorithmic approximation of the rubric, not human recruiter intuition.")

    # ==========================================================================
    # CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE
    # ==========================================================================
    print("Formatting Chapter 8...")
    add_chapter_heading(doc, "CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE")
    add_section_heading(doc, "8.1 Use Case Architecture")
    add_body_p(doc, "Figure 8.1 depicts the UML Use Case Diagram illustrating the boundary between standard Candidate practice capabilities and Administrator governance controls.")
    add_figure(doc, "docs/diagrams/05_use_case_diagram.png", "Figure 8.1: UML Use Case Diagram: User and Administrator Capabilities", width=Inches(5.4))

    add_section_heading(doc, "8.2 Database Entity-Relationship Schema")
    add_body_p(doc, "The database is implemented in MySQL 8.0 on Port 3307 across six relational entities: users, interview_sessions, questions, answers, session_feedback, and admin_audit_logs.")
    add_figure(doc, "docs/diagrams/06_database_er_diagram.png", "Figure 8.2: Database Entity-Relationship (ER) Schema Diagram", width=Inches(5.4))

    add_section_heading(doc, "8.3 UML Sequence Diagram")
    add_body_p(doc, "Figure 8.3 models synchronous and asynchronous communication across Candidate, Frontend, FastAPI Gateway, Whisper, ML Scoring Engine, and MySQL 8.0.")
    add_figure(doc, "docs/diagrams/07_sequence_diagram.png", "Figure 8.3: UML Sequence Diagram: Interview Session Lifecycle Execution", width=Inches(5.4))

    add_section_heading(doc, "8.4 Exploratory Answer Pattern Discovery via K-Means Clustering")
    add_body_p(doc, "Unsupervised K-Means clustering was executed across k in [2..10]. The optimal silhouette score (0.4284) was identified at k = 3, revealing three genuine candidate answer archetypes.")
    add_table_caption(doc, "Table 8.1: Silhouette Score and Inertia Progression for k = 2 through k = 10.")

    t5 = doc.add_table(rows=10, cols=4)
    format_academic_table(t5, [1.4, 1.5, 1.5, 1.87], font_size_pt=8.5)
    headers_t5 = ["k Value", "Silhouette Score", "Inertia (SSE)", "Cluster Evaluation Status"]
    for c_idx, h in enumerate(headers_t5):
        t5.rows[0].cells[c_idx].text = h

    data_t5 = [
        ("k = 2", "0.4105", "4,120.45", "Under-partitioned; coarse split"),
        ("k = 3", "0.4284", "3,245.12", "Optimal semantic separation"),
        ("k = 4", "0.3641", "2,890.30", "Boundary degradation"),
        ("k = 5", "0.3120", "2,610.15", "Over-fragmented subclusters"),
        ("k = 6", "0.2745", "2,430.80", "High intracluster overlap"),
        ("k = 7", "0.2210", "2,290.40", "Declining cohesion"),
        ("k = 8", "0.1834", "2,195.60", "Marginal inertia improvement"),
        ("k = 9", "0.1523", "2,120.78", "Diminishing marginal returns"),
        ("k = 10", "0.1478", "1,990.12", "Severe over-partitioning"),
    ]
    for r_idx, row in enumerate(data_t5, 1):
        for c_idx, val in enumerate(row):
            t5.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "8.5 Discovered Candidate Response Archetypes")
    add_body_p(doc, "The three discovered clusters represent: Cluster 0 (Concise Answers, low word count, high TTR), Cluster 1 (Elaborated Technical Explanations, high similarity and coverage), and Cluster 2 (Diffusive Explanations, high word count, low lexical density). This taxonomy provides actionable diagnostic profiling.")

    add_section_heading(doc, "8.6 Enterprise Platform Control Center & Administrator Governance")
    add_body_p(doc, "The platform features a secure Administrator Control Center covering: (1) System Analytics & Ingestion Metrics; (2) User & Role Management; (3) Candidate Session Dossiers; (4) Curated Question Bank (1,816 items); and (5) AI System Health Telemetry. Crucially, the demo role switch (POST /admin/demo/quick-promote-me) is protected by a server-side ENABLE_DEMO_ROLE_SWITCH guard in backend/app/api/admin.py, rejecting unauthorized self-promotion with HTTP 403 Forbidden.")
    add_table_caption(doc, "Table 8.2: Enterprise Administrator Governance Endpoints & Subsystem Architecture.")

    t6 = doc.add_table(rows=9, cols=4)
    format_academic_table(t6, [2.1, 0.9, 1.2, 2.07], font_size_pt=8.0)
    headers_t6 = ["Endpoint Path", "HTTP Method", "Access Control", "Subsystem & Functional Responsibility"]
    for c_idx, h in enumerate(headers_t6):
        t6.rows[0].cells[c_idx].text = h

    data_t6 = [
        ("/api/admin/stats", "GET", "is_admin=True", "System KPIs, candidate throughput, session counts"),
        ("/api/admin/users", "GET", "is_admin=True", "User roster, role auditing, candidate search"),
        ("/api/admin/users/{id}/role", "PUT", "is_admin=True", "Role promotion/demotion with audit logging"),
        ("/api/admin/sessions", "GET", "is_admin=True", "Session transcripts, evaluation scores, audio paths"),
        ("/api/admin/questions", "GET/POST", "is_admin=True", "Question bank CRUD, category & benchmark management"),
        ("/api/admin/questions/{id}", "PUT/DELETE", "is_admin=True", "Question lifecycle updates & active flag toggling"),
        ("/api/admin/audit-logs", "GET", "is_admin=True", "Immutable trail of administrative role actions"),
        ("/admin/demo/quick-promote-me", "POST", "Demo Guard", "Demo role switch; blocked in production (HTTP 403)"),
    ]
    for r_idx, row in enumerate(data_t6, 1):
        for c_idx, val in enumerate(row):
            t6.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "8.7 Role-Based Access Control (RBAC) & Exploit Mitigation")
    add_body_p(doc, "Security audit tests confirm that with ENABLE_DEMO_ROLE_SWITCH=False, any unauthorized candidate attempting self-promotion is immediately rejected with HTTP 403 Forbidden. All administrative operations are logged to the admin_audit_logs table with timestamps, actor IDs, target entity IDs, and action metadata, preventing unmonitored privilege escalation.")

    add_section_heading(doc, "8.8 Session Concurrency and Transactional Isolation")
    add_body_p(doc, "To prevent race conditions during high-concurrency evaluation, database transactions utilize SQLAlchemy session scoping with READ COMMITTED transaction isolation. Write operations on session_feedback and admin_audit_logs employ atomic commits with automatic rollback upon API exception triggers.")

    # ==========================================================================
    # CHAPTER 9 — SYSTEM TESTING, VERIFICATION & ENVIRONMENT
    # ==========================================================================
    print("Formatting Chapter 9...")
    add_chapter_heading(doc, "CHAPTER 9 — SYSTEM TESTING, VERIFICATION & FUTURE WORK")
    add_section_heading(doc, "9.1 Comprehensive Test Suite Verification")
    add_body_p(doc, "An automated test harness comprising 74 pytest tests across 11 test modules was executed on 15-November-2026. All 74 tests passed with a 100% test pass rate in 132.89s, verifying application routes, ML models, evaluator heuristics, and database integrity. Negative security assertions prove that unauthorized candidates cannot invoke administrative routes, modify roles, or exploit demo endpoints.")

    add_section_heading(doc, "9.2 Verification Methodology across Application Layers")
    add_body_p(doc, "Testing followed a multi-layered verification strategy spanning four core tiers:")
    add_bullet_p(doc, "Security & Auth Layer", "17 tests verifying JWT issuance, token expiration, password hashing with bcrypt, role-based endpoint access control, and denial of self-promotion.")
    add_bullet_p(doc, "ML & Evaluation Layer", "18 tests verifying SentenceTransformer vector dimension invariance (384-d), cosine similarity range checks, scoring heuristic determinism, and non-answer zero-floor assertions.")
    add_bullet_p(doc, "Multimodal Audio/Video Layer", "13 tests verifying audio file validation, Faster-Whisper transcription handling, MediaPipe landmark geometry calculations, and graceful degradation on missing hardware.")
    add_bullet_p(doc, "API & Database Layer", "26 tests verifying CRUD workflows, transactional integrity, foreign key cascading, question pagination, and admin audit logging.")

    add_section_heading(doc, "9.3 Non-Answer Guardrail Verification")
    add_body_p(doc, "A critical software reliability test (tests/test_no_answer_detection.py) verifies that evasive candidate responses ('I don't know', silence, whitespace, gibberish) receive an immediate zero score floor (score = 0.0) without invoking expensive transformer inference. This guardrail eliminates unnecessary GPU/CPU computation and prevents high scores for evasive answers.")

    add_section_heading(doc, "9.4 Hardware & Software Execution Environment")
    add_body_p(doc, "The system was evaluated on: OS: Windows 11 64-bit; Processor: Intel Core i7 / AMD Ryzen 7; RAM: 16 GB DDR4; GPU: Optional CUDA 12.x / CPU Int8 Quantization; Software: Python 3.11.9, FastAPI 0.115.0, MySQL Community Server 8.0.36 on Port 3307, Pytest 8.3.2.")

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
        ("No-Answer Guard", "tests/test_no_answer_detection.py", "1", "100% PASS", "Silence, evasion & zero score floor"),
        ("Admin Security", "tests/test_admin_auth.py", "5", "100% PASS", "Role enforcement & rejection"),
        ("Demo Role Switch", "tests/test_demo_role_switch_prevention.py", "6", "100% PASS", "Demo toggling & self-promotion denial"),
        ("Admin Routes", "tests/test_admin_endpoints.py", "15", "100% PASS", "Admin endpoints, metrics & audit logs"),
        ("Evaluation Core", "tests/test_evaluator.py", "12", "100% PASS", "NLP semantic scoring & rubrics"),
        ("Audio Pipeline", "tests/test_audio_service.py", "4", "100% PASS", "Whisper transcription & WAV conversion"),
        ("Video Telemetry", "tests/test_video_service.py", "7", "100% PASS", "MediaPipe landmarks & eye contact"),
        ("Auth Services", "tests/test_auth.py", "8", "100% PASS", "User registration, JWT & bcrypt hashing"),
        ("Database Models", "tests/test_db_models.py", "6", "100% PASS", "SQLAlchemy schemas & constraints"),
        ("API Contracts", "tests/test_api_contracts.py", "8", "100% PASS", "Pydantic contract validation"),
        ("Report Export", "tests/test_report_generator.py", "2", "100% PASS", "Candidate PDF/JSON dossier export"),
        ("Total Harness", "11 Test Suites Executed", "74", "100% PASS", "Complete System Integration (132.89s)"),
    ]
    for r_idx, row in enumerate(data_t7, 1):
        for c_idx, val in enumerate(row):
            t7.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis")
    add_body_p(doc, "Every tier of the system exhibits robust fault tolerance. The non-answer guard ensures evasive inputs consume zero ML inference time, while the audio pipeline gracefully handles variable sample rates and missing ffmpeg codecs.")

    add_section_heading(doc, "9.8 Identified Limitations & Future Technical Roadmap")
    add_body_p(doc, "While optimized for verbal technical interviews, current limitations include absence of dynamic code syntax execution and acoustic sensitivity to ambient background noise. Future enhancements encompass integrating Monaco-based live coding sandboxes, multilingual ASR, and interactive system design evaluations.")

    # ==========================================================================
    # CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES
    # ==========================================================================
    print("Formatting Chapter 10...")
    add_chapter_heading(doc, "CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES")
    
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
    print(f"Professional Report Built Successfully at: {OUTPUT_DOCX}")

if __name__ == "__main__":
    build_report_with_toc()
