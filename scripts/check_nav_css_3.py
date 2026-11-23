with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(10725, min(10825, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
