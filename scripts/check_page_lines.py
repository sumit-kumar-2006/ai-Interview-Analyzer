from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
print(f"Total pages: {len(reader.pages)}")
for i, page in enumerate(reader.pages):
    txt = (page.extract_text() or '').strip()
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    first_line = lines[0] if lines else 'EMPTY'
    print(f"P{i+1:02d}: {len(lines):2d} lines | {first_line[:50]}")
