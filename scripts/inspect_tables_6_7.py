import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== TABLE 6 (Table 8.2 Admin) ===")
t6 = doc.tables[6]
for r in t6.rows:
    print([c.text.strip().replace('\n', ' ')[:30] for c in r.cells])

print("\n=== TABLE 7 (Table 9.1 Pytest) ===")
t7 = doc.tables[7]
for r in t7.rows:
    print([c.text.strip().replace('\n', ' ')[:30] for c in r.cells])
