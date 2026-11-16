# Test compacting Table 9.1

with open("scripts/build_complete_executive_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace Table 9.1 formatting with ultra-clean compact academic table
old_t7_format = '''    add_table_caption(doc, "Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).")
    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.2, 1.7, 0.5, 0.8, 2.3], font_size_pt=7.0)'''

new_t7_format = '''    add_table_caption(doc, "Table 9.1: Automated Pytest Regression & Integration Test Suite Results (74/74 Passing, 100% Test Pass Rate).")
    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.1, 1.8, 0.45, 0.65, 2.5], font_size_pt=6.8)'''

text = text.replace(old_t7_format, new_t7_format)

# Also ensure line_spacing in cells for font_size_pt <= 7.0 is 1.0 (single)
old_cell_p = '''            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05'''

new_cell_p = '''            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0 if font_size_pt <= 7.0 else 1.05'''

text = text.replace(old_cell_p, new_cell_p)

with open("scripts/build_complete_executive_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated Table 9.1 compaction settings.")
