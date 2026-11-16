import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

doc = docx.Document()
p = doc.add_paragraph()
# Add tab stop at 6.27 inches (9028 dxa) with dot leader
tab_xml = parse_xml(r'<w:tabs xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:tab w:val="right" w:leader="dot" w:pos="9028"/></w:tabs>')
p._p.get_or_add_pPr().append(tab_xml)
r1 = p.add_run("CHAPTER 1 — INTRODUCTION & SYSTEM OBJECTIVES")
r2 = p.add_run("\t7")
doc.save("test_tab.docx")
print("Saved test_tab.docx successfully!")
