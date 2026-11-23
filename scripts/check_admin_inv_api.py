with open('backend/app/api/admin.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

def print_range(start, end):
    for i in range(start-1, min(end, len(lines))):
        print(f"{i+1}: {lines[i]}", end="")

print("=== /admin/interviews in backend/app/api/admin.py ===")
print_range(200, 290)
