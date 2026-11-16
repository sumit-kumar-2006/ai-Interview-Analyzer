"""
Check all words on Pages 1, 2, 3 for any possible misspellings or anomalies.
"""

import docx
import re

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

for i in range(70):
    c = children[i]
    for r in c.xpath('.//w:t'):
        t = r.text
        if t and t.strip():
            # Find any unusual words
            words = re.findall(r'[A-Za-z]+', t)
            for w in words:
                # print any suspect word
                if w.lower() in ["gandhinager", "her", "bonafide", "fulfilment", "kanniya", "kanaiya"]:
                    print(f"Child {i} has '{w}': in {repr(t)}")
