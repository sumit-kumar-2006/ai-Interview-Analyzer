import subprocess
import time
import sys
import os

modules = [
    'tests/test_admin_and_analytics.py',
    'tests/test_admin_v2_features.py',
    'tests/test_evaluator_rules.py',
    'tests/test_interview_api.py',
    'tests/test_live_api.py',
    'tests/test_no_answer_detection.py',
    'tests/test_provider_integration.py',
    'tests/test_question_bank_migration.py',
    'tests/test_resume_and_questions.py',
    'tests/test_secure_question_engine.py',
    'tests/test_voice_interview_system.py'
]

results = []
for mod in modules:
    t0 = time.time()
    res = subprocess.run([sys.executable, '-m', 'pytest', mod, '-q'], capture_output=True, text=True)
    elapsed = round(time.time() - t0, 2)
    last_line = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else ""
    results.append((mod, elapsed, last_line))
    print(f"{mod:<40} : {elapsed:>5.2f}s | {last_line}")

total_sum = round(sum(r[1] for r in results), 2)
print("=" * 60)
print(f"Total Sum of Individual Module Runs: {total_sum:.2f}s")
