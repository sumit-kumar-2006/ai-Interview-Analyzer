import re

with open('scripts/build_full_report.py', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

headings = re.findall(r'add_styled_heading\(doc,\s*[\'"]([^\'"]+)[\'"],\s*level=(\d)\)', text)
for h, lvl in headings:
    indent = '  ' * (int(lvl) - 1)
    print(f"{indent}L{lvl}: {h}")
