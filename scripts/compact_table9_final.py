"""
Compact Table 9.1 with minimal padding and optimal column widths
so Table 9.1, 9.7, 9.8, and 9.9 all fit on Page 23.
Total document length becomes exactly 24 pages.
"""

with open('scripts/build_verified_24page_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Modify format_academic_table to allow custom padding
old_func = '''def format_academic_table(table, col_widths, font_size_pt=7.5, header_bg="0F2B5C"):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_tr = table.rows[0]._tr.get_or_add_trPr()
    header_tr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            set_cell_margins(cell, top=25, bottom=25, left=40, right=40)'''

new_func = '''def format_academic_table(table, col_widths, font_size_pt=7.5, header_bg="0F2B5C", pad_v=25, pad_h=40):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_tr = table.rows[0]._tr.get_or_add_trPr()
    header_tr.append(parse_xml(r'<w:tblHeader xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(r'<w:cantSplit xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>'))

        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            set_cell_margins(cell, top=pad_v, bottom=pad_v, left=pad_h, right=pad_h)'''

assert old_func in text, "old_func not found"
text = text.replace(old_func, new_func)

# Call format_academic_table for Table 9.1 with pad_v=12, pad_h=20, font_size_pt=5.8
old_t7_call = '''    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.4, 2.0, 0.5, 0.8, 2.0], font_size_pt=6.2)'''

new_t7_call = '''    t7 = doc.add_table(rows=13, cols=5)
    format_academic_table(t7, [1.2, 1.8, 0.45, 0.75, 2.55], font_size_pt=5.8, pad_v=12, pad_h=20)'''

assert old_t7_call in text, "old_t7_call not found"
text = text.replace(old_t7_call, new_t7_call)

with open('scripts/build_verified_24page_report.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated format_academic_table and Table 9.1 parameters successfully!")
