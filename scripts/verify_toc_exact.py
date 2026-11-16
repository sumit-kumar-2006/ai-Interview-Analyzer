from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')

chapters = [
    ("Preliminary Pages: Certificate, Declaration, Acknowledgement, Abstract", ["BONAFIDE CERTIFICATE"]),
    ("Chapter 1: Introduction, Problem Definition & System Objectives", ["CHAPTER 1"]),
    ("Chapter 2: Dataset Selection, Architecture & Reconciliation", ["CHAPTER 2"]),
    ("Chapter 3: Data Preprocessing & Linguistic Feature Pipelines", ["CHAPTER 3"]),
    ("Chapter 4: Exploratory Data Analysis (EDA) & Statistical Summary", ["CHAPTER 4"]),
    ("Chapter 5: Data Visualization & Empirical Distributions", ["CHAPTER 5"]),
    ("Chapter 6: Model Evaluation, Performance Metrics & Leakage Ablation", ["CHAPTER 6"]),
    ("Chapter 7: Model Building, Tuning, Regression & Multimodal Inference", ["CHAPTER 7"]),
    ("Chapter 8: System Design, UML Architecture & Administrator Governance", ["CHAPTER 8"]),
    ("Chapter 9: System Testing, Verification & Future Work", ["CHAPTER 9"]),
    ("Chapter 10: Bibliography & Technical References", ["CHAPTER 10"]),
]

print("=== ACTUAL PDF STARTING PAGES ===")
for title, markers in chapters:
    for p_idx, page in enumerate(reader.pages):
        text = page.extract_text() or ''
        if any(m in text for m in markers):
            print(f"{title}: Page {p_idx + 1}")
            break
