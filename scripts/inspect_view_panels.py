with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in index.html: {len(lines)}")
for i, line in enumerate(lines):
    if '<div class="view-panel"' in line:
        print(f"{i+1}: {line.strip()[:80]}")
