import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

print("=== IMAGE BLIP RELATIONS ===")
for i, p in enumerate(doc.paragraphs):
    blips = p._element.xpath('.//a:blip')
    if blips:
        rId = blips[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
        part = doc.part.related_parts.get(rId)
        next_text = doc.paragraphs[i+1].text if i+1 < len(doc.paragraphs) else ''
        print(f"P{i:3d}: rId={rId} | part_name={part.partname if part else 'None'} | blob_len={len(part.blob) if part else 0} | Next: {next_text[:50]}")
