# Fine-tune layout for 100% full pages and zero orphan lines

with open("scripts/build_complete_executive_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. In Chapter 5: size Figure 5.2 and 5.3 to 3.8 inches so Chapter 5 ends cleanly on Page 14
text = text.replace('add_figure(doc, "ml/eda/plots/target_distribution.png", "Figure 5.2: Provisional Target Class Distribution (Imbalance Ratio: ~5.45 : 1)", width=Inches(4.2))',
                    'add_figure(doc, "ml/eda/plots/target_distribution.png", "Figure 5.2: Provisional Target Class Distribution (Imbalance Ratio: ~5.45 : 1)", width=Inches(3.8), space_before=2, space_after=2)')
text = text.replace('add_figure(doc, "ml/eda/plots/semantic_similarity_distribution.png", "Figure 5.3: Semantic Similarity Density Distribution (Empirical Min: -0.0043, Max: 0.9128)", width=Inches(4.2))',
                    'add_figure(doc, "ml/eda/plots/semantic_similarity_distribution.png", "Figure 5.3: Semantic Similarity Density Distribution (Empirical Min: -0.0043, Max: 0.9128)", width=Inches(3.8), space_before=2, space_after=2)')

# 2. In Chapter 9: format Table 9.1 with tight padding so Chapter 9 ends cleanly on Page 26
old_table_format = '''    # Format Data Rows
    for r_idx, row in enumerate(table.rows[1:], 1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for cell in row.cells:
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=50, bottom=50, left=90, right=90)'''

new_table_format = '''    # Format Data Rows
    for r_idx, row in enumerate(table.rows[1:], 1):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        t_pad = 30 if font_size_pt <= 7.5 else 50
        b_pad = 30 if font_size_pt <= 7.5 else 50
        for cell in row.cells:
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=t_pad, bottom=b_pad, left=80, right=80)'''

text = text.replace(old_table_format, new_table_format)

with open("scripts/build_complete_executive_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Saved fine-tuning updates.")
