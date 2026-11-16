"""
Test exact replacements on children 16, 59, 60, 69.
"""

import docx

doc = docx.Document("AI_Interview_Analyzer_Final_Professional_Report.docx")
body = doc._body._body
children = list(body)

# 1. Child 16: Khatri Kanaiya -> Khatri Kanniya
c16 = children[16]
for r in c16.xpath('.//w:t'):
    if "Khatri Kanaiya" in r.text:
        r.text = r.text.replace("Khatri Kanaiya", "Khatri Kanniya")
        print("Updated Child 16: Khatri Kanaiya -> Khatri Kanniya")

# 2. Child 59: for her constant encouragement -> for his constant encouragement
c59 = children[59]
for r in c59.xpath('.//w:t'):
    if "for her constant encouragement" in r.text:
        r.text = r.text.replace("for her constant encouragement", "for his constant encouragement")
        print("Updated Child 59: for her -> for his")

# 3. Child 60: Her suggestions helped -> His suggestions helped
c60 = children[60]
for r in c60.xpath('.//w:t'):
    if "Her suggestions helped" in r.text:
        r.text = r.text.replace("Her suggestions helped", "His suggestions helped")
        print("Updated Child 60: Her suggestions -> His suggestions")

# 4. Child 69: Gandhinager -> Gandhinagar
c69 = children[69]
for r in c69.xpath('.//w:t'):
    if "Gandhinager" in r.text:
        r.text = r.text.replace("Gandhinager", "Gandhinagar")
        print("Updated Child 69: Gandhinager -> Gandhinagar")

print("\nVerifying updated texts:")
print("Child 16:", "".join([r.text for r in c16.xpath('.//w:t') if r.text]).strip())
print("Child 59:", "".join([r.text for r in c59.xpath('.//w:t') if r.text]).strip())
print("Child 60:", "".join([r.text for r in c60.xpath('.//w:t') if r.text]).strip())
print("Child 69:", "".join([r.text for r in c69.xpath('.//w:t') if r.text]).strip())
