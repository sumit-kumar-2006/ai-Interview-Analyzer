import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc_path = 'Documentation_Final_Audit/Final_Verified_Report.docx'
doc = docx.Document(doc_path)

print("Starting Master Layout & Academic Polish...")

# ==============================================================================
# Helper Functions for Professional Formatting
# ==============================================================================

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Set padding in dxa for a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    old_mar = tcPr.find(qn('w:tcMar'))
    if old_mar is not None:
        tcPr.remove(old_mar)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    """Set background color hex for a cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    old_shd = tcPr.find(qn('w:shd'))
    if old_shd is not None:
        tcPr.remove(old_shd)
    tcPr.append(shd)

def format_table(table, col_widths, font_size_pt=9, header_bg='1E3A8A'):
    """Apply academic table formatting: cantSplit, tblHeader, center alignment, clean borders."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # tblHeader on first row
    trPr0 = table.rows[0]._tr.get_or_add_trPr()
    if trPr0.find(qn('w:tblHeader')) is None:
        trPr0.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
    # cantSplit on every row
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is None:
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            
    # Set borders via tblPr
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    old_borders = tblPr.find(qn('w:tblBorders'))
    if old_borders is not None:
        tblPr.remove(old_borders)
    tblPr.append(borders)
    
    # Format Header Row (Row 0)
    for c_idx, cell in enumerate(table.rows[0].cells):
        set_cell_shading(cell, header_bg)
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for p in cell.paragraphs:
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for run in p.runs:
                run.font.bold = True
                run.font.size = Pt(font_size_pt)
                run.font.name = 'Calibri'
                run.font.color.rgb = RGBColor(255, 255, 255)
                
    # Format Data Rows (Row 1+)
    for r_idx, row in enumerate(table.rows[1:], 1):
        bg = 'F8FAFC' if r_idx % 2 == 1 else 'FFFFFF'
        for c_idx, cell in enumerate(row.cells):
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                for run in p.runs:
                    run.font.size = Pt(font_size_pt)
                    run.font.name = 'Calibri'
                    run.font.color.rgb = RGBColor(30, 41, 59)
                    
    # Set explicit column widths
    for row in table.rows:
        for c_idx, w in enumerate(col_widths):
            if c_idx < len(row.cells):
                row.cells[c_idx].width = Inches(w)

# ==============================================================================
# Execute Document Improvements
# ==============================================================================

# 1. Clean P188 and P203: split heading and body
print("1. Splitting merged heading/body paragraphs...")
for i, p in enumerate(doc.paragraphs):
    if p.text.startswith('8.4 Exploratory Answer Pattern Discovery via K-Means Clustering') and '\n' in p.text:
        parts = p.text.split('\n', 1)
        p.text = parts[0]
        p.style = doc.styles['Heading 2']
        p.paragraph_format.keep_with_next = True
        new_p = doc.paragraphs[i+1].insert_paragraph_before(parts[1])
        new_p.style = doc.styles['Normal']
        new_p.paragraph_format.space_after = Pt(6)
        print("  Fixed Section 8.4 heading and body.")
        break

for i, p in enumerate(doc.paragraphs):
    if p.text.startswith('8.6 Enterprise Platform Control Center & Administrator Governance') and '\n' in p.text:
        parts = p.text.split('\n', 1)
        p.text = parts[0]
        p.style = doc.styles['Heading 2']
        p.paragraph_format.keep_with_next = True
        new_p = doc.paragraphs[i+1].insert_paragraph_before(parts[1])
        new_p.style = doc.styles['Normal']
        new_p.paragraph_format.space_after = Pt(6)
        print("  Fixed Section 8.6 heading and body.")
        break

# 2. Fix P216 Table 9.1 Title
for p in doc.paragraphs:
    if p.text.startswith('Table 9.1: Automated Pytest Regression & Integration Test Suite Results'):
        p.text = 'Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).'
        p.style = doc.styles['Normal']
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(8)
        for r in p.runs:
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.name = 'Calibri'
            r.font.color.rgb = RGBColor(15, 23, 42)
        print("  Fixed Table 9.1 title to 74/74 Passing.")

