import docx
from docx.shared import Inches

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== IMAGE & CAPTION AUDIT ===")
for i, p in enumerate(doc.paragraphs):
    for r in p.runs:
        drawings = r._element.xpath('.//a:blip')
        if drawings:
            # get image dimensions
            extent = r._element.xpath('.//wp:extent')
            cx, cy = 0, 0
            if extent:
                cx = int(extent[0].get('cx', 0)) / 914400
                cy = int(extent[0].get('cy', 0)) / 914400
            next_text = doc.paragraphs[i+1].text if i+1 < len(doc.paragraphs) else ''
            print(f"P{i:3d}: Image size {cx:.2f}\" x {cy:.2f}\" | Next P: {next_text[:60]}")
