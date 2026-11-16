from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
print(f"Total pages: {len(reader.pages)}")

for i, page in enumerate(reader.pages):
    text = (page.extract_text() or '').strip()
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    num_lines = len(lines)
    first_line = lines[0] if lines else '(BLANK PAGE!)'
    last_line = lines[-1] if lines else '(BLANK PAGE!)'
    print(f"P{i+1:02d} | Lines: {num_lines:2d} | Start: '{first_line[:45]}' | End: '{last_line[:45]}'")
