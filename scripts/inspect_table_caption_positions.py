import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== CHECKING TABLE CAPTIONS ===")
for i, p in enumerate(doc.paragraphs):
    if p.text.startswith("Table "):
        print(f"P{i:3d}: '{p.text}'")
