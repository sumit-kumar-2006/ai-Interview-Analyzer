import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

doc_path = 'Documentation_Final_Audit/Final_Verified_Report.docx'
doc = docx.Document(doc_path)

print("Starting Master Executive Layout & Image Upgrade...")

# ==============================================================================
# 1. REPLACE ALL EMBEDDED DIAGRAMS WITH NEW 300 DPI IMAGES
# ==============================================================================
image_map = {
    'Figure 1.1': ('docs/diagrams/01_system_architecture.png', 5.6, 2.9),
    'Figure 1.2': ('docs/diagrams/02_interview_workflow.png', 5.6, 2.9),
    'Figure 5.1': ('ml/eda/plots/feature_correlation_heatmap.png', 4.5, 2.8),
    'Figure 5.2': ('ml/eda/plots/target_distribution.png', 4.2, 2.4),
    'Figure 5.3': ('ml/eda/plots/semantic_similarity_distribution.png', 4.5, 2.6),
    'Figure 6.1': ('ml/evaluation/confusion_matrices/confusion_matrix_decision_tree_test.png', 3.8, 2.4),
    'Figure 6.2': ('ml/evaluation/confusion_matrices/confusion_matrix_svm_classifier_test.png', 3.8, 2.4),
    'Figure 6.3': ('ml/evaluation/roc_curves/comparative_roc_test_experiment_a_(full_features).png', 4.4, 2.6),
    'Figure 6.4': ('ml/evaluation/precision_recall_curves/comparative_pr_test_experiment_b_(feature_ablation).png', 4.4, 2.6),
    'Figure 7.1': ('docs/diagrams/03_ml_training_pipeline.png', 5.6, 2.8),
    'Figure 7.2': ('docs/diagrams/04_ml_prediction_workflow.png', 5.6, 2.9),
    'Figure 8.1': ('docs/diagrams/05_use_case_diagram.png', 5.6, 2.9),
    'Figure 8.2': ('docs/diagrams/06_database_er_diagram.png', 5.6, 2.9),
    'Figure 8.3': ('docs/diagrams/07_sequence_diagram.png', 5.6, 2.9),
    'Figure 8.4': ('ml/clustering/plots/elbow_curve.png', 4.4, 2.5),
    'Figure 8.5': ('ml/clustering/plots/pca_cluster_visualization.png', 4.5, 2.6),
}

