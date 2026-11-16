import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

for p in doc.paragraphs:
    if p.text.startswith('9.2 Hardware & Software Execution Environment'):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        print("Set page_break_before on 9.2 Hardware & Software Execution Environment!")

doc.save('Documentation_Final_Audit/Final_Verified_Report.docx')
