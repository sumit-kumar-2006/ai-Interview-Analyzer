with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'id="view-interview-setup"' in line or "id='view-interview-setup'" in line:
        print(f"view-interview-setup found at line {i+1}")
        break
