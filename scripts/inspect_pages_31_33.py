from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
for p in [31, 32, 33]:
    print(f"=== PAGE {p} ===")
    print(reader.pages[p-1].extract_text())
