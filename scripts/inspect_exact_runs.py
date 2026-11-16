"""
Detailed XML and text inspection of Children 0 to 70 of original docx.
"""

import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

for i in range(70):
    c = children[i]
    # Check runs
    runs = c.xpath('.//w:t')
    run_texts = [r.text for r in runs if r.text]
    full_text = "".join(run_texts).strip()
    if full_text:
        print(f"Child {i:02d}: {full_text}")
