from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

e1 = parse_xml(f'<w:tblHeader {nsdecls("w")}/>')
print("tblHeader parsed:", e1.tag)

e2 = parse_xml(f'<w:cantSplit {nsdecls("w")}/>')
print("cantSplit parsed:", e2.tag)
