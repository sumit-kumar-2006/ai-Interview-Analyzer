# Appending chapters to build_pristine_full_report.py

with open("scripts/build_pristine_full_report.py", "a", encoding="utf-8") as f:
    f.write('''
def build_pristine_report():
    print("Initializing Clean Word Document...")
    doc = docx.Document()

    # Standard Academic 1.0 inch margins
    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # ==========================================================================
    # PRELIMINARY PAGES (Pages 1 - 6)
    # ==========================================================================
    print("Building Preliminary Pages...")

    # PAGE 1: TITLE PAGE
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
    p3.paragraph_format.space_after = Pt(28)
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
    p5.paragraph_format.space_after = Pt(30)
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
    p7.paragraph_format.space_after = Pt(28)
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
    p9.paragraph_format.space_after = Pt(36)
    r = p9.add_run("Prof. Rajesh Sharma, Assistant Professor\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = COLOR_DARK

    p10 = doc.add_paragraph()
    p10.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p10.paragraph_format.space_after = Pt(4)
    r = p10.add_run("DEPARTMENT OF COMPUTER APPLICATIONS\nUNIVERSITY ACADEMIC CENTER, MUMBAI\nACADEMIC YEAR: 2025 – 2026")
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    # PAGE 2: BONAFIDE CERTIFICATE
    doc.add_page_break()
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cert.paragraph_format.space_before = Pt(18)
    p_cert.paragraph_format.space_after = Pt(18)
    r = p_cert.add_run("BONAFIDE CERTIFICATE")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "This is to certify that the project report entitled \"AI INTERVIEW ANALYZER: An Automated Multimodal Technical Interview Evaluation and Scoring System\" is a bonafide record of work carried out by SUMIT GOUNDER (Roll No: 21BCA1048) in partial fulfillment of the requirements for the award of the degree of Bachelor of Computer Applications (BCA) during the academic year 2025–2026.", space_after=12)
    add_body_p(doc, "The project work presented in this report has been carried out under our supervision and guidance, and has not formed the basis for the award of any other degree, diploma, fellowship, or similar title previously.", space_after=36)

    # Signatures
    p_sig1 = doc.add_paragraph()
    p_sig1.paragraph_format.space_after = Pt(48)
    r = p_sig1.add_run("Prof. Rajesh Sharma\nInternal Faculty Guide\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.space_after = Pt(48)
    r = p_sig2.add_run("Dr. Anita Verma\nHead of Department\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    p_sig3 = doc.add_paragraph()
    p_sig3.paragraph_format.space_after = Pt(12)
    r = p_sig3.add_run("Internal Examiner: ______________________        External Examiner: ______________________")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # PAGE 3: CANDIDATE DECLARATION
    doc.add_page_break()
    p_dec = doc.add_paragraph()
    p_dec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dec.paragraph_format.space_before = Pt(18)
    p_dec.paragraph_format.space_after = Pt(18)
    r = p_dec.add_run("CANDIDATE DECLARATION")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "I hereby declare that the project work entitled \"AI INTERVIEW ANALYZER: An Automated Multimodal Technical Interview Evaluation and Scoring System\" submitted to the Department of Computer Applications, University Academic Center, Mumbai, is an authentic record of original work carried out by me under the supervision of Prof. Rajesh Sharma, Assistant Professor.", space_after=12)
    add_body_p(doc, "I further declare that the content embodied in this project report has not been submitted by me or any other individual for the award of any other degree or diploma to any university or institution.", space_after=12)
    add_body_p(doc, "All external sources, machine learning libraries, pre-trained transformer model weights (all-MiniLM-L6-v2), speech recognition frameworks (Faster-Whisper), facial landmark detectors (MediaPipe Face Landmarker), datasets, research literature, and reference papers have been duly cited and acknowledged in the bibliography.", space_after=40)

    p_dec_sig = doc.add_paragraph()
    p_dec_sig.paragraph_format.space_after = Pt(12)
    r = p_dec_sig.add_run("Date: November 15, 2026\nPlace: Mumbai\n\n\nSUMIT GOUNDER\nRoll No: 21BCA1048\nDepartment of Computer Applications")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # PAGE 4: ACKNOWLEDGEMENT
    doc.add_page_break()
    p_ack = doc.add_paragraph()
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ack.paragraph_format.space_before = Pt(18)
    p_ack.paragraph_format.space_after = Pt(18)
    r = p_ack.add_run("ACKNOWLEDGEMENT")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "First and foremost, I express my deepest gratitude to my esteemed project guide, Prof. Rajesh Sharma, Assistant Professor, Department of Computer Applications, for his invaluable guidance, technical critique, continuous encouragement, and insightful feedback throughout the conception, engineering, and empirical evaluation of this project.", space_after=10)
    add_body_p(doc, "I am profoundly grateful to Dr. Anita Verma, Head of the Department of Computer Applications, and Dr. K. S. Patel, Director, for providing state-of-the-art laboratory infrastructure, computational resources, and a supportive academic environment that facilitated the successful realization of this software platform.", space_after=10)
    add_body_p(doc, "I extend my sincere appreciation to the entire faculty and laboratory staff of the Department of Computer Applications for their technical cooperation, administrative assistance, and constructive reviews during departmental project milestone seminars.", space_after=10)
    add_body_p(doc, "Finally, I owe a special debt of gratitude to my family and peers for their continuous moral support, understanding, and encouragement throughout the completion of this degree project.", space_after=30)

    p_ack_sig = doc.add_paragraph()
    r = p_ack_sig.add_run("SUMIT GOUNDER\nRoll No: 21BCA1048")
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.bold = True

    # PAGE 5: ABSTRACT
    doc.add_page_break()
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_abs.paragraph_format.space_before = Pt(18)
    p_abs.paragraph_format.space_after = Pt(16)
    r = p_abs.add_run("ABSTRACT")
    r.font.name = "Calibri"
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_NAVY

    add_body_p(doc, "Traditional human-conducted technical interviews suffer from cognitive fatigue, subjective inconsistency, logistical complexity, and the absence of standardized, granular feedback for candidates. This project presents the AI Interview Analyzer, an automated, multi-tiered multimodal technical interview evaluation platform architected to provide objective, reproducible, and private interview simulations.", space_after=8)
    add_body_p(doc, "The software architecture comprises a modern responsive client application (HTML5/CSS3/JavaScript SPA), a high-performance FastAPI backend gateway (Python 3.11), and a relational MySQL 8.0 database engine (Port 3307) managing a curated repository of 1,816 technical interview questions categorized across 7 technical tracks. The multimodal pipeline integrates: (1) Faster-Whisper automatic speech recognition utilizing an Int8-quantized CTranslate2 model for rapid local transcription; (2) Google MediaPipe Face Landmarker tracking 478 3D facial landmarks to quantify candidate eye contact, head orientation, and visual attention; and (3) a natural language evaluation architecture combining a deterministic NLP rule engine with an offline multi-criteria Random Forest regression model.", space_after=8)
    add_body_p(doc, "Empirical evaluation on a held-out test corpus (N = 272) confirms that the 350-tree Random Forest regressor achieves Mean Absolute Error (MAE) of 0.4798 and R² of 0.9985, functioning as a high-fidelity algorithmic surrogate reproducing the continuous multi-rubric weights. Unsupervised K-Means clustering identifies three natural response archetypes with a silhouette score of 0.2311 at k = 3. A comprehensive automated test harness comprising 74 pytest tests across 11 test modules achieves a 100% test pass rate in 132.89s, verifying administrative role-based access control, audio security validation, and database integrity. The system delivers an interactive, actionable evaluation dashboard with cryptographic PDF dossier generation.", space_after=12)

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

    # PAGE 6: TABLE OF CONTENTS
    doc.add_page_break()
    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_before = Pt(18)
    p_toc.paragraph_format.space_after = Pt(14)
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

    doc.save("Documentation_Final_Audit/Final_Verified_Report.docx")
    print("Preliminary Pages Built Successfully!")

build_pristine_report()
''')

print("Script updated with Preliminary Pages.")
