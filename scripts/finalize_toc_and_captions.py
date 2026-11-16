import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== Standardizing Table Captions (Placing Above Tables) ===")

# Move table captions above tables in doc._body._element
body = doc._body._element
body_children = list(body)

table_captions = {
    1: 'Table 2.1:',
    2: 'Table 4.1:',
    3: 'Table 6.1:',
    4: 'Table 7.1:',
    5: 'Table 8.1:',
    7: 'Table 9.1:',
}

tbl_count = 0
for idx, el in enumerate(body_children):
    if el.tag.endswith('tbl'):
        if tbl_count in table_captions:
            cap_prefix = table_captions[tbl_count]
            # Find the caption paragraph succeeding the table
            for j in range(idx + 1, min(idx + 5, len(body_children))):
                cand = body_children[j]
                if cand.tag.endswith('p') and cand.text and cap_prefix in cand.text:
                    print(f"Moving '{cand.text[:50]}' before Table {tbl_count}...")
                    # Remove from current position and insert before table
                    body.remove(cand)
                    body.insert(body.index(el), cand)
                    break
        tbl_count += 1

# Re-read doc from elements
# Format all caption paragraphs (Table captions and Figure captions)
for p in doc.paragraphs:
    if p.text.startswith('Table '):
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.name = 'Calibri'
            r.font.color.rgb = RGBColor(15, 23, 42)
    elif p.text.startswith('Figure '):
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = False
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(10)
        for r in p.runs:
            r.font.italic = True
            r.font.size = Pt(9.5)
            r.font.name = 'Calibri'
            r.font.color.rgb = RGBColor(71, 85, 105)

# Update Table 0 (Table of Contents) with the exact pages
t0 = doc.tables[0]
toc_entries = [
    ('Preliminary Pages: Certificate, Declaration, Acknowledgement, Abstract', '2 – 6'),
    ('Chapter 1: Introduction, Problem Definition & System Objectives', '7'),
    ('Chapter 2: Dataset Selection, Architecture & Reconciliation', '10'),
    ('Chapter 3: Data Preprocessing & Linguistic Feature Pipelines', '12'),
    ('Chapter 4: Exploratory Data Analysis (EDA) & Statistical Summary', '14'),
    ('Chapter 5: Data Visualization & Empirical Distributions', '15'),
    ('Chapter 6: Model Evaluation, Performance Metrics & Leakage Ablation', '17'),
    ('Chapter 7: Model Building, Tuning, Regression & Multimodal Inference', '20'),
    ('Chapter 8: System Design, UML Architecture & Administrator Governance', '23'),
    ('Chapter 9: System Testing, Verification & Future Work', '30'),
    ('Chapter 10: Bibliography & Technical References', '32'),
]

for idx, (title, page_num) in enumerate(toc_entries, 1):
    t0.rows[idx].cells[0].text = title
    t0.rows[idx].cells[1].text = page_num
    # Re-apply cell styles for TOC row
    for cell in t0.rows[idx].cells:
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for p in cell.paragraphs:
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            for r in p.runs:
                r.font.size = Pt(9.5)
                r.font.name = 'Calibri'
                r.font.color.rgb = RGBColor(30, 41, 59)

print("Updated Table of Contents with exact page numbers!")

doc.save('Documentation_Final_Audit/Final_Verified_Report.docx')
print("Successfully saved Documentation_Final_Audit/Final_Verified_Report.docx!")
