with open('frontend/script.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def print_range(start, end):
    for i in range(start-1, min(end, len(lines))):
        print(f"{i+1}: {lines[i]}", end="")

print("=== Lines 10490 - 10650 ===")
print_range(10490, 10650)