print("1. Replacing image blobs with high-res files & setting proportional dimensions...")
for i, p in enumerate(doc.paragraphs):
    blips = p._element.xpath('.//a:blip')
    if blips and i + 1 < len(doc.paragraphs):
        next_p = doc.paragraphs[i+1]
        for fig_key, (img_path, w_in, h_in) in image_map.items():
            if next_p.text.startswith(fig_key):
                # Replace blob
                rId = blips[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                if rId and rId in doc.part.related_parts:
                    part = doc.part.related_parts[rId]
                    if os.path.exists(img_path):
                        with open(img_path, 'rb') as f_img:
                            part._blob = f_img.read()
                        print(f"  Replaced blob for {fig_key} from {img_path} ({len(part._blob)} bytes)")
                
                # Update visual extent in XML
                extent = p._element.xpath('.//wp:extent')
                if extent:
                    extent[0].set('cx', str(int(w_in * 914400)))
                    extent[0].set('cy', str(int(h_in * 914400)))
                
                # Image paragraph formatting
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.page_break_before = False
                
                # Caption formatting
                next_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                next_p.paragraph_format.space_before = Pt(2)
                next_p.paragraph_format.space_after = Pt(8)
                for run in next_p.runs:
                    run.font.italic = True
                    run.font.size = Pt(9.0)
                    run.font.name = 'Calibri'
                    run.font.color.rgb = RGBColor(71, 85, 105)

# ==============================================================================
# 2. ELIMINATE ARTIFICIAL MID-CHAPTER PAGE BREAKS & EMPTY PARAGRAPHS
# ==============================================================================
print("2. Removing artificial mid-chapter page breaks...")
for i, p in enumerate(doc.paragraphs):
    # Only Chapter 1 to 10 headings and preliminary title headings should have page_break_before
    is_chapter_title = (
        p.text.startswith('CHAPTER ') or 
        p.text in ['BONAFIDE CERTIFICATE', 'CANDIDATE DECLARATION', 'ACKNOWLEDGEMENT', 'ABSTRACT', 'TABLE OF CONTENTS']
    )
    
    if not is_chapter_title:
        # Clear page_break_before from all subheadings and normal paragraphs
        p.paragraph_format.page_break_before = False
    else:
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True

    # Remove any manual page breaks in runs (<w:br w:type="page"/>) inside paragraphs that are not chapter boundaries
    if not is_chapter_title:
        for r in p.runs:
            for br in r._element.xpath('.//w:br[@w:type="page"]'):
                r._element.remove(br)

# ==============================================================================
# 3. EXECUTIVE TYPOGRAPHY & TEXT ALIGNMENT
# ==============================================================================
print("3. Applying executive academic typography & justified alignment...")
for p in doc.paragraphs:
    # Skip preliminary title page elements
    if p.text in ['A MAJOR PROJECT REPORT ON', 'AI INTERVIEW ANALYZER', 'AN AUTOMATED MULTIMODAL TECHNICAL INTERVIEW EVALUATION & SCORING SYSTEM']:
        continue
        
    style_name = p.style.name
    
    # Headings
    if p.text.startswith('CHAPTER '):
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(16)
            r.font.bold = True
            r.font.color.rgb = RGBColor(15, 43, 92)  # Oxford Navy
            
    elif style_name == 'Heading 1':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if p.text in ['BONAFIDE CERTIFICATE', 'CANDIDATE DECLARATION', 'ACKNOWLEDGEMENT', 'ABSTRACT', 'TABLE OF CONTENTS'] else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.page_break_before = True
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(16)
            r.font.bold = True
            r.font.color.rgb = RGBColor(15, 43, 92)
            
    elif style_name == 'Heading 2':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.page_break_before = False
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(12.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(2, 132, 199)  # Sapphire Blue
            
    elif style_name == 'Heading 3':
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.page_break_before = False
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(11)
            r.font.bold = True
            r.font.color.rgb = RGBColor(30, 41, 59)  # Slate
            
    elif p.text.startswith('Table '):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(9.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(15, 23, 42)
            
    elif p.text.startswith('Figure '):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = False
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(8)
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(9.0)
            r.font.italic = True
            r.font.color.rgb = RGBColor(71, 85, 105)
            
    elif bool(p._element.xpath('.//a:blip')):
        # Image paragraph
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        
    elif style_name == 'List Bullet' or p.text.strip().startswith('•'):
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(10.5)
            r.font.color.rgb = RGBColor(30, 41, 59)
            
    else:
        # Standard Body Copy: JUSTIFIED, 10.5pt, 1.15 line spacing, 4pt space after
        if len(p.text.strip()) > 60:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        for r in p.runs:
            r.font.name = 'Calibri'
            r.font.size = Pt(10.5)
            r.font.color.rgb = RGBColor(30, 41, 59)

# ==============================================================================
# 4. TABLE POLISH (cantSplit, tblHeader, Oxford Navy Header, Compact Cells)
# ==============================================================================
print("4. Applying master table styling...")
for t_idx, table in enumerate(doc.tables):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # tblHeader on row 0
    trPr0 = table.rows[0]._tr.get_or_add_trPr()
    if trPr0.find(qn('w:tblHeader')) is None:
        trPr0.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
    # cantSplit on every row
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is None:
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    # Format Header Row (Oxford Navy)
    for cell in table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="0F2B5C"/>')
        old_shd = tcPr.find(qn('w:shd'))
        if old_shd is not None:
            tcPr.remove(old_shd)
        tcPr.append(shd)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(8.5 if t_idx != 0 else 9.5)
                r.font.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                
    # Format Data Rows
    for r_idx, row in enumerate(table.rows[1:], 1):
        bg = 'F8FAFC' if r_idx % 2 == 1 else 'FFFFFF'
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>')
            old_shd = tcPr.find(qn('w:shd'))
            if old_shd is not None:
                tcPr.remove(old_shd)
            tcPr.append(shd)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                for r in p.runs:
                    r.font.name = 'Calibri'
                    r.font.size = Pt(8.5 if t_idx != 0 else 9.5)
                    r.font.color.rgb = RGBColor(30, 41, 59)

doc.save('Documentation_Final_Audit/Final_Verified_Report.docx')
print("Successfully generated executive polished report: Documentation_Final_Audit/Final_Verified_Report.docx")
