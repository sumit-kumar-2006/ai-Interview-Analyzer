import re
import os

with open('scripts/build_final_corrected_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

figs = re.findall(r'add_figure\(doc,\s*[\"\']([^\"\']+)[\"\'],\s*[\"\']([^\"\']+)[\"\']', text)
print(f"Total figures referenced: {len(figs)}")
for path, cap in figs:
    exists = os.path.exists(path)
    print(f"Path: {path} | Exists: {exists} | Cap: {cap[:40]}")