# 3. Format All Tables
print("2. Applying academic table styling...")
# Table 0: TOC (2 cols)
format_table(doc.tables[0], [5.2, 1.3], font_size_pt=9.5)
# Table 1: Dataset Reconciliation (6 cols)
format_table(doc.tables[1], [1.2, 1.8, 0.8, 1.3, 0.7, 0.7], font_size_pt=8.5)
# Table 2: Descriptive Stats (6 cols)
format_table(doc.tables[2], [1.1, 1.1, 1.1, 1.0, 1.1, 1.1], font_size_pt=8.5)
# Table 3: Model Evaluation (8 cols)
format_table(doc.tables[3], [1.0, 1.1, 0.7, 0.7, 0.7, 0.7, 0.8, 0.8], font_size_pt=8.0)
# Table 4: Feature Importance (4 cols)
format_table(doc.tables[4], [1.6, 1.1, 1.0, 2.8], font_size_pt=8.5)
# Table 5: K-Means (4 cols)
format_table(doc.tables[5], [0.9, 1.2, 1.2, 3.2], font_size_pt=8.5)
# Table 6: Admin Endpoints (4 cols)
format_table(doc.tables[6], [1.8, 0.8, 1.5, 2.4], font_size_pt=8.5)
# Table 7: Pytest Harness (5 cols)
format_table(doc.tables[7], [1.2, 1.7, 0.5, 0.8, 2.3], font_size_pt=8.0)

# 4. Resize and Align Figures
print("3. Resizing and center-aligning figures and captions...")
image_dimensions = {
    'Figure 1.1': (5.4, 3.2),
    'Figure 1.2': (5.4, 3.0),
    'Figure 5.1': (4.8, 3.1),
    'Figure 5.2': (4.4, 2.5),
    'Figure 5.3': (4.4, 2.5),
    'Figure 6.1': (4.2, 2.8),
    'Figure 6.2': (4.2, 2.8),
    'Figure 6.3': (4.5, 2.9),
    'Figure 6.4': (4.5, 2.9),
    'Figure 7.1': (5.5, 2.8),
    'Figure 7.2': (5.5, 3.0),
    'Figure 8.1': (5.4, 3.0),
    'Figure 8.2': (5.4, 3.0),
    'Figure 8.3': (5.4, 3.0),
    'Figure 8.4': (4.4, 2.5),
    'Figure 8.5': (4.5, 2.7),
}

for i, p in enumerate(doc.paragraphs):
    has_image = bool(p._element.xpath('.//a:blip'))
    if has_image:
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        
        if i + 1 < len(doc.paragraphs):
            next_p = doc.paragraphs[i+1]
            for fig_key, (w_in, h_in) in image_dimensions.items():
                if next_p.text.startswith(fig_key):
                    extent = p._element.xpath('.//wp:extent')
                    if extent:
                        extent[0].set('cx', str(int(w_in * 914400)))
                        extent[0].set('cy', str(int(h_in * 914400)))
                    next_p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    next_p.paragraph_format.space_before = Pt(2)
                    next_p.paragraph_format.space_after = Pt(8)
                    for run in next_p.runs:
                        run.font.italic = True
                        run.font.size = Pt(9.5)
                        run.font.color.rgb = RGBColor(71, 85, 105)
                    print(f"  Scaled {fig_key} to {w_in}\" x {h_in}\"")

# 5. Heading Orphan Protection & Clean Page Breaks
print("4. Applying Heading Keep-With-Next rules...")
for p in doc.paragraphs:
    if p.style.name.startswith('Heading'):
        p.paragraph_format.keep_with_next = True
        if p.style.name == 'Heading 1':
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
        elif p.style.name == 'Heading 2':
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
        elif p.style.name == 'Heading 3':
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(3)

# Ensure Section 1.5 starts cleanly on page 9 if needed
for p in doc.paragraphs:
    if p.text.startswith('1.5 End-to-End Interview Workflow'):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        print("  Set page_break_before on Section 1.5 to keep workflow and Figure 1.2 unified.")

# Ensure Section 8.3 UML Sequence Diagram starts on page 28 with Figure 8.3
for p in doc.paragraphs:
    if p.text.startswith('8.3 UML Sequence Diagram'):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        print("  Set page_break_before on Section 8.3 to eliminate orphan heading.")

# Ensure Chapter 9 starts on a clean page break
for p in doc.paragraphs:
    if p.text.startswith('CHAPTER 9 — SYSTEM TESTING'):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        print("  Set page_break_before on Chapter 9.")

# Ensure Chapter 10 starts on a clean page break
for p in doc.paragraphs:
    if p.text.startswith('CHAPTER 10 — BIBLIOGRAPHY'):
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        print("  Set page_break_before on Chapter 10.")

doc.save('Documentation_Final_Audit/Final_Verified_Report.docx')
print("Successfully updated Documentation_Final_Audit/Final_Verified_Report.docx!")
