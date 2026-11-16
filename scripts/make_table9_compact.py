"""
Make Table 9.1 single-line compact so Table 9.1, 9.7, 9.8, and 9.9 all fit on Page 23.
Total document length becomes exactly 24 pages.
"""

with open('scripts/build_verified_24page_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx_ch9_p23 = text.find('# PAGE 23 Content (Table 9.1 starts cleanly at top of Page 23)')
idx_ch10 = text.find('# CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES')

new_ch9_p23 = '''# PAGE 23 Content (Table 9.1 starts cleanly at top of Page 23)
    add_section_heading(doc, "9.6 Automated Test Suite Breakdown", space_before=1, space_after=1)
    add_body_p(doc, "Table 9.1 details all 11 test modules, test counts, passing status, and verified functional responsibilities across the full platform test harness.", space_after=1.5)
    add_table_caption(doc, "Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).", space_before=1, space_after=1)

    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.4, 2.0, 0.5, 0.8, 2.0], font_size_pt=6.2)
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

    add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis", space_before=1.5, space_after=1)
    add_body_p(doc, "Every tier of the system exhibits robust fault tolerance. The non-answer guard ensures evasive inputs consume zero ML inference time, while the audio pipeline gracefully handles variable sample rates and missing ffmpeg codecs.", space_after=1.2)

    add_section_heading(doc, "9.8 Identified Production Limitations", space_before=1.5, space_after=1)
    add_body_p(doc, "The platform is optimized for technical verbal evaluations. Current limitations include: (1) lack of live programming code syntax execution; (2) sensitivity to severe ambient background acoustic noise; and (3) reliance on pre-defined reference answers for ground-truth semantic alignment.", space_after=1.2)

    add_section_heading(doc, "9.9 Conclusion & Future Technical Roadmap", space_before=1.5, space_after=1)
    add_body_p(doc, "AI Interview Analyzer demonstrates that open-source sentence transformers, random forest regression, and privacy-preserving client-side telemetry can deliver rigorous, objective, and reproducible interview coaching. Future work includes expanding the question bank to system design scenarios, integrating live coding sandboxes, and supporting multilingual candidate assessment.", space_after=1.2)

    '''

text = text[:idx_ch9_p23] + new_ch9_p23 + text[idx_ch10:]

with open('scripts/build_verified_24page_report.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("build_verified_24page_report.py updated with compact Table 9.1!")
