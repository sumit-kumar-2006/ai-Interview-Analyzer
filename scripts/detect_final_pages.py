import pypdf

reader = pypdf.PdfReader('AI_Interview_Analyzer_Final_Corrected_Report.pdf')
print('Total pages:', len(reader.pages))

headings = [
    ('CH1', 'CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES'),
    ('1.1', '1.1 Project Overview'),
    ('1.2', '1.2 Problem Definition'),
    ('1.3', '1.3 System Objectives'),
    ('1.4', '1.4 Architectural Overview'),
    ('1.5', '1.5 End-to-End Candidate Interview Lifecycle'),
    ('1.6', '1.6 Candidate Practice vs. Recruiter'),
    ('1.7', '1.7 Technical Stack & Execution'),
    ('1.8', '1.8 Data Privacy & Security Guardrails'),
    ('CH2', 'CHAPTER 2 — DATASET SELECTION'),
    ('2.1', '2.1 Multi-Source Dataset Architecture'),
    ('2.2', '2.2 Question Taxonomies & Distribution'),
    ('2.3', '2.3 Hard Negative Pair Generation'),
    ('2.4', '2.4 Data Cleaning, Deduplication'),
    ('2.5', '2.5 Train / Test Partition Strategy'),
    ('2.6', '2.6 Mathematical Dataset Reconciliation'),
    ('2.7', '2.7 Open-Source Dataset Provenance'),
    ('2.8', '2.8 Ethical AI & Candidate Data Governance'),
    ('CH3', 'CHAPTER 3 — DATA PREPROCESSING'),
    ('3.1', '3.1 Data Cleaning & Normalization Pipeline'),
    ('3.2', '3.2 Extracted Linguistic & Semantic'),
    ('3.3', '3.3 Feature Scaling Isolation Guarantee'),
    ('3.4', '3.4 Decoupled Multi-Pipeline Feature'),
    ('CH4', 'CHAPTER 4 — EXPLORATORY DATA ANALYSIS'),
    ('4.1', '4.1 Statistical Summary of Training Corpus'),
    ('4.2', '4.2 Key Findings from Exploratory Analysis'),
    ('4.3', '4.3 Multicollinearity Verification via Variance'),
    ('CH5', 'CHAPTER 5 — DATA VISUALIZATION'),
    ('5.1', '5.1 Feature Correlation Analysis'),
    ('5.2', '5.2 Feature Orthogonality & Non-Redundancy'),
    ('5.3', '5.3 Covariance Matrix Eigenvalues & Dimensionality'),
    ('5.4', '5.4 Target Class & Similarity Distributions'),
    ('5.5', '5.5 Statistical Implications of Class Imbalance'),
    ('5.6', '5.6 Distributional Properties of Technical Depth'),
    ('CH6', 'CHAPTER 6 — MODEL EVALUATION'),
    ('6.1', '6.1 Academic Classification: Target Leakage'),
    ('6.2', '6.2 Comparative Model Performance on Held-Out Test Set'),
    ('6.3', '6.3 Analysis of Ablated Classifier Generalization'),
    ('6.4', '6.4 Confusion Matrix Diagnostics'),
    ('6.5', '6.5 Receiver Operating Characteristic (ROC)'),
    ('6.6', '6.6 Diagnostic Comparison & Minority Class Sensitivity'),
    ('CH7', 'CHAPTER 7 — MODEL BUILDING'),
    ('7.1', '7.1 Random Forest Regression Architecture'),
    ('7.2', '7.2 Continuous Target Score Interpretation'),
    ('7.3', '7.3 Empirical Regression Performance'),
    ('7.4', '7.4 Feature Importance Breakdown'),
    ('7.5', '7.5 Feature Attribution & Explainability'),
    ('7.6', '7.6 ML Training Pipeline Architecture'),
    ('7.7', '7.7 Real-Time ML Inference & Multimodal'),
    ('7.8', '7.8 Strict Multimodal Architectural Decoupling'),
    ('CH8', 'CHAPTER 8 — SYSTEM DESIGN'),
    ('8.1', '8.1 Use Case Architecture'),
    ('8.2', '8.2 Database Entity-Relationship Schema'),
    ('8.3', '8.3 UML Sequence Diagram'),
    ('8.4', '8.4 Exploratory Answer Pattern Discovery via K-Means'),
    ('8.5', '8.5 Discovered Candidate Response Archetypes'),
    ('8.6', '8.6 Enterprise Platform Control Center'),
    ('8.7', '8.7 Role-Based Access Control (RBAC)'),
    ('8.8', '8.8 Session Concurrency and Transactional Isolation'),
    ('CH9', 'CHAPTER 9 — SYSTEM TESTING'),
    ('9.1', '9.1 Comprehensive Test Suite Verification'),
    ('9.2', '9.2 Verification Methodology across Application'),
    ('9.3', '9.3 Non-Answer Guardrail Verification'),
    ('9.4', '9.4 Hardware & Software Execution Environment'),
    ('9.5', '9.5 Verified Security Audit Findings & Remediation'),
    ('9.6', '9.6 Automated Test Suite Breakdown'),
    ('9.7', '9.7 Subsystem Integrity & Coverage Analysis'),
    ('9.8', '9.8 Identified Limitations & Future Technical Scope'),
    ('CH10', 'CHAPTER 10 — CONCLUSION'),
    ('10.1', '10.1 Comprehensive Academic Project Conclusion'),
    ('10.2', '10.2 Future Technical Roadmap & Research Directions'),
    ('10.3', '10.3 Bibliography & Technical References'),
]

# We search from page index 6 onwards (page 7 onwards)
mapping = {}
for code, phrase in headings:
    found = False
    for p_idx in range(6, len(reader.pages)):
        lines = [l.strip() for l in reader.pages[p_idx].extract_text().splitlines() if l.strip()]
        for line in lines:
            # Must not be dot-leader TOC line (i.e. ending with dots and numbers)
            if '...' in line or '. . .' in line:
                continue
            if phrase.lower() in line.lower():
                mapping[code] = str(p_idx + 1)
                found = True
                break
        if found:
            break
    if not found:
        # Fallback: check full text without dots
        for p_idx in range(6, len(reader.pages)):
            txt = reader.pages[p_idx].extract_text()
            if phrase.lower() in txt.lower():
                # check that it is not on page 6 (TOC)
                mapping[code] = str(p_idx + 1)
                found = True
                break

print('\nMEASURED MAPPING:')
for k, v in mapping.items():
    print(f'    \"{k}\": \"{v}\",')
