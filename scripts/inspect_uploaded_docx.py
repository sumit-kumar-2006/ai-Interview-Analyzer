import docx

doc_path = r'C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx'
doc = docx.Document(doc_path)

print(f"Total sections: {len(doc.sections)}")
for s_idx, s in enumerate(doc.sections):
    print(f"Section {s_idx}: start_type={s.start_type}, top={s.top_margin.inches}, bot={s.bottom_margin.inches}")

print("\n--- Paragraphs and Elements ---")
for i, p in enumerate(doc.paragraphs[:90]):
    text = p.text.strip()
    xml = p._p.xml
    has_page_br = '<w:br w:type="page"/>' in xml
    has_sect_pr = '<w:sectPr' in xml
    has_pbb = '<w:pageBreakBefore' in xml
    flags = []
    if has_page_br: flags.append('PAGE_BREAK')
    if has_sect_pr: flags.append('SECT_PR')
    if has_pbb: flags.append('PAGE_BREAK_BEFORE')
    flag_str = f" [{', '.join(flags)}]" if flags else ""
    if text or flags:
        print(f"{i:03d}{flag_str}: {text[:75]}")

print("\n--- Tables ---")
for t_idx, t in enumerate(doc.tables):
    rows = len(t.rows)
    cols = len(t.columns)
    first_cell = t.cell(0, 0).text.strip().replace('\n', ' ')[:40]
    print(f"Table {t_idx}: {rows}x{cols} | First cell: '{first_cell}'")
