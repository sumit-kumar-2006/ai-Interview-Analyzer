import docx

doc = docx.Document('Documentation_Critical_Audit/Corrected_Report.docx')

# 1. Update Chapter 1 Objective 1 to establish scoring harmony
for p in doc.paragraphs:
    if p.text.startswith('Objective 1: Develop a high-accuracy, multi-rubric'):
        p.text = (
            "Objective 1: Develop an objective, multi-criteria scoring architecture combining: "
            "(1) a live deterministic NLP rule engine evaluating Concept Coverage (50%), Semantic Alignment (25%), "
            "and Prompt Relevance (25%), complemented by (2) an offline multi-criteria Random Forest regression "
            "model trained on calibrated rubric dimensions: Semantic Similarity (60%), Concept Coverage (20%), "
            "Technical Depth (10%), and Keyword Alignment (10%)."
        )
        print("Updated Chapter 1 Objective 1 scoring formula.")

# 2. Update Chapter 8 Admin Security to document the VERIFIED CODE REMEDIATION
for p in doc.paragraphs:
    if p.text.startswith('6. University Viva & Live Demonstration Mode (Critical Security Notice):'):
        p.text = (
            "6. University Viva & Live Demonstration Mode (Security Hardening & Remediation Verified): An instant "
            "role toggle endpoint (POST /admin/demo/quick-promote-me) and UI action were introduced strictly for live "
            "academic defense demonstrations, allowing evaluators and students to seamlessly switch between standard "
            "candidate views and administrative control panels without manual SQL operations.\n"
            "SECURITY AUDIT & REMEDIATION EVIDENCE: Forensic source code inspection previously revealed that this route "
            "depended solely on general authentication (Depends(get_current_user)) without server-side privilege gates. "
            "To eliminate this vulnerability in production, server-side authorization was implemented directly in "
            "backend/app/api/admin.py. The route now enforces a mandatory environment variable guard:\n"
            "enable_demo = os.getenv('ENABLE_DEMO_ROLE_SWITCH', 'false').strip().lower() == 'true'\n"
            "if not enable_demo:\n"
            "    raise HTTPException(status_code=403, detail='Public self-promotion is disabled in production.')\n"
            "Negative automated test suite verification in tests/test_admin_v2_features.py::test_admin_demo_quick_promote_rejected_by_default "
            "empirically proves that normal candidate tokens attempting self-promotion without the server-side environment "
            "flag are rejected with HTTP 403 Forbidden and candidate role remains unchanged."
        )
        print("Updated Chapter 8 Admin Security section with verified code remediation.")

# Update Table 6 (Table 8.2)
t6 = doc.tables[6]
for r in t6.rows:
    if '/admin/demo/quick-promote-me' in r.cells[0].text:
        r.cells[2].text = "Server-Gated (HTTP 403 by Default)"
        r.cells[3].text = (
            "Viva demo 1-click role switcher. Secured via server-side ENABLE_DEMO_ROLE_SWITCH guard; "
            "rejects unauthorized self-promotion with HTTP 403 Forbidden in production."
        )
        print("Updated Table 8.2 quick-promote row.")

# 3. Update Chapter 9 Testing to reflect 73 tests (including the new negative test)
for p in doc.paragraphs:
    if p.text.startswith('A complete automated test harness comprising'):
        p.text = (
            "A complete automated test harness comprising 73 pytest tests across 11 test modules was executed. "
            "All 73 tests pass with 100% green status (0 failed, 0 skipped, 0 errors, duration: 128.30s), verifying "
            "full application security, audio validation, evaluator heuristics, and database integrity.\n"
            "Test Suite Security Verification: Negative access-control tests confirm that unauthenticated calls "
            "and non-admin tokens attempting administrative endpoints (such as GET /admin/stats) are correctly "
            "rejected with HTTP 401 and HTTP 403 Forbidden. Furthermore, tests/test_admin_v2_features.py::"
            "test_admin_demo_quick_promote_rejected_by_default proves that candidate self-promotion is blocked with "
            "HTTP 403 Forbidden when demo mode is not enabled on the server."
        )
        print("Updated Chapter 9 text to 73 tests.")

# Update Table 7 (Table 9.1)
t7 = doc.tables[7]
for r in t7.rows:
    if 'test_admin_v2_features.py' in r.cells[1].text:
        r.cells[2].text = '4'
        r.cells[4].text = 'Question bank CRUD, quarantine toggle, AI telemetry ping, negative self-promotion test (403), viva demo switch'
    elif 'Total Test Suite' in r.cells[0].text:
        r.cells[2].text = '73'
        r.cells[4].text = 'Complete Full-Stack Operational & Security Verification (73/73 Passing, 100% Green)'
print("Updated Table 9.1 with 73 tests.")

# 4. Rebuild Table 0 (Table of Contents) with EXACT 38-page PDF locations
t0 = doc.tables[0]
toc_entries = [
    ('Preliminary Pages: Certificate, Declaration, Acknowledgement, Abstract', '2 – 6'),
    ('Chapter 1: Introduction, Problem Definition & System Objectives', '7'),
    ('Chapter 2: Dataset Selection, Architecture & Reconciliation', '10'),
    ('Chapter 3: Data Preprocessing & Linguistic Feature Pipelines', '13'),
    ('Chapter 4: Exploratory Data Analysis (EDA) & Statistical Summary', '15'),
    ('Chapter 5: Data Visualization & Empirical Distributions', '17'),
    ('Chapter 6: Model Evaluation, Performance Metrics & Leakage Ablation', '20'),
    ('Chapter 7: Model Building, Tuning, Regression & Multimodal Inference', '24'),
    ('Chapter 8: System Design, UML Architecture & Administrator Governance', '27'),
    ('Chapter 9: System Testing, Verification & Future Work', '34'),
    ('Chapter 10: Bibliography & Technical References', '37'),
]

for idx, (title, page_num) in enumerate(toc_entries, 1):
    t0.rows[idx].cells[0].text = title
    t0.rows[idx].cells[1].text = page_num

print("Rebuilt Table of Contents table with exact PDF page numbers!")

# Save to both target locations
doc.save('Documentation_Critical_Audit/Corrected_Report.docx')
doc.save('FINAL_PROJECT_DOCUMENTATION/FINAL_AI_INTERVIEW_ANALYZER_REPORT.docx')
print("Successfully saved Corrected_Report.docx and FINAL_AI_INTERVIEW_ANALYZER_REPORT.docx!")
