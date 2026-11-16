import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print(f"Total inline shapes: {len(doc.inline_shapes)}")
for i, s in enumerate(doc.inline_shapes):
    print(f"Shape {i}: width={s.width / 914400:.2f}\", height={s.height / 914400:.2f}\"")
