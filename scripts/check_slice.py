with open('frontend/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

start_marker = '<div class="view-panel" id="view-profile">'
end_marker = '<div class="view-panel" id="view-interview-setup">'

start_pos = content.find(start_marker)
end_pos = content.find(end_marker)

print(f"Start pos: {start_pos}, End pos: {end_pos}")
if start_pos != -1 and end_pos != -1:
    print(f"Slice length: {end_pos - start_pos} chars")
