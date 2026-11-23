with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(12480, 15724):
    l = lines[i]
    if l.startswith('/* ===') or l.startswith('/* ---') or l.startswith('/* ==') or 'SECTION' in l:
        print(f"{i+1}: {l.strip()[:80]}")
