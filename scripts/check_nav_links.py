with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'updateActiveNavLink' in l or 'nav-profile-btn' in l or 'nav-analytics-btn' in l:
        print(f"{i+1}: {l.strip()}")
