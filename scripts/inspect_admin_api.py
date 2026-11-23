with open('backend/app/api/admin.py', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total lines in backend/app/api/admin.py: {len(text.splitlines())}")

# Print route definitions
for line in text.splitlines():
    if line.strip().startswith('@router.'):
        print(line.strip())
