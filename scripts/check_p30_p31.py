from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')
print('=== PAGE 30 ===')
print(reader.pages[29].extract_text())
print('=== PAGE 31 ===')
print(reader.pages[30].extract_text())
