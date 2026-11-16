from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
print(f"Total pages in Final_Verified_Report.pdf: {len(reader.pages)}")

for page_idx, page in enumerate(reader.pages):
    text = page.extract_text() or ''
    first_line = text.split('\n')[0].strip() if text else '(EMPTY PAGE)'
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    top_few = ' | '.join(lines[:3]) if lines else '(NO TEXT)'
    print(f"Page {page_idx+1:2d}: {top_few[:100]}")
