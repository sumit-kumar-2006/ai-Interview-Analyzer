with open('backend/app/services/resume_parser.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def extract_education' in l or 'education_summary' in l:
        print(f"{i+1}: {l.strip()}")
