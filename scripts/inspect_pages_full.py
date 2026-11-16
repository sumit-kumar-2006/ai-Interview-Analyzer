from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')

def print_page_details(p_num):
    print(f"==================== PAGE {p_num} ====================")
    text = reader.pages[p_num - 1].extract_text()
    for line in text.split('\n'):
        if line.strip():
            print("  ", line.strip())

# Inspect pages 8, 9, 20, 24, 27, 28, 32, 33, 34, 35
for p in [8, 9, 20, 24, 27, 28, 32, 33, 34, 35]:
    print_page_details(p)
