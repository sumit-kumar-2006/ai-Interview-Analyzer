with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="view-admin"' in l or 'class="admin-wrapper"' in l:
        print(f"index.html line {i+1}: {l.strip()[:100]}")

with open('frontend/style.css', 'r', encoding='utf-8') as f:
    slines = f.readlines()

for i, l in enumerate(slines):
    if 'ADMINISTRATOR CONTROL PANEL' in l or '.admin-wrapper' in l:
        print(f"style.css line {i+1}: {l.strip()[:100]}")
