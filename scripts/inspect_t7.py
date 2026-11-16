import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')
t7 = doc.tables[7]
for r_idx, r in enumerate(t7.rows):
    row_text = [c.text.strip().replace('\n', ' ') for c in r.cells]
    print(f"Row {r_idx}: {row_text}")
