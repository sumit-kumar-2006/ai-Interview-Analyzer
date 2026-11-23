with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(10945, min(10990, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
