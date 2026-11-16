"""
Full run-level dump of all children 0 to 69 to find every possible incorrect word.
"""

import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

for i in range(70):
    c = children[i]
    runs = c.xpath('.//w:t')
    if runs:
        txt = "".join([r.text for r in runs if r.text]).strip()
        if txt:
            print(f"Child {i:02d}: {txt}")
