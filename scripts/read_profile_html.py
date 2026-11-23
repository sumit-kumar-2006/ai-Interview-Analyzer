with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(2480, min(2650, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
