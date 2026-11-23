with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in index.html: {len(lines)}")
for i in range(4450, len(lines)):
    if '</div' in lines[i] or 'admin' in lines[i].lower():
        if i > 5200:
            print(f"{i+1}: {lines[i].strip()[:80]}")
