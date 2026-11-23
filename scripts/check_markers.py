with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx in [14000, 14270, 15270]:
    print(f"--- Line {idx} ---")
    for i in range(idx-1, min(idx+15, len(lines))):
        print(f"{i+1}: {lines[i]}", end="")
