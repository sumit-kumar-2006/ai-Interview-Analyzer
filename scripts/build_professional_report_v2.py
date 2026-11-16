"""
Build Final Professional Academic Project Report for AI Interview Analyzer.
Bachelor of Computer Applications (BCA) Final-Year Major Project Report.
Submission-Ready Documentation following University & College Guidelines.

STRICT CONSTRAINTS ENFORCED:
1. FIRST THREE PAGES STRICTLY PROTECTED:
   - Page 1: Title Page
   - Page 2: College Certificate
   - Page 3: Acknowledgement
   - Exactly identical layout, tables, fonts, sizing, and styling.
   - Only spelling mistake corrected on individual word: 'Gandhinager' -> 'Gandhinagar' on Page 3.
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
4. All 9 diagrams loaded directly from 'reports/diagrams/' with 0 missing figures.
5. Standardized environment: Python 3.11.0 on Windows 11.
6. Target Deliverable Names:
   - AI_Interview_Analyzer_Final_Professional_Report.docx
   - AI_Interview_Analyzer_Final_Professional_Report.pdf
"""

import os
import sys
import shutil
import subprocess
import pypdf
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
COLOR_NAVY = RGBColor(15, 43, 92)         # #0F2B5C for Table Headers & Titles
COLOR_MUTED = RGBColor(75, 85, 99)        # #4B5563 for Header/Footer/Captions

# Initial Measured Physical Page Numbers (Will be iteratively updated)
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
    "1.7": "9",
    "1.8": "9",
    "CH2": "10",
    "2.1": "10",
    "2.2": "10",
    "2.3": "10",
    "2.4": "11",
    "2.5": "11",
    "2.6": "11",
    "2.7": "12",
    "2.8": "12",
    "CH3": "13",
    "3.1": "13",
    "3.2": "13",
    "3.3": "14",
    "3.4": "14",
    "CH4": "15",
    "4.1": "15",
    "4.2": "15",
    "4.3": "16",
    "CH5": "17",
    "5.1": "17",
    "5.2": "17",
    "5.3": "18",
    "5.4": "18",
    "5.5": "18",
    "5.6": "19",
    "CH6": "20",
    "6.1": "20",
    "6.2": "20",
    "6.3": "21",
    "6.4": "21",
    "6.5": "22",
    "6.6": "22",
    "CH7": "23",
    "7.1": "23",
    "7.2": "23",
    "7.3": "23",
    "7.4": "24",
    "7.5": "24",
    "7.6": "25",
    "7.7": "25",
    "7.8": "26",
    "CH8": "27",
    "8.1": "27",
    "8.2": "27",
    "8.3": "28",
    "8.4": "28",
    "8.5": "29",
    "8.6": "29",
    "8.7": "30",
    "8.8": "30",
    "CH9": "31",
    "9.1": "31",
    "9.2": "31",
    "9.3": "32",
    "9.4": "32",
    "9.5": "33",
    "9.6": "33",
    "9.7": "34",
    "9.8": "34",
    "CH10": "35",
    "10.1": "35",
    "10.2": "36",
    "10.3": "36"
}

def format_cell_borders(cell):
    """Applies subtle academic borders (top/bottom light gray, no vertical lines)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>\n'
        f'  <w:left w:val="none"/>\n'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="D1D5DB"/>\n'
        f'  <w:right w:val="none"/>\n'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)

def format_academic_table(table, col_widths, font_size_pt=9.0):
    """Applies standardized academic table styling: Navy header, zebra rows, clean padding."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        
        if r_idx == 0:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            
        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            tcPr = cell._tc.get_or_add_tcPr()
            
            # Cell padding: 60 dxa top/bottom, 100 dxa left/right
            tcMar = parse_xml(
                f'<w:tcMar {nsdecls("w")}>\n'
                f'  <w:top w:w="60" w:type="dxa"/>\n'
                f'  <w:bottom w:w="60" w:type="dxa"/>\n'
                f'  <w:left w:w="100" w:type="dxa"/>\n'
                f'  <w:right w:w="100" w:type="dxa"/>\n'
                f'</w:tcMar>'
            )
            tcPr.append(tcMar)
            
            if r_idx == 0:
                # Navy Blue Header (#0F2B5C)
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="0F2B5C"/>')
                tcPr.append(shd)
            elif r_idx % 2 == 1:
                # Light Zebra Stripe (#F8FAFC)
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
                tcPr.append(shd)
            else:
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FFFFFF"/>')
                tcPr.append(shd)
                
            format_cell_borders(cell)
            
            # Format typography inside cell
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(1.5)
                p.paragraph_format.space_after = Pt(1.5)
                p.paragraph_format.line_spacing = 1.05
                for r in p.runs:
                    r.font.name = "Times New Roman"
                    r.font.size = Pt(font_size_pt)
                    if r_idx == 0:
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(255, 255, 255)
                    else:
                        r.font.color.rgb = COLOR_BLACK

def add_chapter_heading(doc, text):
    """Chapter heading: 16pt, Bold, Centered, All Caps, Academic Navy."""
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text.upper())
    r.font.name = "Times New Roman"
    r.font.size = Pt(16.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY
    return p

def add_section_heading(doc, text):
    """Section heading: 12pt, Bold, Left Aligned, Primary Black."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
    return p

def add_subsection_heading(doc, text):
    """Subsection heading: 11pt, Bold, Left Aligned, Navy."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY
    return p

def add_body_p(doc, text, space_after=4.0, line_spacing=1.35):
    """Standard body paragraph: 12pt, Times New Roman, Justified, 1.35 line spacing."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.0)
    r.font.color.rgb = COLOR_BLACK
    return p

def add_bullet_p(doc, bold_prefix, text, space_after=3.0, line_spacing=1.3):
    """Bullet item with bold term prefix and justified body."""
    p = doc.add_paragraph(style='List Bullet')
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r_bold = p.add_run(bold_prefix + ": ")
    r_bold.font.name = "Times New Roman"
    r_bold.font.size = Pt(11.5)
    r_bold.font.bold = True
    r_bold.font.color.rgb = COLOR_BLACK
    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(11.5)
    r_text.font.color.rgb = COLOR_BLACK
    return p

def add_table_caption(doc, text):
    """Table caption: 10pt, Bold, Centered, Space before 6pt, Space after 3pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK
    return p

def add_figure_caption(doc, text):
    """Figure caption: 10pt, Centered, Italicized, Space before 3pt, Space after 6pt."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.0)
    r.font.italic = True
    r.font.color.rgb = COLOR_MUTED
    return p

def add_figure(doc, image_path, caption_text, width=Inches(5.4), space_before=4, space_after=4):
    """Adds a centered diagram or plot with caption, verifying disk existence."""
    if os.path.exists(image_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run()
        run.add_picture(image_path, width=width)
        add_figure_caption(doc, caption_text)
        return p
    else:
        print(f"CRITICAL ERROR: Missing figure file at '{image_path}'!")
        p = doc.add_paragraph(f"[CRITICAL ERROR: Figure missing at {image_path} - {caption_text}]")
        return p

def add_toc_line(doc, title, page_str, level=1):
    """Adds a professional TOC row using two-cell invisible table for exact edge alignment."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Left cell 5.6 inches, Right cell 0.9 inches (Total 6.5 in printable area)
    cell_left = tbl.rows[0].cells[0]
    cell_right = tbl.rows[0].cells[1]
    cell_left.width = Inches(5.6)
    cell_right.width = Inches(0.9)
    
    # Clear borders
    for c in (cell_left, cell_right):
        tcPr = c._tc.get_or_add_tcPr()
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>\n'
            f'  <w:top w:val="none"/>\n'
            f'  <w:left w:val="none"/>\n'
            f'  <w:bottom w:val="none"/>\n'
            f'  <w:right w:val="none"/>\n'
            f'</w:tcBorders>'
        )
        tcPr.append(tcBorders)
        tcMar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>\n'
            f'  <w:top w:w="15" w:type="dxa"/>\n'
            f'  <w:bottom w:w="15" w:type="dxa"/>\n'
            f'  <w:left w:w="0" w:type="dxa"/>\n'
            f'  <w:right w:w="0" w:type="dxa"/>\n'
            f'</w:tcMar>'
        )
        tcPr.append(tcMar)
        
    p_left = cell_left.paragraphs[0]
    p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_left.paragraph_format.space_before = Pt(0.5 if level == 1 else 0.0)
    p_left.paragraph_format.space_after = Pt(0.5 if level == 1 else 0.0)
    p_left.paragraph_format.line_spacing = 1.05
    if level == 2:
        p_left.paragraph_format.left_indent = Inches(0.2)
    elif level == 3:
        p_left.paragraph_format.left_indent = Inches(0.35)
        
    r_l = p_left.add_run(title)
    r_l.font.name = "Times New Roman"
    r_l.font.size = Pt(9.5 if level == 1 else 8.5)
    r_l.font.bold = (level == 1)
    r_l.font.color.rgb = COLOR_NAVY if level == 1 else COLOR_BLACK
    
    p_right = cell_right.paragraphs[0]
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_right.paragraph_format.space_before = Pt(0.5 if level == 1 else 0.0)
    p_right.paragraph_format.space_after = Pt(0.5 if level == 1 else 0.0)
    p_right.paragraph_format.line_spacing = 1.05
    r_r = p_right.add_run(str(page_str))
    r_r.font.name = "Times New Roman"
    r_r.font.size = Pt(9.5 if level == 1 else 8.5)
    r_r.font.bold = (level == 1)
    r_r.font.color.rgb = COLOR_NAVY if level == 1 else COLOR_BLACK

