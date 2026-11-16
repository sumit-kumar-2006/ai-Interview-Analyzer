import docx

doc_path = r'C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx'
doc = docx.Document(doc_path)

body = doc._body._body
children = list(body)
for i in range(70, 82):
    xml = children[i].xml
    has_sp = '<w:sectPr' in xml
    text = children[i].text if hasattr(children[i], 'text') else ''
    print(f"Child {i:02d}: sectPr={has_sp}, tag={children[i].tag.split('}')[-1]}, text={repr(text[:30])}")

print("Body sectPr:", doc._body._body.xpath('./w:sectPr'))
