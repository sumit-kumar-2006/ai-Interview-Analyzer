import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

for i in range(213, 220):
    print(f"P{i:3d} [{doc.paragraphs[i].style.name}]: {doc.paragraphs[i].text}\n")
