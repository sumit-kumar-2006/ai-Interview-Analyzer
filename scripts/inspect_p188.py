import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print(f"P188 style: {doc.paragraphs[188].style.name}")
print(f"P188 text:\n{doc.paragraphs[188].text}\n")

print(f"P203 style: {doc.paragraphs[203].style.name}")
print(f"P203 text:\n{doc.paragraphs[203].text}\n")
