import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
c = list(body)[51]
for r in c.xpath('.//w:t'):
    print(repr(r.text))
