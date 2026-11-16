from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
print("=== PAGE 24 ===")
print(reader.pages[23].extract_text()[:600])
print("=== PAGE 25 ===")
print(reader.pages[24].extract_text()[:600])
print("=== PAGE 26 ===")
print(reader.pages[25].extract_text()[:600])