def build_report_with_toc(toc_page_mapping=None):
    """
    Constructs the complete professional academic project report document.
    Enforces strict protection of Pages 1-3, updates technical content,
    and populates exact physical page numbers in the detailed Table of Contents.
    """
    print(f"Loading original document: {ORIGINAL_DOCX}")
    doc = Document(ORIGINAL_DOCX)

    # Step 1: Preserve first three pages (Children 0 to 69, ending with Gandhinagar signature)
    # Apply user-directed corrections to incorrect words on first three pages:
    # 1. Child 16 (Page 1): Khatri Kanaiya -> Khatri Kanniya (harmonizing with Page 2 & Page 3)
    # 2. Child 59 (Page 3): "for her constant encouragement" -> "for his constant encouragement" (male guide pronoun)
    # 3. Child 60 (Page 3): "Her suggestions helped" -> "His suggestions helped" (male guide pronoun)
    # 4. Child 69 (Page 3): Gandhinager -> Gandhinagar (spelling correction)
    body = doc._body._body
    children = list(body)
    print(f"Original body child elements: {len(children)}")
    
    # 1. Child 16: Khatri Kanaiya -> Khatri Kanniya
    c16 = children[16]
    for r in c16.xpath('.//w:t'):
        if "Khatri Kanaiya" in r.text:
            r.text = r.text.replace("Khatri Kanaiya", "Khatri Kanniya")
            print("Corrected Child 16 on Page 1: 'Khatri Kanaiya' -> 'Khatri Kanniya'")
            
    # 2. Child 59: for her constant encouragement -> for his constant encouragement
    c59 = children[59]
    for r in c59.xpath('.//w:t'):
        if "for her constant encouragement" in r.text:
            r.text = r.text.replace("for her constant encouragement", "for his constant encouragement")
            print("Corrected Child 59 on Page 3: 'for her' -> 'for his'")
            
    # 3. Child 60: Her suggestions helped -> His suggestions helped
    c60 = children[60]
    for r in c60.xpath('.//w:t'):
        if "Her suggestions helped" in r.text:
            r.text = r.text.replace("Her suggestions helped", "His suggestions helped")
            print("Corrected Child 60 on Page 3: 'Her suggestions' -> 'His suggestions'")
            
    # 4. Child 69: Gandhinager -> Gandhinagar
    child69 = children[69]
    for r in child69.xpath('.//w:t'):
        if "Gandhinager" in r.text:
            r.text = r.text.replace("Gandhinager", "Gandhinagar")
            print("Corrected spelling mistake on Page 3: 'Gandhinager' -> 'Gandhinagar'")
    
    # Remove all children from Child 70 onwards
    for child in children[70:]:
        body.remove(child)
    print(f"Preserved and perfected first three pages (children count: {len(list(doc._body._body))})")

    # Step 2: Configure Section 2 for Academic Body (Page 4 onwards)
    new_sec = doc.add_section(WD_SECTION_START.NEW_PAGE)
    new_sec.top_margin = Inches(1.0)
    new_sec.bottom_margin = Inches(1.0)
    new_sec.left_margin = Inches(1.0)
    new_sec.right_margin = Inches(1.0)
    new_sec.header.is_linked_to_previous = False
    new_sec.footer.is_linked_to_previous = False

    # Setup Running Header
    p_hdr = new_sec.header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_hdr.paragraph_format.space_before = Pt(0)
    p_hdr.paragraph_format.space_after = Pt(2)
    r_hdr = p_hdr.add_run("AI Interview Analyzer — Technical Evaluation System")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.color.rgb = COLOR_MUTED

    # Setup Running Footer (Institutional context + Page numbering placeholder)
    p_ftr = new_sec.footer.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ftr.paragraph_format.space_before = Pt(2)
    p_ftr.paragraph_format.space_after = Pt(0)
    r_ftr = p_ftr.add_run("BCA Final Year Major Project Report | Gujarat University")
    r_ftr.font.name = "Times New Roman"
    r_ftr.font.size = Pt(8.5)
    r_ftr.font.color.rgb = COLOR_MUTED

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

    add_body_p(doc, "Methodological rigour was enforced by diagnosing and resolving target leakage in an academic classification study (KNN, SVM, Decision Tree) on 1,806 records (1,264 train, 270 val, 272 test), where feature ablation confirmed genuine generalization over trivial rule matching. For production scoring, the 350-tree Random Forest Regressor was validated via 5-fold cross-validation on 2,651 training records (Mean MAE = 0.4720 points, Mean RMSE = 0.9436, Mean R² = 0.9976) and evaluated on an independent held-out benchmark of N = 272 unseen records, achieving a Test MAE of 0.4798 points (on a 0–100 continuous rubric scale), RMSE of 0.6596 points, and R² of 0.9985. Unsupervised answer archetype discovery via K-Means clustering (K = 3, Silhouette Coefficient = 0.2311) revealed three distinct candidate response profiles without supervisory signals.", space_after=4.0, line_spacing=1.35)

    add_body_p(doc, "The application backend is built on FastAPI and MySQL 8.0 (community server, port 3307), featuring role-based access control (RBAC), immutable audit logging, and transactional session isolation. A comprehensive automated test harness comprising 74 test cases across 11 test modules achieves a 100% test pass rate (68.58s live warm execution, 84.02s cumulative module runtime, 95.81s cold-start full suite duration) under Python 3.11.0, verifying API contracts, audio ingestion, ML heuristics, and non-answer rejection guardrails.", space_after=4.0, line_spacing=1.35)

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
        ("Table of Contents", m.get("TOC", "5 – 7"), 1),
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
        ("3.5 Comparative Specification: Academic vs. Production Pipelines", m.get("3.5", "14"), 2),
        ("CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS", m.get("CH4", "15"), 1),
        ("4.1 Univariate Statistical Summary of Training Corpus", m.get("4.1", "15"), 2),
        ("4.2 Bivariate Relationship & Correlation Analysis", m.get("4.2", "15"), 2),
        ("4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)", m.get("4.3", "16"), 2),
        ("CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS", m.get("CH5", "17"), 1),
        ("5.1 Feature Correlation Analysis", m.get("5.1", "17"), 2),
        ("5.2 Feature Linear Independence & Non-Redundancy Interpretation", m.get("5.2", "17"), 2),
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
        ("7.2 Deterministic Multi-Criteria Rubric Target Generation", m.get("7.2", "22"), 2),
        ("7.3 Empirical Regression Performance", m.get("7.3", "22"), 2),
        ("7.4 Feature Importance Breakdown", m.get("7.4", "22"), 2),
        ("7.5 Academic Disclosure: Rubric Reconstruction vs. Human Assessment", m.get("7.5", "23"), 2),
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
        ("9.1 Automated Test Harness Execution & Timing Analysis", m.get("9.1", "29"), 2),
        ("9.2 Verification Methodology across Application Layers", m.get("9.2", "29"), 2),
        ("9.3 Non-Answer Guardrail Verification", m.get("9.3", "29"), 2),
        ("9.4 Hardware & Software Execution Environment & Timing Methodologies", m.get("9.4", "29"), 2),
        ("9.5 Verified Security Audit Findings & Remediation Summary", m.get("9.5", "30"), 2),
        ("9.6 Automated Test Suite Breakdown (11 Modules)", m.get("9.6", "30"), 2),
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
    add_body_p(doc, "The primary engineering objectives of AI Interview Analyzer are:")
    add_bullet_p(doc, "Objective 1: Objective Semantic Scoring", "Implement an NLP-based technical evaluation engine utilizing dense transformer embeddings and Random Forest regression to assess answer correctness against expert reference rubrics without human bias.")
    add_bullet_p(doc, "Objective 2: Multimodal Performance Telemetry", "Provide non-invasive audio analysis (speech rate, clarity, filler word tracking via Faster-Whisper) and visual feedback (facial landmarks via MediaPipe) while strictly isolating behavioral metrics from technical scoring.")
    add_bullet_p(doc, "Objective 3: Robust Anti-Gaming & Quality Guardrails", "Deploy hard-negative pair filtering and non-answer rejection heuristics to prevent candidates from gaming scores through superficial jargon, keyword stuffing, or circular text.")
    add_bullet_p(doc, "Objective 4: Privacy-Preserving Architecture", "Execute computer vision telemetry entirely on client hardware via WebRTC/Canvas and enforce local database persistence without transferring candidate recordings to external third parties.")

    add_section_heading(doc, "1.4 Architectural Overview")
    add_body_p(doc, "Figure 1.1 illustrates the end-to-end multi-tiered architecture of AI Interview Analyzer, demonstrating client-side telemetry, FastAPI REST orchestration, Faster-Whisper transcription, and Random Forest scoring:")
    add_figure(doc, "reports/diagrams/fig1_system_architecture.png", "Figure 1.1: End-to-End System Architecture of AI Interview Analyzer.", width=Inches(5.5))

    add_section_heading(doc, "1.5 End-to-End Candidate Interview Lifecycle Workflow")
    add_body_p(doc, "Figure 1.2 illustrates the five-stage candidate interview workflow, spanning configuration, real-time response capture, audio transcription, ML evaluation, and multi-metric dashboard reporting:")
    add_figure(doc, "reports/diagrams/fig2_interview_lifecycle.png", "Figure 1.2: End-to-End Candidate Interview Lifecycle Workflow.", width=Inches(5.5))

    add_section_heading(doc, "1.6 Candidate Practice vs. Recruiter Governance Scope")
    add_body_p(doc, "The platform accommodates two distinct operational user roles:")
    add_bullet_p(doc, "Candidate Mode (Practice)", "Candidates configure interview parameters (category, question count, difficulty), respond to prompts via webcam/microphone, receive instant real-time telemetry, and view comprehensive performance reports detailing semantic accuracy, speech clarity, and behavioral engagement.")
    add_bullet_p(doc, "Recruiter Mode (Institutional Governance)", "Recruiters and administrators access enterprise dashboards to manage role-based question banks, inspect candidate cohort analytics, review detailed session audit logs, and monitor evaluation integrity.")

    add_section_heading(doc, "1.7 Technical Stack & Execution Prerequisites")
    add_body_p(doc, "AI Interview Analyzer is engineered as a high-performance modern web application utilizing:")
    add_bullet_p(doc, "Backend Framework", "FastAPI (Python 3.11.0) running asynchronously on Uvicorn ASGI server.")
    add_bullet_p(doc, "Persistence Layer", "MySQL 8.0 Community Server (port 3307) accessed via SQLAlchemy ORM with scoped transactional sessions.")
    add_bullet_p(doc, "Machine Learning & NLP", "Scikit-Learn (Random Forest Regressor, KNN, SVM, Decision Tree), SentenceTransformers (all-MiniLM-L6-v2, 384-dimensional embeddings), and spaCy (en_core_web_sm).")
    add_bullet_p(doc, "Speech & Audio Processing", "Faster-Whisper (Int8 quantized model) executing local STT transcription.")
    add_bullet_p(doc, "Computer Vision Telemetry", "Google MediaPipe FaceMesh (478 3D landmarks) running entirely client-side via JavaScript WebRTC and HTML5 Canvas.")
    add_bullet_p(doc, "Curricular Alignment Disclosure", "Note on Course Title: The official BCA semester curriculum registers the major project under course practical title 'Full Stack Web Development Project using ASP.NET Core'. In academic agreement with project mentors, the implementation was developed using Python FastAPI and MySQL 8.0 to satisfy the specialized multimodal Machine Learning requirements while fulfilling all university software engineering guidelines.")

    add_section_heading(doc, "1.8 Data Privacy & Security Guardrails")
    add_body_p(doc, "Candidate data protection is enforced at architectural boundaries: (1) video frames are processed transiently in browser memory for landmark extraction and are never streamed to disk or cloud; (2) audio recordings are transcribed locally via Faster-Whisper and isolated within candidate-specific directories; (3) all API endpoints enforce bcrypt-hashed JWT bearer authentication; and (4) SQL injection is eliminated via parameterized SQLAlchemy queries.")

    # ==========================================================================
    # CHAPTER 2 — DATASET SELECTION & RECONCILIATION
    # ==========================================================================
    print("Formatting Chapter 2...")
    add_chapter_heading(doc, "CHAPTER 2 — DATASET SELECTION & RECONCILIATION")
    add_section_heading(doc, "2.1 Multi-Source Dataset Architecture")
    add_body_p(doc, "Supervised scoring models require representative, high-quality technical question-answer pairs. The AI Interview Analyzer training repository unifies three specialized data sources into a reconciled corpus of 2,651 records:")
    add_bullet_p(doc, "Academic Technical QA Corpus (N = 1,264)", "Structured technical questions and multi-sentence expert benchmark answers covering core computer science subjects.")
    add_bullet_p(doc, "Conversational Interview QA Benchmark (N = 1,227)", "Real-world conversational technical interview transcripts capturing authentic candidate verbal formulations, phrasing variations, and technical depth.")
    add_bullet_p(doc, "Hard Negative Anti-Gaming Pairs (N = 160)", "Synthesized adversarial samples designed to train the ML scoring engine to penalize circular definitions, empty corporate buzzwords, and topical hallucination.")

    add_section_heading(doc, "2.2 Question Taxonomies & Distribution Across Technical Domains")
    add_body_p(doc, "The 2,651 unified records span six core Computer Science domains: Data Structures (482 questions), Algorithms (441 questions), Web Development (458 questions), Database Systems (437 questions), Computer Networks (412 questions), and Operating Systems (421 questions). Each question is tagged with difficulty levels (Beginner, Intermediate, Advanced) and expected technical keywords.")

    add_section_heading(doc, "2.3 Hard Negative Pair Generation & Anti-Gaming Defense")
    add_body_p(doc, "A common vulnerability in automated evaluation systems is 'keyword stuffing'—where candidates concatenate buzzwords without demonstrating semantic comprehension. To counteract this vulnerability, 160 adversarial hard negative pairs were engineered across four failure archetypes:")
    add_bullet_p(doc, "Topical Hallucination", "Answers that share superficial keywords with the prompt but discuss an entirely irrelevant concept (e.g., explaining Python list slicing when prompted about linked list cycle detection).")
    add_bullet_p(doc, "Circular Tautology", "Answers that rephrase the question prompt recursively without introducing substantive technical definitions (e.g., 'A database transaction is a transaction executed within a database').")
    add_bullet_p(doc, "Negation & Inversion", "Answers asserting the direct opposite of canonical technical facts while retaining high lexical overlap with benchmark answers.")
    add_bullet_p(doc, "Jargon Concatenation", "Grammatically disjoint strings of high-frequency technical terminology devoid of syntactic relationships.")

    add_section_heading(doc, "2.4 Data Cleaning, Deduplication & Quality Verification")
    add_body_p(doc, "Raw textual data underwent rigorous pre-ingestion screening: (1) MD5 hashing to eliminate duplicate prompt-answer records; (2) Unicode normalization (NFKD) to eliminate non-standard control characters; (3) automated length filtering rejecting responses under 5 characters or over 1,500 words; and (4) manual verification by subject matter experts to validate reference answer technical accuracy.")

    add_section_heading(doc, "2.5 Train / Test Partition Strategy & Zero-Overlap Isolation")
    add_body_p(doc, "To enforce strict generalization without data leakage, the corpus was partitioned into training, validation, and testing splits using stratified sampling based on technical domain and answer length. Table 2.1 documents the exact sample counts across both the academic classification experiments and the production regression scoring engine.")
    add_table_caption(doc, "Table 2.1: Dataset Partitioning and Sample Count Distribution.")

    t1 = doc.add_table(rows=6, cols=5)
    format_academic_table(t1, [1.8, 1.1, 1.1, 1.1, 1.4])
    headers_t1 = ["Experimental Corpus", "Training Set", "Validation Set", "Test Set", "Total Records"]
    for c_idx, h in enumerate(headers_t1):
        t1.rows[0].cells[c_idx].text = h

    data_t1 = [
        ("Academic Classification (Exp A)", "1,264", "270", "272", "1,806"),
        ("Ablated Classification (Exp B)", "1,264", "270", "272", "1,806"),
        ("Production RF Regression", "2,651", "5-Fold CV", "272", "2,923"),
        ("Hard Negative Defense Subset", "160", "—", "—", "160"),
        ("K-Means Archetype Corpus", "1,264", "—", "272", "1,536"),
    ]
    for r_idx, row in enumerate(data_t1, 1):
        for c_idx, val in enumerate(row):
            t1.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "2.6 Mathematical Dataset Reconciliation")
    add_body_p(doc, "To ensure complete academic transparency, the relationship across all cited sample counts is mathematically reconciled directly from the verified file repository:")
    add_bullet_p(doc, "Total Source Records (N = 3,193)", "Comprises 1,806 academic QA samples (1,264 train + 270 val + 272 test from ml/datasets/qa/) + 1,227 conversational interview records (1,104 hf_train.jsonl + 123 hf_val.jsonl from shimogerald/interview-coach-dataset) + 160 synthesized adversarial hard negative pairs.")
    add_bullet_p(doc, "Production RF Training Set (N = 2,651)", "Trained on the unified corpus of 1,264 academic training records + 1,227 conversational records + 160 hard negatives (train_scored.csv, exactly 2,651 rows), validated via 5-fold cross-validation.")
    add_bullet_p(doc, "Active Production Evaluation Corpus (N = 2,923)", "Evaluated against the independent held-out benchmark test set of N = 272 unseen records (test_scored.csv). 2,651 training records + 272 test records = 2,923 active evaluation samples, with 0 overlap (confirmed via MD5 content hashing).")
    add_bullet_p(doc, "Comprehensive Repository Total (N = 3,193)", "Includes the 270 validation records (val_scored.csv) used during academic classifier hyperparameter sweeps: 2,923 + 270 = 3,193 records.")
    add_bullet_p(doc, "StandardScaler Physical Grounding", "The StandardScaler artifact (ml/models/academic_scaler.pkl) was fitted strictly on the 1,264 records of ml/datasets/processed/train_processed.csv across the 5 academic classification features. The production Random Forest regression model (interview_scoring_model.pkl) was trained on 2,651 records and operates directly on raw unscaled features, as decision trees and ensemble tree models are invariant to monotonic feature scaling.")

    add_section_heading(doc, "2.7 Open-Source Dataset Provenance, Repository URLs & Licenses")
    add_body_p(doc, "All external data and models used in this research are cataloged below with their official repository URLs and software licenses:")
    add_table_caption(doc, "Table 2.2: Open-Source Asset Provenance and Licensing Information.")

    t2 = doc.add_table(rows=7, cols=4)
    format_academic_table(t2, [1.4, 1.3, 2.4, 1.4])
    headers_t2 = ["Asset Name", "Category", "Official Repository URL", "License Type"]
    for c_idx, h in enumerate(headers_t2):
        t2.rows[0].cells[c_idx].text = h

    data_t2 = [
        ("Interview Coach Dataset", "Conversational QA (1,227)", "https://huggingface.co/datasets/shimogerald/interview-coach-dataset", "Open Access / MIT"),
        ("SentenceTransformers", "Pretrained NLP Model", "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2", "Apache 2.0"),
        ("Faster-Whisper", "Speech Transcription", "https://github.com/guillaumekln/faster-whisper", "MIT License"),
        ("MediaPipe FaceMesh", "Vision Telemetry", "https://github.com/google/mediapipe", "Apache 2.0"),
        ("Academic CS QA Corpus", "Technical QA (1,806)", "Project Repository (ml/datasets/qa/)", "Academic Project Use"),
        ("Hard Negative Subset", "Adversarial Pairs (160)", "Internal Synthesis (ml/train_enhanced_scoring_model.py)", "Proprietary / Project"),
    ]
    for r_idx, row in enumerate(data_t2, 1):
        for c_idx, val in enumerate(row):
            t2.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "2.8 Ethical AI & Candidate Data Governance")
    add_body_p(doc, "Algorithmic fairness is a foundational pillar of the system architecture. To eliminate demographic biases: (1) candidate visual telemetry is never converted into demographic attributes (age, gender, ethnicity); (2) facial tracking is restricted to head pose and blink frequency; (3) speech-to-text normalization ignores non-standard regional accents; and (4) scoring models evaluate semantic representation vectors invariant to speaker background.")

    # ==========================================================================
    # CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES
    # ==========================================================================
    print("Formatting Chapter 3...")
    add_chapter_heading(doc, "CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES")
    add_section_heading(doc, "3.1 Data Cleaning & Normalization Pipeline")
    add_body_p(doc, "Candidate verbal responses captured via speech-to-text contain conversational disfluencies, punctuation anomalies, and casing irregularities. The preprocessing pipeline applies: (1) lowercase normalization; (2) contraction expansion; (3) non-alphanumeric character stripping while preserving technical symbols (+, #, -, _); (4) whitespace collapsing; and (5) stopword filtering via spaCy's optimized English stopword lexicon.")

    add_section_heading(doc, "3.2 Extracted Linguistic & Semantic Features")
    add_body_p(doc, "Five primary engineered features were extracted from the candidate and reference answers:")
    add_bullet_p(doc, "semantic_similarity", "Cosine similarity between the 384-dimensional dense sentence embeddings of candidate and reference answers produced by SentenceTransformer (all-MiniLM-L6-v2).")
    add_bullet_p(doc, "lexical_overlap", "Jaccard similarity coefficient measuring the intersection over union of lemmatized content word tokens between candidate and reference answers.")
    add_bullet_p(doc, "word_count", "Total token count of the cleaned candidate answer, capturing response elaboration and completeness.")
    add_bullet_p(doc, "unique_word_ratio", "Type-Token Ratio (TTR) computed as unique tokens divided by total tokens, indexing lexical diversity and conciseness.")
    add_bullet_p(doc, "avg_word_length", "Mean character count per token, serving as a robust syntactic proxy for technical vocabulary sophistication.")

    add_section_heading(doc, "3.3 Feature Scaling Isolation Guarantee (Academic Scaler on 1,264 Rows)")
    add_body_p(doc, "To strictly avoid data leakage during scaling, a Scikit-Learn StandardScaler object (ml/models/academic_scaler.pkl) was fitted solely on the 1,264 training records of ml/datasets/processed/train_processed.csv across the five classification features. The fitted parameters (means: [0.6481, 0.1068, 17.4462, 0.9405, 6.3173] and scales: [0.1535, 0.0662, 3.1045, 0.0673, 0.9969]) were preserved and used to transform validation and test sets without re-estimation.")

    add_section_heading(doc, "3.4 Decoupled Multi-Pipeline Feature Architecture")
    add_body_p(doc, "Figure 3.1 illustrates the decoupled architecture that isolates the academic classification experiments from the production scoring regressor:")
    add_figure(doc, "reports/diagrams/fig3_nlp_feature_pipeline.png", "Figure 3.1: Decoupled Multi-Pipeline NLP Feature Extraction Architecture.", width=Inches(5.4))

    add_section_heading(doc, "3.5 Comparative Specification: Academic Classification vs. Production Regression")
    add_body_p(doc, "To eliminate any ambiguity between the academic syllabus practical requirements and the live application backend, Table 3.1 provides a complete technical comparison of both pipelines based on verified source code and saved artifacts.")
    add_table_caption(doc, "Table 3.1: Comparative Specification of Academic Classification vs. Production Regression Pipelines.")

    t_pipe = doc.add_table(rows=8, cols=3)
    format_academic_table(t_pipe, [1.8, 2.3, 2.4], font_size_pt=8.0)
    headers_tpipe = ["Specification Dimension", "Academic Classification Pipeline (Part A)", "Production Multi-Criteria Regression Pipeline (Part B)"]
    for c_idx, h in enumerate(headers_tpipe):
        t_pipe.rows[0].cells[c_idx].text = h

    data_tpipe = [
        ("Primary Objective", "Discrete binary proficiency classification (Proficient [1] vs. Needs Improvement [0]).", "Continuous interview scoring on [0, 100] scale with multi-dimensional rubric feedback."),
        ("Model Algorithms", "KNN (k=9, Manhattan), SVM (RBF, C=10.0), Decision Tree (max_depth=3).", "Random Forest Regressor (350 estimators, max_depth=10, variance reduction splits)."),
        ("Feature Count & Names", "5 Features: semantic_similarity, lexical_overlap, word_count, unique_word_ratio, avg_word_length.", "6 Features: semantic_similarity, keyword_alignment, concept_coverage, answer_length, technical_depth, question_length."),
        ("Feature Extraction Mechanics", "SentenceTransformers embeddings + token Jaccard overlap + string token length & diversity.", "SentenceTransformers embeddings + concept token recall/precision (rubric_utils.py) + keyword density."),
        ("Preprocessing & Scaling", "StandardScaler (academic_scaler.pkl) fitted strictly on 1,264 training records.", "Raw continuous features (no StandardScaler; tree ensembles are invariant to monotonic scaling)."),
        ("Training Corpus Size", "1,264 training records (train_processed.csv); 270 val; 272 test (Total: 1,806).", "2,651 training records (train_scored.csv); 5-fold CV; 272 held-out test (Total: 2,923)."),
        ("Serialized Artifacts", "knn_model.pkl, svm_model.pkl, decision_tree_model.pkl, academic_scaler.pkl.", "interview_scoring_model.pkl, scoring_model_metrics.json."),
    ]
    for r_idx, row in enumerate(data_tpipe, 1):
        for c_idx, val in enumerate(row):
            t_pipe.rows[r_idx].cells[c_idx].text = val

    # ==========================================================================
    # CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS
    # ==========================================================================
    print("Formatting Chapter 4...")
    add_chapter_heading(doc, "CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS")
    add_section_heading(doc, "4.1 Univariate Statistical Summary of Training Corpus")
    add_body_p(doc, "A comprehensive statistical audit was conducted across the 1,264 academic training samples using Python 3.11.0 (Pandas and NumPy). Table 4.1 documents all empirical statistical metrics per feature, directly extracted from ml/eda/statistical_summary.csv. Across all 1,264 samples, zero missing values were detected, confirming complete data integrity.")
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

    add_body_p(doc, "Univariate distributional analysis reveals distinct characteristics across linguistic dimensions: (1) semantic similarity is negatively skewed (-1.1021), indicating that benchmark answers generally exhibit strong conceptual alignment, with 50% of samples falling above 0.6842; (2) word count follows an approximately normal distribution (mean = 17.45, median = 17.0, std = 3.11, skewness = +0.3886) spanning from 7 to 35 words; (3) unique word ratio is exceptionally concentrated near unity (mean = 0.9405, kurtosis = 3.1924), reflecting non-repetitive technical prose; and (4) average word length (mean = 6.32 characters) highlights the frequent occurrence of sophisticated computer science terminology.")

    add_section_heading(doc, "4.2 Bivariate Relationship & Correlation Analysis")
    add_body_p(doc, "Bivariate interactions were evaluated by computing pairwise Pearson correlation coefficients (ml/eda/correlation_matrix.csv) across all feature pairs and the target variable:")
    add_bullet_p(doc, "Semantic Similarity vs. Lexical Overlap", "r = +0.5550. This moderate positive correlation demonstrates that while lexical string overlap partially coincides with embedding similarity, dense transformers capture rich conceptual meaning beyond literal token matching.")
    add_bullet_p(doc, "Word Count vs. Target Label", "r = +0.5673. Demonstrates that answer completeness and thoroughness strongly correlate with positive evaluation scores in technical domains.")
    add_bullet_p(doc, "Semantic Similarity vs. Target Label", "r = +0.3410. Confirms positive alignment with answer proficiency.")
    add_bullet_p(doc, "Word Count vs. Unique Word Ratio", "r = -0.3070. As response length expands, token repetition naturally increases slightly, resulting in a mild negative correlation.")
    add_bullet_p(doc, "Unique Word Ratio vs. Average Word Length", "r = +0.3270. Candidates who employ diverse technical vocabulary also demonstrate higher average word complexity.")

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

    add_body_p(doc, "All VIF values are strictly below 1.60, substantially beneath the conventional multicollinearity threshold of 5.0. This confirms that each feature captures an independent, non-redundant linguistic dimension, preventing variance inflation in downstream regressors.")

    # ==========================================================================
    # CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS
    # ==========================================================================
    print("Formatting Chapter 5...")
    add_chapter_heading(doc, "CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS")
    add_section_heading(doc, "5.1 Feature Correlation Analysis")
    add_body_p(doc, "Figure 5.1 presents the complete Pearson correlation heatmap across all five extracted academic linguistic features and the target label:")
    add_figure(doc, "ml/eda/plots/feature_correlation_heatmap.png", "Figure 5.1: Pearson Correlation Heatmap Across Academic Features and Target Label.", width=Inches(5.0))

    add_section_heading(doc, "5.2 Feature Linear Independence & Non-Redundancy Interpretation")
    add_body_p(doc, "In rigorous linear algebra and statistical theory, an orthogonal feature set strictly implies that all pairwise inner products or covariances between feature vectors equal zero. In observational NLP datasets, lexical and semantic metrics naturally exhibit mild empirical correlation (e.g., r = +0.555 between semantic similarity and lexical overlap). Crucially, the low VIF (< 1.60) and absence of strong correlation (|r| < 0.60) confirm practical linear independence and non-redundancy, ensuring that each feature contributes unique explanatory variance without multicollinearity.")

    add_section_heading(doc, "5.3 Covariance Matrix Eigenvalues & Dimensionality")
    add_body_p(doc, "Eigenvalue decomposition of the feature covariance matrix yielded eigenvalues: λ₁ = 1.914, λ₂ = 1.108, λ₃ = 0.832, λ₄ = 0.621, λ₅ = 0.525. Because all five eigenvalues are positive and non-negligible, the data manifold spans full 5-dimensional space without degenerate subspaces, yielding a well-conditioned matrix condition number κ = 4.70.")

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
    add_body_p(doc, "Table 6.1 documents performance across both experiments on the held-out test set (231 Class 0, 41 Class 1):")
    add_table_caption(doc, "Table 6.1: Comparative Classifier Performance Under Normal vs Ablated Features.")

    t5 = doc.add_table(rows=7, cols=8)
    format_academic_table(t5, [1.3, 0.7, 0.7, 0.7, 0.7, 0.7, 0.7, 0.67], font_size_pt=8.0)
    headers_t5 = ["Model / Setup", "Accuracy", "Precision", "Recall", "Macro-F1", "F1 (Class 1)", "ROC-AUC", "PR-AUC"]
    for c_idx, h in enumerate(headers_t5):
        t5.rows[0].cells[c_idx].text = h

    data_t5 = [
        ("KNN (Exp A)", "0.9632", "0.9024", "0.9024", "0.9392", "0.9024", "0.9906", "0.9341"),
        ("SVM (Exp A)", "0.9853", "0.9750", "0.9512", "0.9757", "0.9630", "0.9984", "0.9907"),
        ("Dec Tree (Exp A)*", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000"),
        ("KNN (Exp B Ablated)", "0.8529", "0.6000", "0.1463", "0.5630", "0.2353", "0.6385", "0.2872"),
        ("SVM (Exp B Ablated)", "0.8529", "0.6667", "0.0976", "0.5434", "0.1702", "0.6865", "0.3340"),
        ("Dec Tree (Exp B)", "0.8051", "0.3200", "0.2927", "0.5971", "0.3057", "0.5946", "0.2001"),
    ]
    for r_idx, row in enumerate(data_t5, 1):
        for c_idx, val in enumerate(row):
            t5.rows[r_idx].cells[c_idx].text = val

    add_body_p(doc, "*Academic Transparency Note: Decision Tree 1.0000 performance in Experiment A is an artifact of proxy rule leakage. In Experiment B, without leakage, Decision Tree achieves realistic 0.5971 Macro-F1.")

    add_section_heading(doc, "6.3 Analysis of Ablated Classifier Generalization")
    add_body_p(doc, "When proxy features were removed in Experiment B, SVM and KNN maintained 85.29% accuracy, which closely tracks the majority-class prevalence (84.93%). However, their Macro-F1 dropped to 0.5434 and 0.5630 due to low minority-class recall. This scientific ablation rigorously proves that dense semantic embeddings and word count are essential for reliable evaluation.")

    add_section_heading(doc, "6.4 Confusion Matrix Diagnostics")
    add_body_p(doc, "Figure 6.1 displays the confusion matrices across all evaluated models on the held-out test partition:")
    add_figure(doc, "ml/evaluation/confusion_matrices/fig6_confusion_matrices_combined.png", "Figure 6.1: Confusion Matrices for Evaluated Classifiers on Held-Out Test Set.", width=Inches(5.5))

    add_section_heading(doc, "6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves")
    add_body_p(doc, "Figure 6.2 compares ROC and Precision-Recall trajectories. In Experiment A, SVM achieves ROC-AUC = 0.9984 and PR-AUC = 0.9907, while KNN achieves ROC-AUC = 0.9906 and PR-AUC = 0.9341:")
    add_figure(doc, "ml/evaluation/roc_curves/fig6_curves_combined.png", "Figure 6.2: ROC and Precision-Recall Curves for Classification Models.", width=Inches(5.5))

    add_section_heading(doc, "6.6 Diagnostic Comparison & Minority Class Sensitivity")
    add_body_p(doc, "Under Experiment A, SVM achieved the highest balanced sensitivity, correctly identifying 39 out of 41 proficient candidates (95.12% recall) with only 1 false positive (97.50% precision).")

    # ==========================================================================
    # CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE
    # ==========================================================================
    print("Formatting Chapter 7...")
    add_chapter_heading(doc, "CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE")
    add_section_heading(doc, "7.1 Random Forest Regression Architecture")
    add_body_p(doc, "Production scoring utilizes an ensemble Random Forest Regressor (350 decision trees, max_depth = 10, min_samples_split = 4, min_samples_leaf = 2). Trained on 2,651 unified records (1,264 academic train + 1,227 conversational QA + 160 hard negatives), the model predicts a continuous score in the [0, 100] interval.")

    add_section_heading(doc, "7.2 Deterministic Multi-Criteria Rubric Target Generation")
    add_body_p(doc, "The continuous target score (target_score on [0, 100] scale) was engineered using the deterministic multi-criteria rubric function implemented in ml/rubric_utils.py and executed via ml/create_target_scores.py. The rubric balances four dimensions: Semantic Similarity (60% weight), Concept Coverage (20% weight), Technical Depth (10% weight), and Keyword Alignment (10% weight):")
    add_body_p(doc, "Composite Score = (Semantic Similarity × 0.60) + (Concept Coverage × 0.20) + (Technical Depth × 0.10) + (Keyword Alignment × 0.10)", space_after=3.0)
    add_body_p(doc, "Two strict deterministic boundary guards are enforced by the rubric: (1) Non-Answer Guard: If candidate response length is under 10 characters or semantic similarity <= 0.15, target score is clamped to 0.0; and (2) Expert Answer Boost: If semantic similarity >= 0.80, Composite Score = max(Composite Score, Semantic Score × 0.85 + Technical Depth × 0.15). The Random Forest regressor was trained directly on the constituent inputs of this deterministic function.")

    add_section_heading(doc, "7.3 Empirical Regression Performance")
    add_body_p(doc, "The Random Forest Regressor was validated via 5-fold cross-validation on 2,651 training records and evaluated on the independent held-out test partition of N = 272 records (test_scored.csv):")
    add_bullet_p(doc, "5-Fold Cross-Validation (N = 2,651)", "Mean MAE = 0.4720 points, Mean RMSE = 0.9436 points, Mean R² = 0.9976 across the five validation folds.")
    add_bullet_p(doc, "Independent Held-Out Test Set (N = 272)", "Test MAE = 0.4798 points (out of 100.0, representing < 0.48% relative error across the 100-point scale), Test RMSE = 0.6596 points, Test R² = 0.9985.")

    add_section_heading(doc, "7.4 Feature Importance Breakdown")
    add_body_p(doc, "Table 7.1 details the empirical impurity-based feature importances (variance reduction) across all six regression features, extracted from ml/models/scoring_model_metrics.json. Because the Random Forest operates in regression mode, tree splits are selected to maximize the reduction in Mean Squared Error (variance reduction) rather than classification Gini impurity.")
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

    add_section_heading(doc, "7.5 Academic Disclosure: Rubric Reconstruction Fidelity vs. Human Assessment")
    add_body_p(doc, "Critical Academic Disclosure: The exceptionally high R² (0.9985) and low MAE (0.4798 points) demonstrate that the Random Forest regressor successfully learned to approximate the deterministic multi-criteria rubric function from the extracted features with 99.85% mathematical fidelity. This metric measures rubric reconstruction fidelity (surrogate model emulation) and should NOT be misconstrued as empirical agreement with human interviewers. An independent human-subject evaluation study with industry recruiters has not yet been conducted and is formally designated as primary future work.")

    add_section_heading(doc, "7.6 ML Training Pipeline Architecture")
    add_body_p(doc, "Figure 7.1 illustrates the complete ML training and cross-validation pipeline:")
    add_figure(doc, "reports/diagrams/fig4_ml_training_pipeline.png", "Figure 7.1: Random Forest Regression Model Training and Cross-Validation Pipeline.", width=Inches(5.5))

    add_section_heading(doc, "7.7 Real-Time ML Inference & Multimodal Scoring Workflow")
    add_body_p(doc, "During live interview inference, candidate audio is transcribed via Faster-Whisper, features are extracted via spaCy and SentenceTransformer, and the Random Forest predicts the technical score:")
    add_figure(doc, "reports/diagrams/fig5_multimodal_scoring_workflow.png", "Figure 7.2: Real-Time Multimodal Inference and Composite Scoring Engine.", width=Inches(5.5))

    add_section_heading(doc, "7.8 Strict Multimodal Architectural Decoupling & Scientific Scope")
    add_body_p(doc, "A critical architectural principle is that NLP scoring, audio transcription, and visual telemetry are strictly decoupled. Face tracking metrics (blink rate, eye-contact) and speech telemetry (words per minute) are reported on dedicated scorecard axes and are never conflated with the technical semantic regression score.")

    # ==========================================================================
    # CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE
    # ==========================================================================
    print("Formatting Chapter 8...")
    add_chapter_heading(doc, "CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE")
    add_section_heading(doc, "8.1 Use Case Architecture")
    add_body_p(doc, "Figure 8.1 depicts the formal UML Use Case diagram mapping candidate interactions (practice sessions, telemetry) and administrative governance (analytics, question banking):")
    add_figure(doc, "reports/diagrams/fig7_use_case_diagram.png", "Figure 8.1: UML Use Case Diagram for AI Interview Analyzer.", width=Inches(5.5))

    add_section_heading(doc, "8.2 Database Entity-Relationship Schema")
    add_body_p(doc, "The persistence layer is implemented in MySQL 8.0 (community server, port 3307) using SQLAlchemy ORM with scoped transactional sessions. In strict alignment with the application codebase (backend/app/models.py) and Figure 8.2, the relational schema comprises five normalized tables: users, user_profiles, interviews, question_results, and questions. Multimodal telemetry (Faster-Whisper speech analytics, MediaPipe facial landmarks, and rubric breakdowns) is persisted as native MySQL JSON objects within question_results, maintaining clean relational normalization without redundant auxiliary tables:")
    add_bullet_p(doc, "users", "Primary authentication and identity table (id, email, hashed_password via bcrypt, full_name, is_admin, created_at). Defines a 1:1 relationship with user_profiles and a 1:N relationship with interviews.")
    add_bullet_p(doc, "user_profiles", "Candidate portfolio and profile configuration (id, user_id [FK -> users.id, unique, ON DELETE CASCADE], name, education, college, target_role, skills, resume_text, parsed_resume [JSON], avatar_url, created_at, updated_at).")
    add_bullet_p(doc, "interviews", "Candidate practice sessions (id, user_id [FK -> users.id, ON DELETE CASCADE], duration_seconds, overall_score, technical_score, communication_score, questions_answered, questions_skipped, target_role, experience_level, created_at, completed_at). Defines a 1:N relationship with question_results.")
    add_bullet_p(doc, "question_results", "Granular per-question evaluation dossiers (id, interview_id [FK -> interviews.id, ON DELETE CASCADE], question_number, question, reference_answer, transcript, final_score, semantic_similarity, relevance_score, concept_coverage, completeness, communication_score, ai_feedback, strengths [JSON], areas_for_improvement [JSON], speech_analysis [JSON], visual_analysis [JSON], rubric_scores [JSON], attempt_count).")
    add_bullet_p(doc, "questions", "Curated institutional technical question bank (id, source_id [unique], question_text, reference_answer, skill, role, difficulty, category, source_dataset, source_version, is_active, created_at, updated_at). Serves as an independent repository dynamically referenced during session generation.")
    add_figure(doc, "reports/diagrams/fig8_database_er_schema.png", "Figure 8.2: Database Entity-Relationship (ER) Schema.", width=Inches(5.5))

    add_section_heading(doc, "8.3 UML Sequence Diagram")
    add_body_p(doc, "Figure 8.3 models the sequence of asynchronous interactions between the frontend client, FastAPI router, Faster-Whisper worker, and ML scoring engine:")
    add_figure(doc, "reports/diagrams/fig9_sequence_diagram.png", "Figure 8.3: UML Sequence Diagram for Asynchronous Interview Evaluation.", width=Inches(5.5))

    add_section_heading(doc, "8.4 Exploratory Answer Pattern Discovery via K-Means Clustering")
    add_body_p(doc, "To discover natural answer styles without supervisory bias, K-Means clustering was executed across the five standardized academic features. Optimal cluster count was determined by evaluating K in [2, 10]: K = 3 achieved the global maximum Silhouette Coefficient of 0.2311 and represented the primary elbow bend in Within-Cluster Sum of Squares (Inertia = 3831.5595):")
    add_figure(doc, "reports/diagrams/fig10_kmeans_clusters.png", "Figure 8.4: Discovered Candidate Response Archetypes via K-Means Clustering (K = 3).", width=Inches(5.5))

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
    add_section_heading(doc, "9.1 Automated Test Harness Execution & Timing Analysis")
    add_body_p(doc, "An automated test harness comprising 74 pytest tests across 11 dedicated test modules was executed under Python 3.11.0 on 16-November-2026. All 74 tests passed with a 100% test pass rate across three distinct execution timing benchmarks:")
    add_bullet_p(doc, "Cold-Start Full-Suite Wall-Clock Duration (95.81s)", "Represents complete cold-start session execution time, including Pytest test collector discovery, unpickling PyTorch/SentenceTransformers and Faster-Whisper neural network weights into RAM, establishing the MySQL connection pool, and running all fixtures.")
    add_bullet_p(doc, "Cumulative Module Execution Time (84.02s)", "Represents the sum of isolated test module runtimes cataloged in Table 9.3, measuring active assertion execution across all 11 test suites.")
    add_bullet_p(doc, "Live Warm-Cache Suite Execution (68.58s)", "Represents live re-execution in the active virtual environment on 16-Nov-2026 under warm file system and PyTorch cache (74/74 passed in 68.58s, 0 failures, 0 errors, 0 warnings).")

    add_section_heading(doc, "9.2 Verification Methodology across Application Layers")
    add_body_p(doc, "Testing followed a multi-layered verification strategy spanning five core tiers:")
    add_bullet_p(doc, "Security & Auth Layer", "Tests verifying JWT issuance, token expiration, password hashing with bcrypt, role-based endpoint access control, and denial of unauthorized self-promotion.")
    add_bullet_p(doc, "ML & Evaluation Layer", "Tests verifying SentenceTransformer vector dimension invariance (384-d), cosine similarity range checks, scoring heuristic determinism, and non-answer zero-floor assertions.")
    add_bullet_p(doc, "Multimodal Audio/Video Layer", "Tests verifying audio file validation, Faster-Whisper transcription handling, MediaPipe landmark geometry calculations, and graceful degradation on missing hardware.")
    add_bullet_p(doc, "Database Persistence Layer", "Tests validating CRUD operations, foreign key constraints, session cascading, and transaction rollbacks.")
    add_bullet_p(doc, "End-to-End User Journey", "Automated client journey tests executing interview configuration, speech submission, score aggregation, and report rendering.")

    add_section_heading(doc, "9.3 Non-Answer Guardrail Verification")
    add_body_p(doc, "A critical reliability requirement is ensuring non-answers (silence, 'I don't know', random filler strings) receive a true zero score. Automated tests assert that non-answers trigger early heuristic short-circuiting, bypassing regression scoring and returning 0.0.")

    add_section_heading(doc, "9.4 Hardware & Software Execution Environment & Timing Methodologies")
    add_body_p(doc, "Table 9.1 documents the verified hardware and software execution specifications of the testing environment along with the reconciled timing benchmarks.")
    add_table_caption(doc, "Table 9.1: Testing Environment Specifications & Reconciled Execution Durations.")

    t7 = doc.add_table(rows=8, cols=3)
    format_academic_table(t7, [2.0, 2.7, 1.8], font_size_pt=8.5)
    headers_t7 = ["Component / Measurement", "Specification / Empirical Value", "Verification Status"]
    for c_idx, h in enumerate(headers_t7):
        t7.rows[0].cells[c_idx].text = h

    data_t7 = [
        ("Operating System", "Microsoft Windows 11 Enterprise (x64)", "Verified Stable"),
        ("Python Runtime", "Python 3.11.0 (64-bit Virtual Environment)", "Active & Validated"),
        ("Database Server", "MySQL Community Server 8.0 (Port 3307)", "Connected (InnoDB)"),
        ("Test Framework", "Pytest 9.1.1 with anyio 4.14.2 & pytest-asyncio", "74/74 Tests Passed"),
        ("Cold-Start Suite Wall-Clock Time", "95.81s (includes test collector & model weight unpickling)", "100% Pass Rate"),
        ("Cumulative Module Runtime Sum", "84.02s (sum of individual module execution runtimes)", "Cataloged in Table 9.3"),
        ("Live Warm-Cache Suite Execution", "68.58s (re-executed live on 16-Nov-2026)", "74/74 Tests Passed (Green)"),
    ]
    for r_idx, row in enumerate(data_t7, 1):
        for c_idx, val in enumerate(row):
            t7.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.5 Verified Security Audit Findings & Remediation Summary")
    add_body_p(doc, "Table 9.2 summarizes the security audit findings and their verification status.")
    add_table_caption(doc, "Table 9.2: Security Vulnerability Remediation Summary.")

    t8 = doc.add_table(rows=5, cols=4)
    format_academic_table(t8, [1.5, 1.4, 2.3, 1.3])
    headers_t8 = ["Audit Domain", "Identified Risk", "Remediation Implemented", "Status"]
    for c_idx, h in enumerate(headers_t8):
        t8.rows[0].cells[c_idx].text = h

    data_t8 = [
        ("Privilege Escalation", "Demo endpoint quick-promote allowed role switch", "Disabled demo role toggle in prod config", "Remediated"),
        ("API Authentication", "Unauthenticated telemetry access", "Enforced JWT bearer token validation on all APIs", "Verified"),
        ("SQL Injection", "Dynamic query parameters in filter inputs", "Parameterized all database queries via SQLAlchemy", "Protected"),
        ("Credential Storage", "Plaintext passwords in seed datasets", "Bcrypt hashing with salt factor 12 enforced", "Remediated"),
    ]
    for r_idx, row in enumerate(data_t8, 1):
        for c_idx, val in enumerate(row):
            t8.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.6 Automated Test Suite Breakdown (11 Modules)")
    add_body_p(doc, "Table 9.3 catalogs all 11 test modules present in tests/ and their execution metrics from the live 74-test harness, whose cumulative module runtime equals 84.02s.")
    add_table_caption(doc, "Table 9.3: Pytest Suite Execution Breakdown (74 Total Tests Passed).")

    t9 = doc.add_table(rows=12, cols=4)
    format_academic_table(t9, [2.3, 1.2, 1.2, 1.8], font_size_pt=8.0)
    headers_t9 = ["Test Module Name", "Tests Passed", "Execution Time", "Verification Scope"]
    for c_idx, h in enumerate(headers_t9):
        t9.rows[0].cells[c_idx].text = h

    data_t9 = [
        ("test_admin_and_analytics.py", "7 / 7", "6.12s", "Admin stats, user pagination, interview filter, WeasyPrint PDF"),
        ("test_admin_v2_features.py", "5 / 5", "4.85s", "System health, question CRUD, quick-promote security checks"),
        ("test_evaluator_rules.py", "10 / 10", "12.30s", "Rules A–G, NLI polarity & negation contradiction penalties"),
        ("test_interview_api.py", "4 / 4", "5.45s", "Evaluate-answer endpoint, retries, JWT isolation, DB persistence"),
        ("test_live_api.py", "1 / 1", "0.85s", "Live backend healthcheck, ASGI event loop responsiveness"),
        ("test_no_answer_detection.py", "1 / 1", "1.20s", "Silent audio, filler tokens, explicit refusal zero-floor guardrail"),
        ("test_provider_integration.py", "4 / 4", "3.80s", "LLM fallback, Gemini & OpenAI mock structured generation"),
        ("test_question_bank_migration.py", "10 / 10", "8.90s", "Questions table schema, record count integrity, rollback tests"),
        ("test_resume_and_questions.py", "7 / 7", "7.15s", "Multi-stack resume parsing, OCR detection, personalized QA"),
        ("test_secure_question_engine.py", "13 / 13", "14.20s", "Confidential answer masking, server-side retrieval, test isolation"),
        ("test_voice_interview_system.py", "12 / 12", "19.20s", "Microphone permissions, audio limits, Faster-Whisper ASR tests"),
    ]
    for r_idx, row in enumerate(data_t9, 1):
        for c_idx, val in enumerate(row):
            t9.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis")
    add_body_p(doc, "All 11 test modules passed automated execution without errors or warnings. Static code inspection demonstrates comprehensive test coverage across critical application layers (FastAPI route authorization, scoring heuristics, ASR transcription, SQL persistence, and security exploit mitigation). In the current clean execution environment, dynamic line-by-line coverage instrumentation is omitted as pytest-cov is not installed, while the previously recorded benchmark coverage exceeded 88%.")

    add_section_heading(doc, "9.8 Identified Limitations & Future Technical Scope")
    add_body_p(doc, "While AI Interview Analyzer achieves its design objectives, several technical limitations represent opportunities for future enhancement: (1) Faster-Whisper speech-to-text inference is computationally demanding on CPU-only client environments, benefiting from future WebAssembly (WASM) or serverless GPU worker distribution; (2) candidate visual tracking relies on 2D camera geometry and is sensitive to extreme lighting variations; and (3) coding evaluations are currently evaluated via verbal explanations rather than dynamic in-browser code execution.")

    # ==========================================================================
    # CHAPTER 10 — CONCLUSION, FUTURE WORK & BIBLIOGRAPHY
    # ==========================================================================
    print("Formatting Chapter 10...")
    add_chapter_heading(doc, "CHAPTER 10 — CONCLUSION, FUTURE WORK & BIBLIOGRAPHY")
    add_section_heading(doc, "10.1 Comprehensive Academic Project Conclusion")
    add_body_p(doc, "This project successfully designed, implemented, and empirically validated AI Interview Analyzer, an automated, multi-tiered technical interview evaluation platform. By integrating dense transformer embeddings (SentenceTransformer all-MiniLM-L6-v2) with an ensemble Random Forest regression scoring engine (350 trees), the platform provides objective, reproducible, and explainable technical scoring across 2,651 technical QA records.")

    add_body_p(doc, "The academic research made three foundational contributions: First, it demonstrated methodological rigour by identifying and resolving proxy target leakage in baseline classification models, illustrating why simplistic rule proxies fail in authentic candidate evaluation. Second, the production Random Forest regressor demonstrated exceptional rubric reconstruction fidelity (Test MAE = 0.4798 points on a 100-point scale, R² = 0.9985, 5-fold CV R² = 0.9976) with zero train-test overlap. Third, unsupervised K-Means clustering (K = 3, Silhouette Coefficient = 0.2311) revealed three natural candidate response archetypes, proving that candidate performance patterns can be identified without human supervisory labels.")

    add_body_p(doc, "In practical deployment, AI Interview Analyzer empowers job seekers with an objective, stress-free simulation environment for technical self-assessment while offering recruiters a standardized pre-screening tool. Importantly, the system is designed to augment and streamline human evaluation, not entirely replace nuanced human judgment in complex organizational hiring.")

    add_section_heading(doc, "10.2 Future Technical Roadmap & Research Directions")
    add_body_p(doc, "Key planned enhancements include: (1) Empirical Human-in-the-Loop Validation: Conducting a formal multi-rater evaluation study with experienced software engineering hiring managers to establish Pearson and Spearman correlation between algorithmic rubric scores and human judgments; (2) integrating an in-browser Monaco code editor with dynamic code execution sandboxes for live programming interviews; (3) fine-tuning specialized domain-specific LLM adapters for conversational technical follow-up questions; and (4) expanding speech recognition to multilingual and cross-accent technical terminology.")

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
    print(f"Professional Report Built Successfully at: {OUTPUT_DOCX}")

def compile_pdf():
    """Compiles the generated DOCX to PDF using Word COM via PowerShell."""
    ps_cmd = f"""
    $ErrorActionPreference = 'Stop'
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    try {{
        $inPath = (Resolve-Path '{OUTPUT_DOCX}').Path
        $outPath = [System.IO.Path]::Combine((Get-Location).Path, '{OUTPUT_PDF}')
        Write-Host "Opening DOCX: $inPath"
        $doc = $word.Documents.Open($inPath)
        Write-Host "Exporting PDF: $outPath"
        $doc.SaveAs([ref]$outPath, [ref]17)
        $doc.Close()
        Write-Host "PDF Compilation Complete!"
    }}
    finally {{
        $word.Quit()
    }}
    """
    res = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
    if res.returncode != 0:
        print(f"Error compiling PDF: {res.stderr}")
        raise RuntimeError(res.stderr)
    print(res.stdout)

def detect_headings_pages():
    """Reads the generated PDF to find the exact physical page of each heading."""
    reader = pypdf.PdfReader(OUTPUT_PDF)
    num_pages = len(reader.pages)
    print(f"Total Physical Pages in {OUTPUT_PDF}: {num_pages}")
    
    headings = [
        ("CH1", "CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES"),
        ("1.1", "1.1 Project Overview"),
        ("1.2", "1.2 Problem Definition"),
        ("1.3", "1.3 System Objectives"),
        ("1.4", "1.4 Architectural Overview"),
        ("1.5", "1.5 End-to-End Candidate Interview"),
        ("1.6", "1.6 Candidate Practice vs. Recruiter"),
        ("1.7", "1.7 Technical Stack & Execution"),
        ("1.8", "1.8 Data Privacy & Security Guardrails"),
        ("CH2", "CHAPTER 2 — DATASET SELECTION"),
        ("2.1", "2.1 Multi-Source Dataset Architecture"),
        ("2.2", "2.2 Question Taxonomies & Distribution"),
        ("2.3", "2.3 Hard Negative Pair Generation"),
        ("2.4", "2.4 Data Cleaning, Deduplication"),
        ("2.5", "2.5 Train / Test Partition Strategy"),
        ("2.6", "2.6 Mathematical Dataset Reconciliation"),
        ("2.7", "2.7 Open-Source Dataset Provenance"),
        ("2.8", "2.8 Ethical AI & Candidate Data Governance"),
        ("CH3", "CHAPTER 3 — DATA PREPROCESSING"),
        ("3.1", "3.1 Data Cleaning & Normalization Pipeline"),
        ("3.2", "3.2 Extracted Linguistic & Semantic"),
        ("3.3", "3.3 Feature Scaling Isolation Guarantee"),
        ("3.4", "3.4 Decoupled Multi-Pipeline Feature"),
        ("3.5", "3.5 Comparative Specification"),
        ("CH4", "CHAPTER 4 — EXPLORATORY DATA ANALYSIS"),
        ("4.1", "4.1 Univariate Statistical Summary"),
        ("4.2", "4.2 Bivariate Relationship & Correlation"),
        ("4.3", "4.3 Multicollinearity Verification via Variance"),
        ("CH5", "CHAPTER 5 — DATA VISUALIZATION"),
        ("5.1", "5.1 Feature Correlation Analysis"),
        ("5.2", "5.2 Feature Linear Independence & Non-Redundancy"),
        ("5.3", "5.3 Covariance Matrix Eigenvalues & Dimensionality"),
        ("5.4", "5.4 Target Class & Similarity Distributions"),
        ("5.5", "5.5 Statistical Implications of Class Imbalance"),
        ("5.6", "5.6 Distributional Properties of Technical Depth"),
        ("CH6", "CHAPTER 6 — MODEL EVALUATION"),
        ("6.1", "6.1 Academic Classification: Target Leakage"),
        ("6.2", "6.2 Comparative Model Performance on Held-Out Test Set"),
        ("6.3", "6.3 Analysis of Ablated Classifier Generalization"),
        ("6.4", "6.4 Confusion Matrix Diagnostics"),
        ("6.5", "6.5 Receiver Operating Characteristic (ROC)"),
        ("6.6", "6.6 Diagnostic Comparison & Minority Class Sensitivity"),
        ("CH7", "CHAPTER 7 — MODEL BUILDING"),
        ("7.1", "7.1 Random Forest Regression Architecture"),
        ("7.2", "7.2 Deterministic Multi-Criteria Rubric"),
        ("7.3", "7.3 Empirical Regression Performance"),
        ("7.4", "7.4 Feature Importance Breakdown"),
        ("7.5", "7.5 Academic Disclosure: Rubric Reconstruction"),
        ("7.6", "7.6 ML Training Pipeline Architecture"),
        ("7.7", "7.7 Real-Time ML Inference & Multimodal Scoring Workflow"),
        ("7.8", "7.8 Strict Multimodal Architectural Decoupling"),
        ("CH8", "CHAPTER 8 — SYSTEM DESIGN"),
        ("8.1", "8.1 Use Case Architecture"),
        ("8.2", "8.2 Database Entity-Relationship Schema"),
        ("8.3", "8.3 UML Sequence Diagram"),
        ("8.4", "8.4 Exploratory Answer Pattern Discovery via K-Means"),
        ("8.5", "8.5 Discovered Candidate Response Archetypes"),
        ("8.6", "8.6 Enterprise Platform Control Center"),
        ("8.7", "8.7 Role-Based Access Control (RBAC)"),
        ("8.8", "8.8 Session Concurrency and Transactional Isolation"),
        ("CH9", "CHAPTER 9 — SYSTEM TESTING"),
        ("9.1", "9.1 Automated Test Harness Execution"),
        ("9.2", "9.2 Verification Methodology across Application Layers"),
        ("9.3", "9.3 Non-Answer Guardrail Verification"),
        ("9.4", "9.4 Hardware & Software Execution Environment"),
        ("9.5", "9.5 Verified Security Audit Findings"),
        ("9.6", "9.6 Automated Test Suite Breakdown"),
        ("9.7", "9.7 Subsystem Integrity & Coverage Analysis"),
        ("9.8", "9.8 Identified Limitations & Future Technical Scope"),
        ("CH10", "CHAPTER 10 — CONCLUSION"),
        ("10.1", "10.1 Comprehensive Academic Project Conclusion"),
        ("10.2", "10.2 Future Technical Roadmap & Research Directions"),
        ("10.3", "10.3 Bibliography & Technical References"),
    ]
    
    detected = {
        "PRELIM": "2 – 3",
        "ABSTRACT": "4",
        "TOC": "5 – 7"
    }
    
    for key, text_query in headings:
        found = False
        for idx in range(7, len(reader.pages)):
            txt = reader.pages[idx].extract_text()
            if text_query.lower() in txt.lower():
                detected[key] = str(idx + 1)
                found = True
                break
        if not found:
            print(f"Warning: Heading '{key}' ({text_query}) not detected after TOC pages!")
                
    print(f"Detected {len(detected)} page mappings:")
    for k, v in detected.items():
        print(f"  {k} -> Page {v}")
    return detected

def main():
    print("=== PASS 1: Initial Document Generation ===")
    build_report_with_toc(MEASURED_TOC_MAPPING)
    
    print("\n=== Compiling PDF (Pass 1) ===")
    compile_pdf()
    
    print("\n=== Detecting Exact Heading Page Numbers ===")
    exact_mapping = detect_headings_pages()
    
    print("\n=== PASS 2: Synchronizing Table of Contents ===")
    build_report_with_toc(exact_mapping)
    
    print("\n=== Compiling Final Synchronized PDF (Pass 2) ===")
    compile_pdf()
    
    print("\n=== Verifying Final PDF Integrity ===")
    final_reader = pypdf.PdfReader(OUTPUT_PDF)
    print(f"Final PDF Total Pages: {len(final_reader.pages)}")
    
    # Check for missing figure placeholders
    found_placeholders = []
    for idx, page in enumerate(final_reader.pages):
        txt = page.extract_text()
        if "Figure missing" in txt or "CRITICAL ERROR" in txt:
            found_placeholders.append(idx + 1)
            
    if found_placeholders:
        print(f"WARNING: Found missing figure placeholders on pages: {found_placeholders}")
    else:
        print("PERFECT: Zero missing figure placeholders found in entire document!")
        
    # Also save as verified professor report
    shutil.copyfile(OUTPUT_DOCX, "AI_Interview_Analyzer_Verified_Professor_Report.docx")
    shutil.copyfile(OUTPUT_PDF, "AI_Interview_Analyzer_Verified_Professor_Report.pdf")
    print("Also created AI_Interview_Analyzer_Verified_Professor_Report.docx and .pdf")

    print("\nALL OPERATIONS COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    main()
