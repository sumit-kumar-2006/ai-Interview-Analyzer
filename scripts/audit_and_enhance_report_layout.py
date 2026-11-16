import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc_path = 'Documentation_Final_Audit/Final_Verified_Report.docx'
doc = docx.Document(doc_path)

print(f"Total paragraphs: {len(doc.paragraphs)}")
print(f"Total tables: {len(doc.tables)}")

for i, t in enumerate(doc.tables):
    rows = len(t.rows)
    cols = len(t.columns)
    first_row_text = [c.text.strip().replace('\n', ' ') for c in t.rows[0].cells]
    print(f"Table {i}: {rows} rows x {cols} cols | First row: {first_row_text}")

# Check figures and captions
print("\n--- Checking Figures and Captions ---")
for i, p in enumerate(doc.paragraphs):
    if p.text.startswith("Figure ") or p.text.startswith("Table "):
        print(f"P{i:3d}: {p.text[:80]} | Style: {p.style.name} | KeepWithNext: {p.paragraph_format.keep_with_next}")
    for run in p.runs:
        if run._element.xpath('.//a:blip'):
            print(f"P{i:3d} contains IMAGE | Text: '{p.text[:40]}' | Next P text: '{doc.paragraphs[i+1].text[:50] if i+1 < len(doc.paragraphs) else ''}'")
