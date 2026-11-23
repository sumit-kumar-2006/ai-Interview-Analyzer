with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '#view-profile' in l or '#view-analytics' in l or '.profile-page-wrapper' in l or '.profile-analytics-wrapper' in l or '.profile-card-base' in l:
        print(f"{i+1}: {l.strip()[:100]}")
