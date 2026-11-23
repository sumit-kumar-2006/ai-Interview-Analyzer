with open('frontend/script.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'peb-message-text', text, re.I)]
print("Matches in script.js:", len(matches))
for idx in matches:
    print(text[max(0, idx-50):min(len(text), idx+150)])
