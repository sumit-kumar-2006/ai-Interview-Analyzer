with open("scripts/build_complete_executive_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Shorten descriptions in Table 9.1 slightly to save vertical height
text = text.replace(
    '("Admin V2 & Telemetry", "tests/test_admin_v2_features.py", "5", "100% PASS", "Question bank CRUD, quarantine toggle, AI telemetry, negative self-promotion test (403), unauthenticated test (401)"),',
    '("Admin V2 & Telemetry", "tests/test_admin_v2_features.py", "5", "100% PASS", "Question bank CRUD, quarantine toggle, AI telemetry ping, negative 403 & 401 tests"),'
)
text = text.replace(
    '("Total Test Suite", "11 Test Files Combined", "74", "100% PASS", "Complete Full-Stack Operational & Security Verification (74/74 Passing, 100% Test Pass Rate)"),',
    '("Total Test Suite", "11 Test Files Combined", "74", "100% PASS", "Complete Full-Stack Operational & Security Verification (74/74 Passing, 100% Pass Rate)"),'
)

# Also let's tighten the body paragraph spacing in Chapter 9
text = text.replace(
    'add_body_p(doc, "The AI Interview Analyzer successfully fulfills all research and implementation objectives. By synthesizing semantic embeddings, ensemble regression trees, speech recognition, and facial landmark tracking, the platform delivers an objective, reproducible, and private technical interview preparation experience.", space_after=2)',
    'add_body_p(doc, "The AI Interview Analyzer successfully fulfills all research and implementation objectives, delivering an objective, reproducible, and private multimodal technical interview preparation experience through semantic embeddings, ensemble regression trees, speech recognition, and facial landmark tracking.", space_after=1.5)'
)

with open("scripts/build_complete_executive_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated Table 9.1 descriptions and spacing.")
