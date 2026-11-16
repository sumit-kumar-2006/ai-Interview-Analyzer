from pypdf import PdfReader

reader = PdfReader('Documentation_Final_Audit/Final_Verified_Report.pdf')

def dump_page(p_num):
    print(f"\n==================== PAGE {p_num} ====================")
    text = reader.pages[p_num - 1].extract_text()
    for line in text.split('\n'):
        if line.strip():
            print("  ", line.strip())

for p in [8, 9, 16, 17, 18, 24, 25, 26, 27, 28, 29, 30, 31]:
    dump_page(p)
