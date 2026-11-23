with open('backend/app/services/resume_parser.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'projects', text, re.IGNORECASE)]
print("Total occurrences of projects in resume_parser.py:", len(matches))
for pos in matches[:10]:
    line_no = text[:pos].count('\n') + 1
    snippet = text[max(0, pos-40):min(len(text), pos+60)].replace('\n', ' ')
    print(f"Line {line_no}: {snippet}")
