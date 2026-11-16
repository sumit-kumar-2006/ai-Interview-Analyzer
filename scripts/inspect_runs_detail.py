"""
Inspect runs of children on first three pages.
"""

import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

for i in [15, 16, 31, 32, 59, 60, 66, 69]:
    c = children[i]
    print(f"\n--- CHILD {i} ---")
    for r in c.xpath('.//w:t'):
        print(f"  run text: {repr(r.text)}")
