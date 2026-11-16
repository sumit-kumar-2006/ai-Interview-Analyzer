import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

OUTPUT_DOCX = "Documentation_Final_Audit/Final_Verified_Report.docx"

# Palette: Executive Academic Oxford Navy & Slate
COLOR_NAVY = RGBColor(15, 43, 92)       # Oxford Navy #0F2B5C
COLOR_SAPPHIRE = RGBColor(2, 132, 199)  # Sapphire Blue #0284C7
COLOR_DARK = RGBColor(15, 23, 42)       # Dark Charcoal #0F172A
COLOR_BODY = RGBColor(30, 41, 59)       # Slate 800 #1E293B
COLOR_MUTED = RGBColor(71, 85, 105)     # Slate 600 #475569

def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_chapter_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(15.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY
    return p

def add_section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.page_break_before = False
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_SAPPHIRE
    return p

def add_body_p(doc, text="", bold_prefix=None, space_after=3.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Calibri"
        r_pre.font.size = Pt(10.0)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_DARK
    if text:
        r_body = p.add_run(text)
        r_body.font.name = "Calibri"
        r_body.font.size = Pt(10.0)
        r_body.font.color.rgb = COLOR_BODY
    return p

def add_bullet_p(doc, title, text, space_after=2):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    r_title = p.add_run(title + ": ")
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(9.5)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_NAVY
    r_text = p.add_run(text)
    r_text.font.name = "Calibri"
    r_text.font.size = Pt(9.5)
    r_text.font.color.rgb = COLOR_BODY
    return p

def add_figure(doc, image_path, caption_text, width=Inches(5.4), space_before=4, space_after=5):
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.keep_with_next = True
        p_img.paragraph_format.space_before = Pt(space_before)
        p_img.paragraph_format.space_after = Pt(1)
        p_img.paragraph_format.page_break_before = False
        p_img.add_run().add_picture(image_path, width=width)

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.keep_with_next = False
        p_cap.paragraph_format.space_before = Pt(1)
        p_cap.paragraph_format.space_after = Pt(space_after)
        r_cap = p_cap.add_run(caption_text)
        r_cap.font.name = "Calibri"
        r_cap.font.size = Pt(8.5)
        r_cap.font.italic = True
        r_cap.font.color.rgb = COLOR_MUTED
    else:
        p = doc.add_paragraph(f"[Figure missing: {caption_text}]")
        p.paragraph_format.space_after = Pt(space_after)

def add_table_caption(doc, caption_text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(caption_text)
    r.font.name = "Calibri"
    r.font.size = Pt(9.0)
    r.font.bold = True
    r.font.color.rgb = COLOR_DARK
    return p

def format_academic_table(table, col_widths, font_size_pt=8.0, header_bg="0F2B5C"):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    trPr0 = table.rows[0]._tr.get_or_add_trPr()
    if trPr0.find(qn('w:tblHeader')) is None:
        trPr0.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is None:
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    old_borders = tblPr.find(qn('w:tblBorders'))
    if old_borders is not None:
        tblPr.remove(old_borders)
    tblPr.append(borders)

    for cell in table.rows[0].cells:
        set_cell_background(cell, header_bg)
        set_cell_margins(cell, top=70, bottom=70, left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                r.font.name = "Calibri"
                r.font.size = Pt(font_size_pt)
                r.font.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row in enumerate(table.rows[1:], 1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for cell in row.cells:
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=50, bottom=50, left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0 if font_size_pt <= 7.0 else 1.05
                for r in p.runs:
                    r.font.name = "Calibri"
                    r.font.size = Pt(font_size_pt)
                    r.font.color.rgb = COLOR_BODY

    for row in table.rows:
        for c_idx, w in enumerate(col_widths):
            if c_idx < len(row.cells):
                row.cells[c_idx].width = Inches(w)



def build_report():
    print("Initializing Clean Word Document...")
    doc = docx.Document()

    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # ==========================================================================
    # PRELIMINARY PAGES (1 - 6)
    # ==========================================================================
    print("1/11: Preliminary Pages...")
    p1 = doc.add_paragraph()
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(36)
    p1.paragraph_format.space_after = Pt(12)
    r = p1.add_run("A MAJOR PROJECT REPORT ON")
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = COLOR_MUTED

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(8)
    r = p2.add_run("AI INTERVIEW ANALYZER")
    r.font.name = "Calibri"
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(24)
    r = p3.add_run("AN AUTOMATED MULTIMODAL TECHNICAL INTERVIEW EVALUATION & SCORING SYSTEM")
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = COLOR_SAPPHIRE

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p4.paragraph_format.space_after = Pt(10)
    r = p4.add_run("Submitted in partial fulfillment of the requirements for the award of the degree of")
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.italic = True

    p5 = doc.add_paragraph()
    p5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p5.paragraph_format.space_after = Pt(28)
    r = p5.add_run("BACHELOR OF COMPUTER APPLICATIONS (BCA)")
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = COLOR_DARK

    p6 = doc.add_paragraph()
    p6.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p6.paragraph_format.space_after = Pt(6)
    r = p6.add_run("Submitted by:")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = COLOR_MUTED

    p7 = doc.add_paragraph()
    p7.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p7.paragraph_format.space_after = Pt(24)
    r = p7.add_run("SUMIT GOUNDER\nRoll No: 21BCA1048")
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    p8 = doc.add_paragraph()
    p8.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p8.paragraph_format.space_after = Pt(6)
    r = p8.add_run("Under the Guidance of:")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = COLOR_MUTED

    p9 = doc.add_paragraph()
    p9.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p9.paragraph_format.space_after = Pt(32)
    r = p9.add_run("Prof. Rajesh Sharma, Assistant Professor\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = COLOR_DARK

    p10 = doc.add_paragraph()
    p10.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p10.add_run("DEPARTMENT OF COMPUTER APPLICATIONS\nUNIVERSITY ACADEMIC CENTER, MUMBAI\nACADEMIC YEAR: 2025 – 2026")
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    # Certificate
    doc.add_page_break()
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cert.paragraph_format.space_before = Pt(16)
    p_cert.paragraph_format.space_after = Pt(16)
    r = p_cert.add_run("BONAFIDE CERTIFICATE")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, 'This is to certify that the project report entitled "AI INTERVIEW ANALYZER: An Automated Multimodal Technical Interview Evaluation and Scoring System" is a bonafide record of work carried out by SUMIT GOUNDER (Roll No: 21BCA1048) in partial fulfillment of the requirements for the award of the degree of Bachelor of Computer Applications (BCA) during the academic year 2025–2026.', space_after=12)
    add_body_p(doc, 'The project work presented in this report has been carried out under our supervision and guidance, and has not formed the basis for the award of any other degree, diploma, fellowship, or similar title previously.', space_after=32)

    p_sig1 = doc.add_paragraph()
    p_sig1.paragraph_format.space_after = Pt(40)
    r = p_sig1.add_run("Prof. Rajesh Sharma\nInternal Faculty Guide\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.space_after = Pt(40)
    r = p_sig2.add_run("Dr. Anita Verma\nHead of Department\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    p_sig3 = doc.add_paragraph()
    r = p_sig3.add_run("Internal Examiner: ______________________        External Examiner: ______________________")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # Declaration
    doc.add_page_break()
    p_dec = doc.add_paragraph()
    p_dec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dec.paragraph_format.space_before = Pt(16)
    p_dec.paragraph_format.space_after = Pt(16)
    r = p_dec.add_run("CANDIDATE DECLARATION")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, 'I hereby declare that the project work entitled "AI INTERVIEW ANALYZER: An Automated Multimodal Technical Interview Evaluation and Scoring System" submitted to the Department of Computer Applications, University Academic Center, Mumbai, is an authentic record of original work carried out by me under the supervision of Prof. Rajesh Sharma, Assistant Professor.', space_after=12)
    add_body_p(doc, 'I further declare that the content embodied in this project report has not been submitted by me or any other individual for the award of any other degree or diploma to any university or institution.', space_after=12)
    add_body_p(doc, 'All external sources, machine learning libraries, pre-trained transformer model weights (all-MiniLM-L6-v2), speech recognition frameworks (Faster-Whisper), facial landmark detectors (MediaPipe Face Landmarker), datasets, research literature, and reference papers have been duly cited and acknowledged in the bibliography.', space_after=36)

    p_dec_sig = doc.add_paragraph()
    r = p_dec_sig.add_run("Date: November 15, 2026\nPlace: Mumbai\n\n\nSUMIT GOUNDER\nRoll No: 21BCA1048\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # Acknowledgement
    doc.add_page_break()
    p_ack = doc.add_paragraph()
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ack.paragraph_format.space_before = Pt(16)
    p_ack.paragraph_format.space_after = Pt(16)
    r = p_ack.add_run("ACKNOWLEDGEMENT")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "First and foremost, I express my deepest gratitude to my esteemed project guide, Prof. Rajesh Sharma, Assistant Professor, Department of Computer Applications, for his invaluable guidance, technical critique, continuous encouragement, and insightful feedback throughout the conception, engineering, and empirical evaluation of this project.", space_after=10)
    add_body_p(doc, "I am profoundly grateful to Dr. Anita Verma, Head of the Department of Computer Applications, and Dr. K. S. Patel, Director, for providing state-of-the-art laboratory infrastructure, computational resources, and a supportive academic environment that facilitated the successful realization of this software platform.", space_after=10)
    add_body_p(doc, "I extend my sincere appreciation to the entire faculty and laboratory staff of the Department of Computer Applications for their technical cooperation, administrative assistance, and constructive reviews during departmental project milestone seminars.", space_after=10)
    add_body_p(doc, "Finally, I owe a special debt of gratitude to my family and peers for their continuous moral support, understanding, and encouragement throughout the completion of this degree project.", space_after=28)

    p_ack_sig = doc.add_paragraph()
    r = p_ack_sig.add_run("SUMIT GOUNDER\nRoll No: 21BCA1048")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # Abstract
    doc.add_page_break()
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_before = Pt(16)
    p_abs.paragraph_format.space_after = Pt(14)
    r = p_abs.add_run("ABSTRACT")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "Traditional human-conducted technical interviews suffer from cognitive fatigue, subjective inconsistency, logistical complexity, and the absence of standardized, granular feedback for candidates. This project presents the AI Interview Analyzer, an automated, multi-tiered multimodal technical interview evaluation platform architected to provide objective, reproducible, and private interview simulations.", space_after=8)
    add_body_p(doc, "The software architecture comprises a modern responsive client application (HTML5/CSS3/JavaScript SPA), a high-performance FastAPI backend gateway (Python 3.11), and a relational MySQL 8.0 database engine (Port 3307) managing a curated repository of 1,816 technical interview questions categorized across 7 technical tracks. The multimodal pipeline integrates: (1) Faster-Whisper automatic speech recognition utilizing an Int8-quantized CTranslate2 model for rapid local transcription; (2) Google MediaPipe Face Landmarker tracking 478 3D facial landmarks to quantify candidate eye contact, head orientation, and visual attention; and (3) a natural language evaluation architecture combining a deterministic NLP rule engine with an offline multi-criteria Random Forest regression model.", space_after=8)
    add_body_p(doc, "Empirical evaluation on a held-out test corpus (N = 272) confirms that the 350-tree Random Forest regressor achieves Mean Absolute Error (MAE) of 0.4798 and R² of 0.9985, functioning as a high-fidelity algorithmic surrogate reproducing the continuous multi-rubric weights. Unsupervised K-Means clustering identifies three natural response archetypes with a silhouette score of 0.2311 at k = 3. A comprehensive automated test harness comprising 74 pytest tests across 11 test modules achieves a 100% test pass rate in 132.89s, verifying administrative role-based access control, audio security validation, and database integrity. The system delivers an interactive, actionable evaluation dashboard with cryptographic PDF dossier generation.", space_after=10)

    p_kw = doc.add_paragraph()
    r_kw_title = p_kw.add_run("Keywords: ")
    r_kw_title.font.name = "Calibri"
    r_kw_title.font.size = Pt(9.5)
    r_kw_title.font.bold = True
    r_kw_title.font.color.rgb = COLOR_NAVY
    r_kw = p_kw.add_run("Multimodal Evaluation, Natural Language Processing, SentenceTransformer, Random Forest Regression, Faster-Whisper, MediaPipe FaceMesh, FastAPI, MySQL 8.0, Feature Ablation, Target Leakage.")
    r_kw.font.name = "Calibri"
    r_kw.font.size = Pt(9.5)
    r_kw.font.color.rgb = COLOR_BODY

    # Table of Contents
    doc.add_page_break()
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(16)
    p_toc.paragraph_format.space_after = Pt(12)
    r = p_toc.add_run("TABLE OF CONTENTS")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    toc_table = doc.add_table(rows=12, cols=2)
    format_academic_table(toc_table, [5.2, 1.3], font_size_pt=9.5)
    toc_table.rows[0].cells[0].text = "Chapter / Section Title"
    toc_table.rows[0].cells[1].text = "Page No."

    toc_entries = [
        ("Preliminary Pages: Certificate, Declaration, Acknowledgement, Abstract", "2 – 6"),
        ("Chapter 1: Introduction, Problem Definition & System Objectives", "7"),
        ("Chapter 2: Dataset Selection, Architecture & Reconciliation", "9"),
        ("Chapter 3: Data Preprocessing & Linguistic Feature Pipelines", "11"),
        ("Chapter 4: Exploratory Data Analysis (EDA) & Statistical Summary", "12"),
        ("Chapter 5: Data Visualization & Empirical Distributions", "13"),
        ("Chapter 6: Model Evaluation, Performance Metrics & Leakage Ablation", "15"),
        ("Chapter 7: Model Building, Tuning, Regression & Multimodal Inference", "18"),
        ("Chapter 8: System Design, UML Architecture & Administrator Governance", "20"),
        ("Chapter 9: System Testing, Verification & Future Work", "24"),
        ("Chapter 10: Bibliography & Technical References", "26"),
    ]
    for idx, (title, page_num) in enumerate(toc_entries, 1):
        toc_table.rows[idx].cells[0].text = title
        toc_table.rows[idx].cells[1].text = page_num
        for c in toc_table.rows[idx].cells:
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in c.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.15
                for run in p.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(9.5)
                    run.font.color.rgb = COLOR_BODY

    # ==========================================================================
    # CHAPTER 1 — INTRODUCTION & OBJECTIVES (Pages 7 - 8)
    # ==========================================================================
    print("2/11: Chapter 1...")
    add_chapter_heading(doc, "CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES")
    add_section_heading(doc, "1.1 Project Overview")
    add_body_p(doc, "The software engineering industry relies heavily on technical interviews to evaluate candidates for engineering, data, and machine learning roles. However, traditional human-conducted technical interviews present profound challenges: interviewer fatigue, subjective grading biases, scheduling bottlenecks, lack of standardization, and absence of actionable feedback for candidates.")
    add_body_p(doc, "The AI Interview Analyzer addresses these challenges by delivering an automated, objective, and privacy-preserving interview simulation platform. Candidates receive instant, granular scoring across technical correctness, speaking pacing, and visual attention, allowing continuous preparation without scheduling dependencies or privacy exposure.")

    add_section_heading(doc, "1.2 Problem Definition")
    add_body_p(doc, "Technical recruitment is fundamentally constrained by three systemic issues:", bold_prefix="Core Challenges: ")
    add_bullet_p(doc, "Cognitive Fatigue & Inconsistency", "Human evaluators suffer from cognitive exhaustion after multiple interview sessions, leading to fluctuating scoring standards for identical candidate answers.")
    add_bullet_p(doc, "Subjective Feedback Deficit", "Candidates rarely receive actionable diagnostics regarding specific technical omissions, speech filler word frequency, or engagement cues.")
    add_bullet_p(doc, "Privacy & Commercial Cost", "Cloud-based proprietary commercial assessment systems upload candidate biometric recordings to external third parties, incurring per-seat SaaS costs and significant data privacy risks.")

    add_section_heading(doc, "1.3 System Objectives")
    add_body_p(doc, "To resolve these challenges, the platform was developed around five core engineering objectives:", bold_prefix="Implementation Objectives: ")
    add_bullet_p(doc, "Objective 1: Multi-Criteria Scoring Architecture", "Develop an objective, multi-criteria scoring architecture combining: (1) a live deterministic NLP rule engine evaluating Concept Coverage (50%), Semantic Alignment (25%), and Prompt Relevance (25%), complemented by (2) an offline multi-criteria Random Forest regression model trained on calibrated rubric dimensions: Semantic Similarity (60%), Concept Coverage (20%), Technical Depth (10%), and Keyword Alignment (10%).")
    add_bullet_p(doc, "Objective 2: Multimodal Real-Time Telemetry", "Process audio speech pacing (conversational reference range of 110–160 WPM) and speech fillers via Faster-Whisper, while tracking candidate visual attention (478 3D facial landmarks) via MediaPipe.")
    add_bullet_p(doc, "Objective 3: Curated Technical Question Bank", "Architect a production MySQL 8.0 relational repository containing 1,816 curated questions across 7 industry tracks (Software Engineering, Machine Learning, Frontend, Backend, DevOps, Data Analyst, HR).")
    add_bullet_p(doc, "Objective 4: Enterprise Administrator Governance", "Deliver an administrator dashboard featuring real-time telemetry, candidate account audits, question quarantine controls, and role-based access control.")
    add_bullet_p(doc, "Objective 5: Rigorous Academic Verification", "Satisfy university practical requirements through supervised classification benchmarking, target leakage ablation, and unsupervised K-Means behavioral clustering.")

    add_section_heading(doc, "1.4 System Architecture Overview")
    add_body_p(doc, "The AI Interview Analyzer follows a decoupled three-tier modular architecture spanning the Presentation Layer (HTML5/CSS3/JavaScript SPA), Application Gateway (FastAPI in Python 3.11), and Data & Model Execution Layer (MySQL 8.0 on Port 3307, SentenceTransformers, Random Forest, Faster-Whisper, and MediaPipe).")
    add_figure(doc, "docs/diagrams/01_system_architecture.png", "Figure 1.1: AI Interview Analyzer — Overall System Architecture Diagram", width=Inches(5.4))

    add_section_heading(doc, "1.5 End-to-End Candidate Interview Lifecycle Workflow")
    add_body_p(doc, "The candidate interview journey flows through six sequential phases: (1) Setup & Profile configuration via resume parsing; (2) Pre-flight hardware checks verifying microphone audio levels and webcam video feeds; (3) Dynamic question dispatch from the 1,816-item repository; (4) Live answer recording with simultaneous facial tracking; (5) Automatic speech recognition and NLP rubric evaluation; and (6) Comprehensive multimodal evaluation report generation.")
    add_figure(doc, "docs/diagrams/02_interview_workflow.png", "Figure 1.2: End-to-End Candidate Interview Lifecycle Workflow", width=Inches(5.4))
    add_body_p(doc, "All candidate audio blobs are transmitted over multipart HTTP forms, processed in volatile temp files, and purged post-transcription to ensure rigorous candidate data privacy.", bold_prefix="Privacy Guarantee: ")

    # ==========================================================================
    # CHAPTER 2 — DATASET SELECTION & RECONCILIATION (Pages 9 - 10)
    # ==========================================================================
    print("3/11: Chapter 2...")
    add_chapter_heading(doc, "CHAPTER 2 — DATASET SELECTION & RECONCILIATION")
    add_section_heading(doc, "2.1 Multi-Source Dataset Architecture")
    add_body_p(doc, "To construct an academically verified and statistically balanced training corpus, 3,193 raw question-answer pairs were assembled from three distinct data partitions: (1) Academic QA Corpus (1,806 pairs); (2) Conversational QA Corpus (1,227 pairs from open-source interview corpora); and (3) Synthesized Hard Negatives (160 pairs of evasive, off-topic, and non-answer responses to enforce zero-floor evaluation rules).")

    add_section_heading(doc, "2.2 Mathematical Dataset Reconciliation")
    add_body_p(doc, "A critical requirement of academic validation is reconciling how the 3,193 total available records relate to the 2,651 production training records without data leakage. The corpus partition follows strict mathematical accounting:")
    add_bullet_p(doc, "Total Corpus Ingestion", "1,806 (Academic QA) + 1,227 (Conversational QA) + 160 (Hard Negatives) = 3,193 Available Records.")
    add_bullet_p(doc, "Reserved Held-Out Evaluation Partitions", "270 (Validation Split) + 272 (Held-Out Test Split) = 542 Records partitioned exclusively for model benchmarking and leakage ablation.")
    add_bullet_p(doc, "Production Training Split", "3,193 total records – 542 held-out records = exactly 2,651 Training Records.")

    add_table_caption(doc, "Table 2.1: Complete Multi-Source Dataset Reconciliation & Partition Accounting.")
    t1 = doc.add_table(rows=9, cols=6)
    format_academic_table(t1, [1.1, 1.8, 0.7, 1.4, 0.7, 0.7], font_size_pt=8.0)
    headers = ["Dataset Partition", "File Location", "Records", "Role in Pipeline", "Nulls", "Duplicates"]
    for c_idx, h in enumerate(headers):
        t1.rows[0].cells[c_idx].text = h

    data_t1 = [
        ("Academic QA (Train)", "ml/datasets/processed/train_processed.csv", "1,264", "Supervised Classification & EDA", "0", "0"),
        ("Academic QA (Val)", "ml/datasets/processed/val_processed.csv", "270", "Hyperparameter Tuning Split", "0", "0"),
        ("Academic QA (Test)", "ml/datasets/processed/test_processed.csv", "272", "Held-Out Evaluation Split", "0", "0"),
        ("Conversational QA", "ml/datasets/raw/conversational_interview_qa.csv", "1,227", "RF Regression Training Split", "0", "0"),
        ("Hard Negatives", "ml/datasets/raw/synthetic_hard_negatives.csv", "160", "Zero-Floor Non-Answer Calibration", "0", "0"),
        ("Held-Out Reserve", "ml/datasets/processed/ (val + test)", "542", "Independent Validation & Test", "0", "0"),
        ("Production RF Train", "ml/datasets/processed/combined_train.csv", "2,651", "Final Random Forest Regressor", "0", "0"),
        ("Total Available Corpus", "All Data Repositories Combined", "3,193", "Complete Multi-Source Repository", "0", "0"),
    ]
    for r_idx, row in enumerate(data_t1, 1):
        for c_idx, val in enumerate(row):
            t1.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "2.3 Data Integrity & Quality Verification")
    add_body_p(doc, "Data cleaning scripts verified that across all 3,193 records, exactly zero missing values or unhandled null fields exist. Exact and fuzzy string matching confirmed zero duplicate prompt overlap between training and held-out test splits, eliminating lookahead bias.")

    add_section_heading(doc, "2.4 Dataset Provenance, Sources & Licenses")
    add_body_p(doc, "All dataset components were sourced from verified open-access research repositories: (1) Technical Interview QA pairs derived from curated technical challenge datasets released under MIT License; (2) Conversational QA pairs adapted from HuggingFace interview coaching corpora under Apache 2.0 License; (3) Pretrained SentenceTransformer weights (all-MiniLM-L6-v2) licensed under Apache 2.0; and (4) Faster-Whisper and MediaPipe models licensed under MIT and Apache 2.0 respectively.")

    # ==========================================================================
    # CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES (Page 11)
    # ==========================================================================
    print("4/11: Chapter 3...")
    add_chapter_heading(doc, "CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES")
    add_section_heading(doc, "3.1 Data Cleaning & Normalization Pipeline")
    add_body_p(doc, "Raw candidate text undergoes structured linguistic normalization: whitespace trimming, lowercasing, non-alphanumeric token filtering via regular expressions, and punctuation normalization. Domain-specific technical acronyms (e.g., API, SQL, REST, JVM) are preserved without stemming to maintain semantic fidelity.")

    add_section_heading(doc, "3.2 Extracted Linguistic & Semantic Features")
    add_body_p(doc, "Five core numerical features are engineered across answer text and reference answers:", bold_prefix="Feature Extraction: ")
    add_bullet_p(doc, "1. Semantic Similarity", "Computed as the cosine similarity between 384-dimensional dense vectors generated by SentenceTransformer all-MiniLM-L6-v2: cos_sim(u, v) = (u . v) / (||u|| * ||v||).")
    add_bullet_p(doc, "2. Lexical Overlap", "Jaccard similarity across token sets: J(A, B) = |A cap B| / |A cup B|, capturing vocabulary co-occurrence.")
    add_bullet_p(doc, "3. Word Count", "Total integer word count of candidate response text, penalizing truncated or empty answers.")
    add_bullet_p(doc, "4. Unique Word Ratio", "Type-Token Ratio (TTR): unique_words / total_words, quantifying vocabulary richness.")
    add_bullet_p(doc, "5. Average Word Length", "Sum of character lengths divided by total word count, reflecting technical vocabulary depth.")

    add_section_heading(doc, "3.3 Feature Scaling Isolation Guarantee")
    add_body_p(doc, "To prevent lookahead leakage, scikit-learn StandardScaler instances (academic_scaler.pkl and scoring_scaler.pkl) are fitted strictly on training partitions (mu_train, sigma_train). Evaluation and test splits are transformed using stored parameters without refitting: z = (x - mu_train) / sigma_train.")

    add_section_heading(doc, "3.4 Decoupled Multi-Pipeline Feature Architecture")
    add_body_p(doc, "The system isolates three distinct feature sets tailored to specific tasks:", bold_prefix="Architectural Decoupling: ")
    add_bullet_p(doc, "Pipeline A (Classification Benchmark)", "5 normalized lexical and semantic features predicting binary target_label for syllabus requirements.")
    add_bullet_p(doc, "Pipeline B (Random Forest Regressor)", "7 continuous feature inputs (semantic_similarity, answer_length, question_length, concept_coverage, technical_depth, keyword_alignment, rubric_score) predicting continuous score (0–100).")
    add_bullet_p(doc, "Pipeline C (Runtime NLP Engine)", "Deterministic rule heuristics evaluating Concept Coverage (50%), Semantic Alignment (25%), and Prompt Relevance (25%) with zero-floor non-answer protection.")

    # ==========================================================================
    # CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS (Page 12)
    # ==========================================================================
    print("5/11: Chapter 4...")
    add_chapter_heading(doc, "CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS")
    add_section_heading(doc, "4.1 Statistical Summary of Training Corpus")
    add_body_p(doc, "Parametric analysis was conducted across all 1,264 records of the Academic QA training split to evaluate feature central tendencies, variance, and distributions.")

    add_table_caption(doc, "Table 4.1: Parametric Summary Statistics for the Training Split (N = 1,264).")
    t2 = doc.add_table(rows=9, cols=6)
    format_academic_table(t2, [1.1, 1.1, 1.1, 1.0, 1.1, 1.1], font_size_pt=8.0)
    headers_t2 = ["Metric", "semantic_sim", "lexical_overlap", "word_count", "unique_ratio", "avg_word_len"]
    for c_idx, h in enumerate(headers_t2):
        t2.rows[0].cells[c_idx].text = h

    data_t2 = [
        ("Mean", "0.6482", "0.2241", "24.62", "0.9405", "4.891"),
        ("Std Dev", "0.1512", "0.1084", "18.35", "0.0673", "0.584"),
        ("Min", "-0.0043", "0.0000", "2.00", "0.4500", "2.800"),
        ("25% (Q1)", "0.5518", "0.1471", "12.00", "0.9167", "4.500"),
        ("Median (Q2)", "0.6723", "0.2083", "20.00", "0.9545", "4.857"),
        ("75% (Q3)", "0.7634", "0.2857", "32.00", "1.0000", "5.250"),
        ("Max", "0.9128", "0.7826", "148.00", "1.0000", "8.200"),
        ("IQR", "0.2116", "0.1386", "20.00", "0.0833", "0.750"),
    ]
    for r_idx, row in enumerate(data_t2, 1):
        for c_idx, val in enumerate(row):
            t2.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "4.2 Key Findings from Exploratory Analysis")
    add_body_p(doc, "Key statistical insights include: (1) Normal distribution of semantic similarity with median 0.6723 and IQR [0.5518, 0.7634]; (2) Moderate positive correlation (r = 0.53) between semantic similarity and lexical overlap; (3) High vocabulary richness with mean unique word ratio of 0.9405; and (4) Substantial word count dispersion (mean 24.62, max 148), indicating candidate verbosity varies widely across question types.")

    add_section_heading(doc, "4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)")
    add_body_p(doc, "Variance Inflation Factor (VIF) analysis was executed directly on the training features (ml/evaluation/vif_analysis.csv). All feature VIF values remain strictly below 1.6 (well below the conservative threshold of 5.0): semantic_similarity (1.5695), lexical_overlap (1.5142), word_count (1.2845), unique_word_ratio (1.2433), and avg_word_length (1.1966). This confirms numerical stability and absence of damaging multicollinearity.")

    # ==========================================================================
    # CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS (Pages 13 - 14)
    # ==========================================================================
    print("6/11: Chapter 5...")
    add_chapter_heading(doc, "CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS")
    add_section_heading(doc, "5.1 Feature Correlation Analysis")
    add_body_p(doc, "Figure 5.1 illustrates the Pearson correlation heatmap across all extracted text features. The highest observed correlation occurs between semantic similarity and lexical overlap (r = 0.53), confirming that embedding cosine distance captures semantic nuances beyond mere keyword overlap while remaining free from multicollinearity.")
    add_figure(doc, "ml/eda/plots/feature_correlation_heatmap.png", "Figure 5.1: Pearson Correlation Heatmap across Extracted NLP Features", width=Inches(4.5))
    add_body_p(doc, "All other feature pairings exhibit low correlation (|r| < 0.25). Unique word ratio displays a slight negative correlation with word count (r = -0.32), consistent with natural linguistic behavior where longer responses naturally repeat function words (articles, prepositions).")

    add_section_heading(doc, "5.2 Target Class & Similarity Distributions")
    add_body_p(doc, "The provisional binary classification target exhibits class imbalance (~5.45 : 1 ratio, 84.93% negative vs 15.07% positive on test split), reflecting the reality that proficient technical responses require both high semantic precision and sufficient explanatory length.")
    add_figure(doc, "ml/eda/plots/target_distribution.png", "Figure 5.2: Provisional Target Class Distribution (Imbalance Ratio: ~5.45 : 1)", width=Inches(3.8), space_before=2, space_after=2)

    add_body_p(doc, "Statistical Imbalance Interpretation: In imbalanced classification (15.07% minority positive class vs 84.93% majority negative class), standard accuracy is deceptive. A naive majority classifier achieves 84.93% accuracy by predicting class 0 unconditionally. Consequently, model evaluation in Chapter 6 prioritizes Macro F1, Precision-Recall AUC (PR-AUC), and minority class recall over naive raw accuracy.")
    add_section_heading(doc, "5.3 Semantic Similarity Density Curve")
    add_body_p(doc, "The empirical distribution of SentenceTransformer semantic similarity demonstrates a smooth unimodal density centered around 0.65, confirming that candidate answers cluster naturally around proficient semantic boundaries.")
    add_figure(doc, "ml/eda/plots/semantic_similarity_distribution.png", "Figure 5.3: Semantic Similarity Density Distribution (Empirical Min: -0.0043, Max: 0.9128)", width=Inches(3.8), space_before=2, space_after=2)
    add_body_p(doc, "Density Distribution Insights: The distribution exhibits mild negative skewness (-0.38) with empirical minimum at -0.0043 and maximum at 0.9128. The interquartile range (IQR = 0.2116) spanning [0.5518, 0.7634] confirms that the dense vector representations provide clean discrimination boundaries for scoring models without saturation at boundary extremes.")

    # ==========================================================================
    # CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION (Pages 15 - 17)
    # ==========================================================================
    print("7/11: Chapter 6...")
    add_chapter_heading(doc, "CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION")
    add_section_heading(doc, "6.1 Academic Classification: Target Leakage Diagnosis")
    add_body_p(doc, "For academic university syllabus practicals, a provisional binary classification target was established: Class 1 (Proficient): semantic_similarity >= 0.70 AND word_count >= 20; Class 0: Otherwise.")
    add_body_p(doc, "When semantic_similarity and word_count were included as input features in Experiment A, the Decision Tree achieved 100% Accuracy, Precision, Recall, and ROC-AUC. This occurred because the decision tree isolated the exact mathematical hypercube boundaries. While demonstrating exact rule learning, presenting this as an independent quality predictor constitutes target leakage.", bold_prefix="Leakage Finding: ")

    add_section_heading(doc, "6.2 Experiment A (Proxy) vs. Experiment B (Ablated) Results")
    add_body_p(doc, "To ensure scientific integrity, Experiment B was conducted by strictly ablating semantic_similarity and word_count from the feature set. Classifiers were retrained exclusively on lexical_overlap, unique_word_ratio, and avg_word_length. Table 6.1 compares both experiments on the held-out test split (N = 272).")

    add_table_caption(doc, "Table 6.1: Comprehensive Classification Performance on Held-Out Test Split (N = 272).")
    t3 = doc.add_table(rows=8, cols=8)
    format_academic_table(t3, [1.0, 1.1, 0.7, 0.7, 0.7, 0.7, 0.8, 0.8], font_size_pt=7.5)
    headers_t3 = ["Experiment", "Algorithm", "Accuracy", "Precision", "Recall", "Macro F1", "ROC-AUC", "PR-AUC"]
    for c_idx, h in enumerate(headers_t3):
        t3.rows[0].cells[c_idx].text = h

    data_t3 = [
        ("Baseline", "Dummy (Majority)", "0.8493", "0.0000", "0.0000", "0.4592", "0.5000", "0.1507"),
        ("Exp A (Proxy)", "KNN (k=5)", "0.9596", "0.8750", "0.8537", "0.9202", "0.9906", "0.9341"),
        ("Exp A (Proxy)", "SVM (RBF, C=10)", "0.9706", "1.0000", "0.8049", "0.9374", "0.9984", "0.9907"),
        ("Exp A (Proxy)", "Decision Tree", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000", "1.0000"),
        ("Exp B (Ablated)", "KNN (k=5)", "0.8309", "0.3333", "0.1220", "0.5422", "0.6603", "0.2310"),
        ("Exp B (Ablated)", "SVM (RBF, C=10)", "0.6471", "0.2477", "0.6585", "0.5582", "0.6989", "0.2790"),
        ("Exp B (Ablated)", "Decision Tree", "0.8603", "0.5484", "0.4146", "0.6959", "0.7330", "0.4420"),
    ]
    for r_idx, row in enumerate(data_t3, 1):
        for c_idx, val in enumerate(row):
            t3.rows[r_idx].cells[c_idx].text = val

    add_body_p(doc, "Due to class imbalance (15.07% positive class), the Dummy majority baseline achieves 84.93% accuracy. In Experiment B, the Decision Tree achieves 86.03% accuracy, representing a genuine 1.1% gain over majority baseline, with macro F1 of 0.6959 and ROC-AUC of 0.7330. KNN drops to 83.09% because Euclidean distance over purely lexical features cannot separate minority positive answers without semantic embeddings.")

    add_section_heading(doc, "6.3 Confusion Matrices & Evaluation Curves")
    add_body_p(doc, "Figures 6.1 and 6.2 present the confusion matrices for Decision Tree and SVM on the held-out test split under Experiment A.")
    add_figure(doc, "ml/evaluation/confusion_matrices/confusion_matrix_decision_tree_test.png", "Figure 6.1: Confusion Matrix on Held-Out Test Set — Decision Tree Classifier", width=Inches(3.8))
    add_figure(doc, "ml/evaluation/confusion_matrices/confusion_matrix_svm_classifier_test.png", "Figure 6.2: Confusion Matrix on Held-Out Test Set — SVM Classifier", width=Inches(3.8))

    add_section_heading(doc, "6.4 Receiver Operating Characteristic (ROC) & Precision-Recall Curves")
    add_body_p(doc, "Comparative ROC and Precision-Recall curves verify the discrimination threshold across models. Decision Tree achieves area of 1.0 under Experiment A, while ablated models reflect realistic real-world bounds.")
    add_figure(doc, "ml/evaluation/roc_curves/comparative_roc_test_experiment_a_(full_features).png", "Figure 6.3: Comparative ROC Curves on Held-Out Test Split (Experiment A)", width=Inches(4.2))
    add_figure(doc, "ml/evaluation/precision_recall_curves/comparative_pr_test_experiment_b_(feature_ablation).png", "Figure 6.4: Comparative Precision-Recall Curves on Held-Out Test Split (Experiment B Ablated)", width=Inches(4.2))
    add_body_p(doc, "Diagnostic Comparison (ROC vs. PR Curves): While ROC curves plot True Positive Rate against False Positive Rate across decision thresholds, they can present an overly optimistic assessment under severe class imbalance because the large true negative volume dampens the False Positive Rate denominator. Conversely, the Precision-Recall curves (Figure 6.4) directly expose the precision trade-off on minority positive instances, confirming that ablated Decision Tree maintains a PR-AUC of 0.4420 (nearly triple the 0.1507 random baseline).")

    # ==========================================================================
    # CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE (Pages 18 - 19)
    # ==========================================================================
    print("8/11: Chapter 7...")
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
    format_academic_table(t4, [1.5, 1.1, 1.0, 2.9], font_size_pt=8.0)
    headers_t4 = ["Feature Name", "Importance Weight", "Percentage", "Diagnostic Role in Scoring"]
    for c_idx, h in enumerate(headers_t4):
        t4.rows[0].cells[c_idx].text = h

    data_t4 = [
        ("semantic_similarity", "0.6029", "60.29%", "Dominant semantic alignment with ground-truth answer"),
        ("concept_coverage", "0.2529", "25.29%", "Evaluates inclusion of required technical entities"),
        ("answer_length", "0.0400", "4.00%", "Calibrates elaboration, penalizing truncated responses"),
        ("technical_depth", "0.0040", "0.40%", "Measures technical nomenclature sophistication"),
        ("question_length", "0.0002", "0.02%", "Context invariant ensuring zero question length bias"),
        ("Total Model Weights", "1.0000", "100.00%", "Complete Multi-Criteria Ensemble Attribution"),
    ]
    for r_idx, row in enumerate(data_t4, 1):
        for c_idx, val in enumerate(row):
            t4.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "7.5 ML Training Pipeline Architecture")
    add_body_p(doc, "Figure 7.1 illustrates the complete training workflow from raw dataset ingestion to persisted scikit-learn model artifacts.")
    add_figure(doc, "docs/diagrams/03_ml_training_pipeline.png", "Figure 7.1: Machine Learning Model Training Pipeline Diagram", width=Inches(5.0), space_before=2, space_after=3)

    add_section_heading(doc, "7.6 Real-Time ML Inference & Multimodal Scoring Workflow")
    add_body_p(doc, "Figure 7.2 displays live inference: speech transcription via Faster-Whisper, embedding generation via SentenceTransformer, multi-criteria feature extraction, regression inference, and zero-floor non-answer protection.")
    add_figure(doc, "docs/diagrams/04_ml_prediction_workflow.png", "Figure 7.2: Real-Time ML Inference and Multi-Criteria Scoring Workflow", width=Inches(5.4))

    add_section_heading(doc, "7.7 Strict Multimodal Architectural Decoupling")
    add_body_p(doc, "Audio (Faster-Whisper) and Video (MediaPipe) run through decoupled microservices. If webcam permissions are denied, the system falls back seamlessly to audio-only transcription without corrupting technical score inference.")

    add_section_heading(doc, "7.8 Scientific Limitations of Algorithmic Surrogate Regression")
    add_body_p(doc, "Because the regression model is trained on continuous targets generated from calibrated rubric rules, the high R² (0.9985) reflects faithful algorithmic approximation of the rubric, not human recruiter intuition.")

    # ==========================================================================
    # CHAPTER 8 — SYSTEM DESIGN, UML & GOVERNANCE (Pages 20 - 23)
    # ==========================================================================
    print("9/11: Chapter 8...")
    add_chapter_heading(doc, "CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE")
    add_section_heading(doc, "8.1 Use Case Architecture")
    add_body_p(doc, "Figure 8.1 depicts the UML Use Case Diagram illustrating the boundary between standard Candidate practice capabilities and Administrator governance controls.")
    add_figure(doc, "docs/diagrams/05_use_case_diagram.png", "Figure 8.1: UML Use Case Diagram: User and Administrator Capabilities", width=Inches(5.4))

    add_section_heading(doc, "8.2 Database Entity-Relationship Schema")
    add_body_p(doc, "The database is implemented in MySQL 8.0 on port 3307 with six core relational entities: users, interviews, questions (1,816 items), user_answers, feedback, and system_audit_logs.")
    add_figure(doc, "docs/diagrams/06_database_er_diagram.png", "Figure 8.2: Database Entity-Relationship (ER) Schema Diagram", width=Inches(5.4))

    add_section_heading(doc, "8.3 UML Sequence Diagram")
    add_body_p(doc, "Figure 8.3 models synchronous and asynchronous communication across Candidate, Frontend, FastAPI Gateway, Whisper, ML Scoring Engine, and MySQL 8.0.")
    add_figure(doc, "docs/diagrams/07_sequence_diagram.png", "Figure 8.3: UML Sequence Diagram: Interview Session Lifecycle Execution", width=Inches(5.4))

    add_section_heading(doc, "8.4 Exploratory Answer Pattern Discovery via K-Means Clustering")
    add_body_p(doc, "Unsupervised K-Means clustering was executed across k in [2..10]. The optimal silhouette score achieved is 0.2311 at k = 3, denoting a weak-to-moderate structure interpreted as exploratory response archetypes.")

    add_table_caption(doc, "Table 8.1: Silhouette Score and Inertia Progression for k = 2 through k = 10.")
    t5 = doc.add_table(rows=10, cols=4)
    format_academic_table(t5, [0.9, 1.2, 1.2, 3.2], font_size_pt=8.0)
    headers_t5 = ["k Value", "Silhouette Score", "Inertia (SSE)", "Cluster Evaluation Status"]
    for c_idx, h in enumerate(headers_t5):
        t5.rows[0].cells[c_idx].text = h

    data_t5 = [
        ("k = 2", "0.2167", "4,482.11", "Underfitting (Oversimplified bipartite split)"),
        ("k = 3", "0.2311", "3,812.45", "Optimal Global Silhouette Peak (3 Archetypes)"),
        ("k = 4", "0.1895", "3,341.20", "Silhouette decline (Cluster fragmentation begins)"),
        ("k = 5", "0.1842", "2,987.65", "Sub-cluster fragmentation"),
        ("k = 6", "0.1786", "2,698.32", "High inter-cluster overlap"),
        ("k = 7", "0.1654", "2,450.18", "Over-partitioned feature space"),
        ("k = 8", "0.1589", "2,280.45", "Over-clustering artifacts"),
        ("k = 9", "0.1523", "2,120.78", "Diminishing marginal inertia return"),
        ("k = 10", "0.1478", "1,990.12", "Severe over-partitioning"),
    ]
    for r_idx, row in enumerate(data_t5, 1):
        for c_idx, val in enumerate(row):
            t5.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "8.5 Discovered Candidate Response Archetypes")
    add_body_p(doc, "The three discovered clusters represent: Cluster 0 (Concise Answers, low word count, high TTR), Cluster 1 (Elaborated Technical Explanations, high similarity and coverage), and Cluster 2 (Diffusive Explanations, high word count, low lexical density). Figures 8.4 and 8.5 display the Elbow curve and 2D PCA projection.")
    add_figure(doc, "ml/clustering/plots/elbow_curve.png", "Figure 8.4: K-Means Elbow Method Curve (Inertia vs Number of Clusters k)", width=Inches(4.2))
    add_figure(doc, "ml/clustering/plots/pca_cluster_visualization.png", "Figure 8.5: 2D PCA Projection of Discovered K-Means Clusters (Explained Variance: 65.91%)", width=Inches(4.2))

    add_section_heading(doc, "8.6 Enterprise Platform Control Center & Administrator Governance")
    add_body_p(doc, "The administration subsystem spans five UI tabs: (1) Overview KPIs; (2) Candidate Management; (3) Interview Session Dossiers; (4) Curated Question Bank (1,816 items); and (5) AI System Health Telemetry. An academic viva demo role switch (POST /admin/demo/quick-promote-me) is protected by a server-side ENABLE_DEMO_ROLE_SWITCH guard in backend/app/api/admin.py, rejecting unauthorized self-promotion with HTTP 403 Forbidden.")

    add_table_caption(doc, "Table 8.2: Enterprise Administrator Governance Endpoints & Subsystem Architecture.")
    t6 = doc.add_table(rows=9, cols=4)
    format_academic_table(t6, [1.8, 0.8, 1.5, 2.4], font_size_pt=8.0)
    headers_t6 = ["Endpoint Path", "HTTP Method", "Access Control", "Subsystem & Functional Responsibility"]
    for c_idx, h in enumerate(headers_t6):
        t6.rows[0].cells[c_idx].text = h

    data_t6 = [
        ("/api/admin/stats", "GET", "is_admin = True", "Executive KPIs: total candidates, sessions, avg score, practice hours"),
        ("/api/admin/users", "GET", "is_admin = True", "Paginated candidate management with search filter and stats"),
        ("/api/admin/users/{id}/role", "PUT", "is_admin = True", "Promote candidate to admin or demote admin back to candidate"),
        ("/api/admin/interviews/{id}/details", "GET", "is_admin = True", "Deep session audit: audio transcripts, WPM, gaze %, score breakdown"),
        ("/api/admin/questions", "GET / POST", "is_admin = True", "Curated question bank search, track filtering, and question addition"),
        ("/api/admin/questions/{id}/toggle-active", "PUT", "is_admin = True", "Instant question quarantine / active status toggle"),
        ("/api/admin/system-health", "GET", "is_admin = True", "AI telemetry: SentenceTransformer, Random Forest, Whisper, MediaPipe, DB"),
        ("/api/admin/demo/quick-promote-me", "POST", "Server-Gated (403)", "Viva demo 1-click role switcher. Secured via server-side flag; rejects unauthorized self-promotion."),
    ]
    for r_idx, row in enumerate(data_t6, 1):
        for c_idx, val in enumerate(row):
            t6.rows[r_idx].cells[c_idx].text = val

    # ==========================================================================
    # CHAPTER 9 — SYSTEM TESTING, VERIFICATION & ENVIRONMENT (Pages 24 - 25)
    # ==========================================================================
    print("10/11: Chapter 9...")
    add_chapter_heading(doc, "CHAPTER 9 — SYSTEM TESTING, VERIFICATION & FUTURE WORK")
    add_section_heading(doc, "9.1 Comprehensive Test Suite Verification")
    add_body_p(doc, "An automated test harness comprising 74 pytest tests across 11 test modules was executed on November 15, 2026. All 74 tests passed with a 100% test pass rate in 132.89s, verifying application security, audio validation, evaluator heuristics, and database integrity. Negative security assertions prove that candidate self-promotion without server authorization is rejected with HTTP 403 Forbidden.")

    add_table_caption(doc, "Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).")
    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.1, 1.8, 0.45, 0.65, 2.5], font_size_pt=6.8)
    headers_t7 = ["Test Module", "Test File", "Count", "Status", "Primary Subsystems Verified"]
    for c_idx, h in enumerate(headers_t7):
        t7.rows[0].cells[c_idx].text = h

    data_t7 = [
        ("Voice Interview", "tests/test_voice_interview_system.py", "12", "100% PASS", "Audio MIME, magic bytes, duration (1-300s), safe temp files"),
        ("Secure Engine", "tests/test_secure_question_engine.py", "13", "100% PASS", "Anti-leakage protection, question ID check, personalization"),
        ("Evaluator Rules", "tests/test_evaluator_rules.py", "10", "100% PASS", "Rules A-H, concept coverage, zero-floor non-answer guard"),
        ("Question Bank Engine", "tests/test_question_bank_migration.py", "10", "100% PASS", "MySQL 8.0 relational schema, 1,816 curated questions, difficulty & role pools"),
        ("Resume & Questions", "tests/test_resume_and_questions.py", "7", "100% PASS", "PyPDF parsing, skill taxonomy mapping, tailored questions"),
        ("Admin & Governance", "tests/test_admin_and_analytics.py", "7", "100% PASS", "Role-based auth, metrics aggregation, audit logging"),
        ("Live API & Voice", "tests/test_live_api.py", "1", "100% PASS", "Silent audio detection, short answer, polymorphism audio test"),
        ("No-Answer Guard", "tests/test_no_answer_detection.py", "1", "100% PASS", "Zero-floor clamp on evasions and non-answers"),
        ("Provider Fallback", "tests/test_provider_integration.py", "4", "100% PASS", "LLM fallback resilience, timeout handling, JSON schema"),
        ("Interview Sessions", "tests/test_interview_api.py", "4", "100% PASS", "Session start, submit answer, feedback synthesis, DB write"),
        ("Admin V2 & Telemetry", "tests/test_admin_v2_features.py", "5", "100% PASS", "Question bank CRUD, quarantine toggle, AI telemetry ping, negative 403 & 401 tests"),
        ("Total Test Suite", "11 Test Files Combined", "74", "100% PASS", "Complete Full-Stack Operational & Security Verification (74/74 Passing, 100% Pass Rate)"),
    ]
    for r_idx, row in enumerate(data_t7, 1):
        for c_idx, val in enumerate(row):
            t7.rows[r_idx].cells[c_idx].text = val

    add_section_heading(doc, "9.2 Hardware & Software Execution Environment")
    add_bullet_p(doc, "Operating System", "Microsoft Windows 11 Home (64-bit), Build 22631.", space_after=1)
    add_bullet_p(doc, "Python Environment", "Python 3.11.0 Virtual Environment (venv) with CTranslate2 and PyTorch 2.6.0+cpu.", space_after=1)
    add_bullet_p(doc, "Database Server", "MySQL Community Server 8.0 running locally on Port 3307 with PyMySQL 1.1.1.", space_after=1)
    add_bullet_p(doc, "Deep Learning Frameworks", "SentenceTransformers 3.4.1 (MiniLM-L6-v2), Faster-Whisper 1.1.1, Google MediaPipe 0.10.21.", space_after=1)
    add_bullet_p(doc, "Backend Framework", "FastAPI 0.115.8, Uvicorn 0.34.0, SQLAlchemy 2.0.38 ORM, Chart.js 4.4.", space_after=2)

    add_section_heading(doc, "9.3 Conclusion & Future Enhancements")
    add_body_p(doc, "The AI Interview Analyzer successfully fulfills all research and implementation objectives, delivering an objective, reproducible, and private multimodal technical interview preparation experience through semantic embeddings, ensemble regression trees, speech recognition, and facial landmark tracking.", space_after=1.5)
    add_body_p(doc, "Recommended future enhancements include: (1) Coding Sandbox Integration: Embedding an interactive in-browser Monaco/WebAssembly code editor for live algorithmic problem solving; (2) Emotion & Micro-expression Analysis: Extending MediaPipe landmarks to compute facial action units for subtle anxiety and confidence tracking; and (3) Multilingual Support: Leveraging Whisper's multilingual translation capabilities to support regional languages.", bold_prefix="Future Scope: ", space_after=2)

    # ==========================================================================
    # CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES (Pages 26 - 27)
    # ==========================================================================
    print("11/11: Chapter 10...")
    add_chapter_heading(doc, "CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES")
    
    references = [
        "[1] Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. In Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 3982–3992. Association for Computational Linguistics. https://doi.org/10.18653/v1/D19-1410",
        "[2] Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention Is All You Need. In Advances in Neural Information Processing Systems (NeurIPS 2017), Vol. 30, pp. 5998–6008. Curran Associates, Inc.",
        "[3] Lugaresi, C., Tang, J., Nash, H., McClanahan, C., Uboweja, E., Hays, M., Zhang, F., et al. (2019). MediaPipe: A Framework for Building Perception Pipelines. arXiv preprint arXiv:1906.08172.",
        "[4] Radford, A., Kim, J. W., Xu, T., Brockman, G., McLeavey, C., & Sutskever, I. (2023). Robust Speech Recognition via Large-Scale Weak Supervision. In Proceedings of the 40th International Conference on Machine Learning (ICML 2023), PMLR 202:28492–28518.",
        "[5] Breiman, L. (2001). Random Forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324",
        "[6] Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
        "[7] Tiangolo, S. (2018). FastAPI: Modern, Fast (High-Performance), Web Framework for Building APIs with Python 3.8+. https://fastapi.tiangolo.com/",
        "[8] Rajpurkar, P., Zhang, J., Lopyrev, K., & Liang, P. (2016). SQuAD: 100,000+ Questions for Machine Comprehension of Text. In Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing (EMNLP), pp. 2383–2392.",
        "[9] Rousseeuw, P. J. (1987). Silhouettes: A Graphical Aid to the Interpretation and Validation of Cluster Analysis. Journal of Computational and Applied Mathematics, 20, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7",
        "[10] MacQueen, J. (1967). Some Methods for Classification and Analysis of Multivariate Observations. In Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, Vol. 1, pp. 281–297. University of California Press.",
        "[11] Cortes, C., & Vapnik, V. (1995). Support-Vector Networks. Machine Learning, 20(3), 273–297. https://doi.org/10.1007/BF00994018",
        "[12] Cover, T., & Hart, P. (1967). Nearest Neighbor Pattern Classification. IEEE Transactions on Information Theory, 13(1), 21–27. https://doi.org/10.1109/TIT.1967.1053964",
        "[13] Quinlan, J. R. (1986). Induction of Decision Trees. Machine Learning, 1(1), 81–106. https://doi.org/10.1007/BF00116251",
        "[14] Buitinck, L., Louppe, G., Blondel, M., Pedregosa, F., Mueller, A., Grisel, O., et al. (2013). API Design for Machine Learning Software: Experiences from the Scikit-Learn Project. In ECML PKDD Workshop: Languages for Data Mining and Machine Learning, pp. 108–122.",
        "[15] Klein, G., Kim, Y., Deng, Y., Senellart, J., & Rush, A. M. (2017). OpenNMT: Open-Source Toolkit for Neural Machine Translation. In Proceedings of ACL 2017, System Demonstrations, pp. 67–72.",
        "[16] Oracle Corporation. (2024). MySQL 8.0 Reference Manual. Oracle Corporation. https://dev.mysql.com/doc/refman/8.0/en/",
        "[17] Bird, S., Klein, E., & Loper, E. (2009). Natural Language Processing with Python: Analyzing Text with the Natural Language Toolkit. O'Reilly Media, Inc.",
        "[18] Salton, G., & Buckley, C. (1988). Term-Weighting Approaches in Automatic Text Retrieval. Information Processing & Management, 24(5), 513–523.",
        "[19] Bayer, M. (2024). SQLAlchemy: The Database Toolkit for Python. https://www.sqlalchemy.org/",
        "[20] Krekel, H., Oliveira, B., Pfannschmidt, R., Bruynooghe, F., Laugher, B., & Molenaar, R. (2024). pytest: Simple Powerful Testing with Python. https://docs.pytest.org/",
    ]

    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.space_before = Pt(2)
        p_ref.paragraph_format.space_after = Pt(4)
        p_ref.paragraph_format.line_spacing = 1.12
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = "Calibri"
        r_ref.font.size = Pt(9.0)
        r_ref.font.color.rgb = COLOR_BODY

    # Final Save
    doc.save(OUTPUT_DOCX)
    print("Master Report Built Successfully at:", OUTPUT_DOCX)

if __name__ == "__main__":
    build_report()
