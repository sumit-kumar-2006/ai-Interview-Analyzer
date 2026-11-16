import docx

doc_path = r'C:\Users\Sumit\.gemini\antigravity\brain\603d74a5-98a6-49a2-9929-a2cdd142a5f0\.user_uploaded\media_1794760115995_a134ec49.docx'
doc = docx.Document(doc_path)

for i in range(60, 85):
    if i < len(doc.paragraphs):
        p = doc.paragraphs[i]
        xml = p._p.xml
        sp = '<w:sectPr' in xml
        pb = 'w:type="page"' in xml
        print(f"P{i:02d}: text={repr(p.text[:35])}, sectPr={sp}, page_br={pb}")
