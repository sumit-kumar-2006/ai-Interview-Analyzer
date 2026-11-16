import docx
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

for i, t in enumerate(doc.tables):
    print(f"Table {i} rows: {len(t.rows)}, cols: {len(t.columns)}")
    r0 = t.rows[0]
    for c_idx, c in enumerate(r0.cells):
        tcPr = c._tc.tcPr
        shd = tcPr.find(qn('w:shd')) if tcPr is not None else None
        shd_val = shd.get(qn('w:fill')) if shd is not None else 'None'
        print(f"  Col {c_idx} text: '{c.text.strip()[:20]}' | shd: {shd_val}")
