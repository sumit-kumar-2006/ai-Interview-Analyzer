with open('backend/app/services/resume_parser.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'education', text, re.I)]
print(f"Education occurrences in resume_parser.py: {len(matches)}")
for idx in matches[:5]:
    print("--- snippet ---")
    print(text[max(0, idx-50):min(len(text), idx+200)])
