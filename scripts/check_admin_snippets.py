with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['audited', '1,816', 'general software']):
        print(f"index.html L{i+1}: {l.strip()[:100]}")

with open('frontend/script.js', 'r', encoding='utf-8') as f:
    jslines = f.readlines()

for i, l in enumerate(jslines):
    if any(k in l.lower() for k in ['standard rubric', 'general software', 'loadadmin']):
        print(f"script.js L{i+1}: {l.strip()[:100]}")
