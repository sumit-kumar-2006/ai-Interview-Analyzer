with open('backend/app/services/resume_parser.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(250, min(360, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
