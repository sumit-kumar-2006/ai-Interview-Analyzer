with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines in script.js: {len(lines)}")

keywords = [
    'Kanaiyabhai', 'Khatri', 'Sumit', 'view-profile', 'view-analytics',
    'loadProfile', 'renderProfile', 'loadAnalytics', 'renderAnalytics',
    'consistent improvement', 'Expected 2026', 'Bachelor of Computer Applications',
    'target_role', 'experience_level', 'ai-detected'
]

matches = {}
for i, line in enumerate(lines):
    for kw in keywords:
        if kw.lower() in line.lower():
            if kw not in matches:
                matches[kw] = []
            matches[kw].append(i+1)

for kw, lnos in matches.items():
    print(f"Keyword '{kw}': lines {lnos[:10]} (total {len(lnos)})")
