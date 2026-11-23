with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(10815, 10845):
    print(f"{i+1}: {lines[i]}", end="")
