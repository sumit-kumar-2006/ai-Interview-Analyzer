with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1965, 2030):
    print(f"{i+1}: {lines[i]}", end="")
