with open('frontend/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

import re

def list_ids_in_range(start, end):
    found = []
    for i in range(start-1, min(end, len(lines))):
        matches = re.findall(r'id=["\']([^"\']+)["\']', lines[i])
        for m in matches:
            found.append((i+1, m))
    return found

profile_ids = list_ids_in_range(2481, 2720)
print(f"Profile IDs ({len(profile_ids)}):")
for lno, id_val in profile_ids:
    print(f"  L{lno}: {id_val}")

analytics_ids = list_ids_in_range(2720, 3254)
print(f"\nAnalytics IDs ({len(analytics_ids)}):")
for lno, id_val in analytics_ids:
    print(f"  L{lno}: {id_val}")
