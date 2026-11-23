with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(14830, min(15000, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
