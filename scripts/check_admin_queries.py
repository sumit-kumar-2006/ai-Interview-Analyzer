with open('frontend/index.html', 'r', encoding='utf-8') as f:
    text_html = f.read()

with open('frontend/script.js', 'r', encoding='utf-8') as f:
    text_js = f.read()

import re

keywords = [
    'audited', 'audited sessions', '193', '155', '1,816', '1,264',
    'General Software', 'Standard rubric', 'loadAdminStats', 'loadAdminUsers',
    'loadAdminInterviews', 'loadAdminQuestions', 'loadAdminSystemHealth'
]

for kw in keywords:
    m_h = list(re.finditer(re.escape(kw), text_html, re.I))
    m_j = list(re.finditer(re.escape(kw), text_js, re.I))
    print(f"'{kw}': in index.html: {len(m_h)}, in script.js: {len(m_j)}")
