with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'id="view-profile"' in line or 'id="view-analytics"' in line or 'data-view="profile"' in line or 'data-view="analytics"' in line:
        print(f"{i+1}: {line.strip()[:100]}")
