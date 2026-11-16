import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("--- Paragraphs with '72' or '73' ---")
for i, p in enumerate(doc.paragraphs):
    if '72' in p.text or '73' in p.text:
        print(f"P{i:3d}: {p.text[:120]}")

print("\n--- Check Headings ---")
for i, p in enumerate(doc.paragraphs):
    if p.style.name.startswith('Heading') or p.text.startswith('Chapter ') or p.text.startswith('Preliminary') or p.text in ['CERTIFICATE', 'DECLARATION', 'ACKNOWLEDGEMENT', 'ABSTRACT', 'TABLE OF CONTENTS']:
        print(f"P{i:3d} [{p.style.name}]: '{p.text[:80]}' | keep_with_next={p.paragraph_format.keep_with_next} | page_break_before={p.paragraph_format.page_break_before}")
