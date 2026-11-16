"""Detect exact page numbers of all headings in the generated PDF, searching only content pages >= 8."""
import pypdf

reader = pypdf.PdfReader('AI_Interview_Analyzer_Final_Professional_Report.pdf')
print(f"Total pages in compiled PDF: {len(reader.pages)}")

targets = [
    ("CH1", "CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES"),
    ("1.1", "1.1 Project Overview"),
    ("1.2", "1.2 Problem Definition"),
    ("1.3", "1.3 System Objectives"),
    ("1.4", "1.4 Architectural Overview"),
    ("1.5", "1.5 End-to-End Candidate Interview Lifecycle Workflow"),
    ("1.6", "1.6 Candidate Practice vs. Recruiter Governance Scope"),
    ("1.7", "1.7 Technical Stack & Execution Prerequisites"),
    ("1.8", "1.8 Data Privacy & Security Guardrails"),
    ("CH2", "CHAPTER 2 — DATASET SELECTION & RECONCILIATION"),
    ("2.1", "2.1 Multi-Source Dataset Architecture"),
    ("2.2", "2.2 Question Taxonomies & Distribution Across Technical Domains"),
    ("2.3", "2.3 Hard Negative Pair Generation & Anti-Gaming Defense"),
    ("2.4", "2.4 Data Cleaning, Deduplication & Quality Verification"),
    ("2.5", "2.5 Train / Test Partition Strategy & Zero-Overlap Isolation"),
    ("2.6", "2.6 Mathematical Dataset Reconciliation"),
    ("2.7", "2.7 Open-Source Dataset Provenance, Repository URLs & Licenses"),
    ("2.8", "2.8 Ethical AI & Candidate Data Governance"),
    ("CH3", "CHAPTER 3 — DATA PREPROCESSING & NLP FEATURE PIPELINES"),
    ("3.1", "3.1 Data Cleaning & Normalization Pipeline"),
    ("3.2", "3.2 Extracted Linguistic & Semantic Features"),
    ("3.3", "3.3 Feature Scaling Isolation Guarantee"),
    ("3.4", "3.4 Decoupled Multi-Pipeline Feature Architecture"),
    ("CH4", "CHAPTER 4 — EXPLORATORY DATA ANALYSIS (EDA) & STATISTICS"),
    ("4.1", "4.1 Statistical Summary of Training Corpus"),
    ("4.2", "4.2 Key Findings from Exploratory Analysis"),
    ("4.3", "4.3 Multicollinearity Verification via Variance Inflation Factor (VIF)"),
    ("CH5", "CHAPTER 5 — DATA VISUALIZATION & DISTRIBUTIONS"),
    ("5.1", "5.1 Feature Correlation Analysis"),
    ("5.2", "5.2 Feature Orthogonality & Non-Redundancy Interpretation"),
    ("5.3", "5.3 Covariance Matrix Eigenvalues & Dimensionality"),
    ("5.4", "5.4 Target Class & Similarity Distributions"),
    ("5.5", "5.5 Statistical Implications of Class Imbalance"),
    ("5.6", "5.6 Distributional Properties of Technical Depth and Keyword Recall"),
    ("CH6", "CHAPTER 6 — MODEL EVALUATION, METRICS & LEAKAGE ABLATION"),
    ("6.1", "6.1 Academic Classification: Target Leakage Diagnosis"),
    ("6.2", "6.2 Comparative Model Performance on Held-Out Test Set (N = 272)"),
    ("6.3", "6.3 Analysis of Ablated Classifier Generalization"),
    ("6.4", "6.4 Confusion Matrix Diagnostics"),
    ("6.5", "6.5 Receiver Operating Characteristic (ROC) & Precision-Recall Curves"),
    ("6.6", "6.6 Diagnostic Comparison & Minority Class Sensitivity"),
    ("CH7", "CHAPTER 7 — MODEL BUILDING, REGRESSION & MULTIMODAL INFERENCE"),
    ("7.1", "7.1 Random Forest Regression Architecture"),
    ("7.2", "7.2 Continuous Target Score Interpretation"),
    ("7.3", "7.3 Empirical Regression Performance"),
    ("7.4", "7.4 Feature Importance Breakdown"),
    ("7.5", "7.5 Feature Attribution & Explainability"),
    ("7.6", "7.6 ML Training Pipeline Architecture"),
    ("7.7", "7.7 Real-Time ML Inference & Multimodal Scoring Workflow"),
    ("7.8", "7.8 Strict Multimodal Architectural Decoupling & Scientific Scope"),
    ("CH8", "CHAPTER 8 — SYSTEM DESIGN, UML & ADMINISTRATOR GOVERNANCE"),
    ("8.1", "8.1 Use Case Architecture"),
    ("8.2", "8.2 Database Entity-Relationship Schema"),
    ("8.3", "8.3 UML Sequence Diagram"),
    ("8.4", "8.4 Exploratory Answer Pattern Discovery via K-Means Clustering"),
    ("8.5", "8.5 Discovered Candidate Response Archetypes"),
    ("8.6", "8.6 Enterprise Platform Control Center & Administrator Governance"),
    ("8.7", "8.7 Role-Based Access Control (RBAC) & Exploit Mitigation"),
    ("8.8", "8.8 Session Concurrency and Transactional Isolation"),
    ("CH9", "CHAPTER 9 — SYSTEM TESTING, VERIFICATION & FUTURE WORK"),
    ("9.1", "9.1 Comprehensive Test Suite Verification"),
    ("9.2", "9.2 Verification Methodology across Application Layers"),
    ("9.3", "9.3 Non-Answer Guardrail Verification"),
    ("9.4", "9.4 Hardware & Software Execution Environment"),
    ("9.5", "9.5 Verified Security Audit Findings & Remediation Summary"),
    ("9.6", "9.6 Automated Test Suite Breakdown"),
    ("9.7", "9.7 Subsystem Integrity & Coverage Analysis"),
    ("9.8", "9.8 Identified Limitations & Future Technical Roadmap"),
    ("CH10", "CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES"),
]

found = {}
found["PRELIM"] = "2 – 3"
found["ABSTRACT"] = "4"
found["TOC"] = "5 – 7"

for p_idx in range(7, len(reader.pages)):
    p_num = p_idx + 1
    text = reader.pages[p_idx].extract_text()
    clean_lines = [l.strip() for l in text.split('\n') if l.strip()]
    for key, phrase in targets:
        if key in found:
            continue
        phrase_simple = phrase.lower().replace('—', '-').replace('  ', ' ')
        for line in clean_lines:
            line_simple = line.lower().replace('—', '-').replace('  ', ' ')
            if phrase_simple[:18] in line_simple:
                found[key] = str(p_num)
                break

print("\nmapping = {")
for key, phrase in targets:
    val = found.get(key, "???")
    print(f'    "{key}": "{val}",  # {phrase[:40]}')
print("}")
