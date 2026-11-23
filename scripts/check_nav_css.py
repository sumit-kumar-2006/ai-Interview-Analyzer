with open('frontend/style.css', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'header.navbar' in l or '.nav-container' in l or '.btn-nav-logout' in l or '.auth-user-actions' in l:
        print(f"{i+1}: {l.strip()[:100]}")
