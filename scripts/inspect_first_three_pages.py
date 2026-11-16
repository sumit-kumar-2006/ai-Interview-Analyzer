"""
Dump all text and inspect every word on Pages 1, 2, and 3.
"""

import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

print(f"Total body children: {len(children)}")
print("--- FIRST THREE PAGES DUMP (Children 0 to 70) ---")

for i, child in enumerate(children[:70]):
    text = "".join(child.itertext()).strip()
    if text:
        tag = child.tag.split("}")[-1]
        print(f"\n[Child {i}] <{tag}>:")
        print(text)
