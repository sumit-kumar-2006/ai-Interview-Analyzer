import docx
from docx.shared import Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

# Table 7 is Table 9.1
t7 = doc.tables[7]

# Tighten padding slightly so all 13 rows fit on Page 30
for r_idx, row in enumerate(t7.rows):
    top_pad = 70 if r_idx == 0 else 40
    bot_pad = 70 if r_idx == 0 else 40
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'  <w:top w:w="{top_pad}" w:type="dxa"/>'
            f'  <w:bottom w:w="{bot_pad}" w:type="dxa"/>'
            f'  <w:left w:w="100" w:type="dxa"/>'
            f'  <w:right w:w="100" w:type="dxa"/>'
            f'</w:tcMar>'
        )
        old_mar = tcPr.find(qn('w:tcMar'))
        if old_mar is not None:
            tcPr.remove(old_mar)
        tcPr.append(tcMar)
        for p in cell.paragraphs:
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            for r in p.runs:
                r.font.size = Pt(8.0)

doc.save('Documentation_Final_Audit/Final_Verified_Report.docx')
print("Successfully tightened Table 9.1 padding!")
