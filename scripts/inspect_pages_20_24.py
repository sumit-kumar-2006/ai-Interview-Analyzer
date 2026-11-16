from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
for p in [20, 21, 22, 23, 24]:
    print(f"=== PAGE {p} ===")
    print(reader.pages[p-1].extract_text()[:400])
