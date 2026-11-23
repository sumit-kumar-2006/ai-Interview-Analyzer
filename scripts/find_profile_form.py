with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def print_range(start, end):
    for i in range(start-1, min(end, len(lines))):
        print(f"{i+1}: {lines[i]}", end="")

for i, l in enumerate(lines):
    if 'loadProfile' in l or 'renderProfile' in l or 'initProfilePage' in l or 'profile-form' in l:
        print(f"{i+1}: {l.strip()[:100]}")
