import os

keywords = ['Kanaiyabhai', 'Khatri', 'Expected 2026', 'Bachelor of Computer Applications']

for root, dirs, files in os.walk('.'):
    if any(p in root for p in ['.git', 'venv', '__pycache__', '.pytest_cache', 'node_modules']):
        continue
    for file in files:
        if file.endswith(('.html', '.js', '.css', '.py', '.json', '.md')):
            path = os.path.join(root, file)
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    for kw in keywords:
                        if kw.lower() in content.lower():
                            print(f"Found '{kw}' in {path}")
            except Exception as e:
                pass
