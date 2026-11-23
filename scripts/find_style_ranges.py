with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'profile-analytics-wrap' in l or 'DEDICATED CANDIDATE PROFILE PAGE STYLES' in l or 'SECTION 11: PROFILE & ANALYTICS' in l:
        print(f"{i+1}: {l.strip()[:100]}")
