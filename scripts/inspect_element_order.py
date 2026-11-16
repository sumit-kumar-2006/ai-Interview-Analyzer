import docx

doc = docx.Document('Documentation_Final_Audit/Final_Verified_Report.docx')

body_children = doc._body._element[:]
print(f"Total top-level body elements: {len(body_children)}")

table_idx = 0
for idx, el in enumerate(body_children):
    if el.tag.endswith('tbl'):
        # Check preceding and succeeding paragraphs
        prev_p = body_children[idx-1] if idx > 0 else None
        next_p = body_children[idx+1] if idx + 1 < len(body_children) else None
        
        prev_text = prev_p.text if prev_p is not None and prev_p.tag.endswith('p') else 'NOT P'
        next_text = next_p.text if next_p is not None and next_p.tag.endswith('p') else 'NOT P'
        
        print(f"\nTable {table_idx} (Element {idx}):")
        print(f"  Prev: '{prev_text[:60]}'")
        print(f"  Next: '{next_text[:60]}'")
        table_idx += 1
