import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== CHECKING TABLES PROPERTIES ===")
for i, t in enumerate(doc.tables):
    print(f"\n--- Table {i} ({len(t.rows)} rows x {len(t.columns)} cols) ---")
    tblPr = t._tbl.tblPr
    jc = tblPr.find(qn('w:jc'))
    align = jc.get(qn('w:val')) if jc is not None else 'None'
    print(f"Alignment: {align}")
    
    # Check header row
    trPr0 = t.rows[0]._tr.get_or_add_trPr()
    tblHeader = trPr0.find(qn('w:tblHeader'))
    print(f"Row 0 tblHeader: {'YES' if tblHeader is not None else 'NO'}")
    
    # Check cantSplit
    cant_split_count = 0
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is not None:
            cant_split_count += 1
    print(f"cantSplit rows: {cant_split_count}/{len(t.rows)}")

print("\n=== CHECKING EMPTY PARAGRAPHS ===")
for i, p in enumerate(doc.paragraphs):
    if not p.text.strip():
        # Check if it contains an image or run with page break
        has_drawing = bool(p._element.xpath('.//w:drawing'))
        has_page_break = bool(p._element.xpath('.//w:br[@w:type="page"]'))
        print(f"P{i:3d}: EMPTY | has_drawing={has_drawing} | has_page_break={has_page_break} | style={p.style.name}")
