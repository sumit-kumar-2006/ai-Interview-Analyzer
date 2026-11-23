with open('frontend/script.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'loadUserProfile|currentUploadedResume|projects', text)]
print("Total occurrences of projects/resume in script.js:", len(matches))

for m in re.finditer(r'projects', text, re.IGNORECASE):
    pos = m.start()
    line_no = text[:pos].count('\n') + 1
    snippet = text[max(0, pos-40):min(len(text), pos+60)].replace('\n', ' ')
    if 'resume' in snippet.lower() or 'proj' in snippet.lower() or 'featured' in snippet.lower():
        print(f"Line {line_no}: {snippet}")
