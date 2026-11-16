import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== CHECKING SECTIONS & PARAGRAPHS ===")
current_chapter = "PRELIMINARY"
for i, p in enumerate(doc.paragraphs):
    if p.text.startswith("CHAPTER ") or p.text in ['CERTIFICATE', 'BONAFIDE CERTIFICATE', 'CANDIDATE DECLARATION', 'ACKNOWLEDGEMENT', 'ABSTRACT', 'TABLE OF CONTENTS']:
        current_chapter = p.text
        print(f"\n[{current_chapter}] (P{i}) | PageBreakBefore={p.paragraph_format.page_break_before}")
    elif p.style.name.startswith("Heading"):
        print(f"  {p.text} [{p.style.name}] (P{i}) | PageBreakBefore={p.paragraph_format.page_break_before}")
