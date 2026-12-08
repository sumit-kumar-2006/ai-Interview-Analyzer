"""
Builds reports/AI_Interview_Analyzer_Final_Report.docx using python-docx,
updates all Word fields (PAGEREF for TOC/LOF/LOT with Sign column + PAGE) via MS Word COM,
exports reports/AI_Interview_Analyzer_Final_Report.pdf, and renders every page to PNG.
"""

import json
import re
from pathlib import Path
from typing import List, Tuple

import pandas as pd
import yaml
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
METRICS_JSON = ROOT / "reports" / "metrics.json"
DATA_DICT_CSV = ROOT / "reports" / "data_dictionary.csv"
COMP_CSV = ROOT / "reports" / "model_comparison.csv"
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
DIFF_YAML = ROOT / "config" / "difficulty_mix.yaml"
FIG_DIR = ROOT / "reports" / "figures"
SHOT_DIR = ROOT / "reports" / "screenshots"
OUT_DOCX = ROOT / "reports" / "AI_Interview_Analyzer_Final_Report.docx"
OUT_PDF = ROOT / "reports" / "AI_Interview_Analyzer_Final_Report.pdf"
PREVIEW_DIR = ROOT / "reports" / "page_previews"

PRINT_W_CM = 14.65  # A4 (21.0) - Left 1.5" (3.81) - Right 1.0" (2.54)


def set_run_font(run, size_pt=12, bold=False, italic=False, color_rgb=(0, 0, 0), font_name="Times New Roman"):
    run.font.name = font_name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rFonts.attrib:
            del rFonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), font_name)
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(*color_rgb)


def add_field(paragraph, field_text: str, size_pt=10, bold=False, italic=False):
    r_b = paragraph.add_run()
    set_run_font(r_b, size_pt=size_pt, bold=bold, italic=italic)
    fb = OxmlElement("w:fldChar")
    fb.set(qn("w:fldCharType"), "begin")
    r_b._r.append(fb)

    r_i = paragraph.add_run()
    set_run_font(r_i, size_pt=size_pt, bold=bold, italic=italic)
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {field_text} "
    r_i._r.append(it)

    r_s = paragraph.add_run()
    set_run_font(r_s, size_pt=size_pt, bold=bold, italic=italic)
    fs = OxmlElement("w:fldChar")
    fs.set(qn("w:fldCharType"), "separate")
    r_s._r.append(fs)

    r_v = paragraph.add_run("1")
    set_run_font(r_v, size_pt=size_pt, bold=bold, italic=italic)

    r_e = paragraph.add_run()
    set_run_font(r_e, size_pt=size_pt, bold=bold, italic=italic)
    fe = OxmlElement("w:fldChar")
    fe.set(qn("w:fldCharType"), "end")
    r_e._r.append(fe)


_BM_COUNTER = 0


def add_bookmark(paragraph, name: str):
    global _BM_COUNTER
    _BM_COUNTER += 1
    bm_id = str(_BM_COUNTER)
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), bm_id)
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), bm_id)
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def configure_styles(doc: Document):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts")) or OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Times New Roman")
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for style_name, sz, pb in [("Heading 1", 16, True), ("Heading 2", 14, False), ("Heading 3", 12, False)]:
        st = doc.styles[style_name]
        st.font.name = "Times New Roman"
        srPr = st.element.get_or_add_rPr()
        srF = srPr.find(qn("w:rFonts"))
        if srF is None:
            srF = OxmlElement("w:rFonts")
            srPr.insert(0, srF)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if qn(attr) in srF.attrib:
                del srF.attrib[qn(attr)]
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            srF.set(qn(attr), "Times New Roman")
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.page_break_before = pb
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.space_before = Pt(10 if sz == 16 else 8)
        st.paragraph_format.space_after = Pt(5)
        st.paragraph_format.line_spacing = 1.15

    for ls in ("List Bullet", "List Number"):
        st = doc.styles[ls]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def apply_a4_and_chrome(section, page_num_fmt: str = "decimal", restart_at: int | None = None, link_prev: bool = False):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)

    pg_num_type = section._sectPr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        section._sectPr.append(pg_num_type)
    pg_num_type.set(qn("w:fmt"), page_num_fmt)
    if restart_at is not None:
        pg_num_type.set(qn("w:start"), str(restart_at))

    hdr = section.header
    hdr.is_linked_to_previous = link_prev
    if not link_prev:
        hp0 = hdr.paragraphs[0]
        hp0.paragraph_format.space_before = Pt(0)
        hp0.paragraph_format.space_after = Pt(0)
        htbl = hdr.add_table(rows=1, cols=2, width=Cm(PRINT_W_CM))
        htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        htbl.autofit = False
        htbl._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:top w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
            '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
            '</w:tblBorders>'
        ))
        htbl.rows[0].cells[0].width = Cm(7.15)
        htbl.rows[0].cells[1].width = Cm(7.50)
        p_hl = htbl.rows[0].cells[0].paragraphs[0]
        p_hl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_hl.paragraph_format.space_after = Pt(2)
        set_run_font(p_hl.add_run("AI Interview Analyzer"), size_pt=9.5, italic=True, color_rgb=(71, 85, 105))
        p_hr = htbl.rows[0].cells[1].paragraphs[0]
        p_hr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_hr.paragraph_format.space_after = Pt(2)
        set_run_font(p_hr.add_run("Navgujarat BCA College, Gandhinagar"), size_pt=9.5, italic=True, color_rgb=(71, 85, 105))

    ftr = section.footer
    ftr.is_linked_to_previous = link_prev
    if not link_prev:
        fp0 = ftr.paragraphs[0]
        fp0.paragraph_format.space_before = Pt(0)
        fp0.paragraph_format.space_after = Pt(0)
        ftbl = ftr.add_table(rows=1, cols=2, width=Cm(PRINT_W_CM))
        ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        ftbl.autofit = False
        ftbl._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
            '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
            '</w:tblBorders>'
        ))
        ftbl.rows[0].cells[0].width = Cm(11.65)
        ftbl.rows[0].cells[1].width = Cm(3.00)
        p_fl = ftbl.rows[0].cells[0].paragraphs[0]
        p_fl.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_fl.paragraph_format.space_before = Pt(2)
        set_run_font(p_fl.add_run("BCA (Hons.) — Machine Learning System Design & Implementation"), size_pt=9.5, italic=True, color_rgb=(71, 85, 105))
        p_fr = ftbl.rows[0].cells[1].paragraphs[0]
        p_fr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_fr.paragraph_format.space_before = Pt(2)
        set_run_font(p_fr.add_run("Page "), size_pt=9.5, italic=True, color_rgb=(71, 85, 105))
        add_field(p_fr, "PAGE", size_pt=9.5, italic=True)


def build_doc():
    m = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    dd = pd.read_csv(DATA_DICT_CSV)
    comp = pd.read_csv(COMP_CSV)
    clean_df = pd.read_csv(CLEAN_CSV)
    diff_cfg = yaml.safe_load(DIFF_YAML.read_text(encoding="utf-8")) or {}

    db = m["db_counts"]
    ds = m["dataset"]
    p4 = m["phase4_model_building"]
    p5 = m["phase5_advanced_pattern_discovery"]
    st = m["sentence_transformer_evaluator"]
    uci = m["public_benchmark_uci_sms"]
    s2 = m["stage2_deep_checks"]

    lr_row = next(x for x in p4["models"] if x["model"] == p4["best_model_by_val_macro_f1"])
    svm_row = next(x for x in p4["models"] if "SVM" in x["model"])
    dt_row = next(x for x in p4["models"] if "Decision Tree" in x["model"])
    nb_row = next(x for x in p4["models"] if "Naive Bayes" in x["model"])
    maj_row = next(x for x in p4["models"] if x["model"] == "Majority Baseline")
    bp_raw = lr_row["best_params"]
    bp_dict = json.loads(bp_raw) if isinstance(bp_raw, str) else bp_raw
    best_c = bp_dict.get("clf__C", 1.0)
    st_test = st["test_metrics"]
    st_val = st["val_metrics"]
    mmr = p5["mmr_diversity_experiment"]

    clean_df["q_words"] = clean_df["question"].astype(str).str.split().str.len()
    clean_df["q_chars"] = clean_df["question"].astype(str).str.len()
    clean_df["a_words"] = clean_df["ideal_answer"].astype(str).str.split().str.len()
    clean_df["a_chars"] = clean_df["ideal_answer"].astype(str).str.len()
    clean_df["diff_num"] = clean_df["weak_difficulty"].map({"easy": 0, "medium": 1, "hard": 2})
    biv = clean_df.groupby("weak_difficulty")[["q_chars", "q_words", "a_words"]].mean()
    corr = clean_df[["q_words", "q_chars", "a_words", "a_chars", "diff_num"]].corr()
    n_total = ds["clean_unique_count"]
    n_test = ds["splits"]["test"]
    n_train = ds["splits"]["train"]
    n_val = ds["splits"]["val"]
    n_pytest = 136

    doc = Document()
    configure_styles(doc)

    # Track entries for 4-col TOC, LOF, LOT with Sign column
    toc_entries: List[Tuple[str, str, str, bool]] = []  # (sr, title, bm_name_or_fixed, is_bold)
    lof_entries: List[Tuple[str, str, str]] = []
    lot_entries: List[Tuple[str, str, str]] = []
    chap_state = {"id": "0", "fig": 0}

    def add_body(*args):
        text = args[-1]
        p = doc.add_paragraph(text)
        p.style = doc.styles["Normal"]
        return p

    def add_bullet(*args):
        lead, body = args[-2], args[-1]
        p = doc.add_paragraph(style="List Bullet")
        r1 = p.add_run(lead)
        set_run_font(r1, size_pt=12, bold=True)
        r2 = p.add_run(body)
        set_run_font(r2, size_pt=12)
        return p

    def add_h1(title: str, sr: str = "", page_break: bool = True):
        if sr:
            chap_state["id"] = sr
            chap_state["fig"] = 0
        p = doc.add_paragraph(title, style="Heading 1")
        if not page_break:
            p.paragraph_format.page_break_before = False
        bm = f"_Toc_{len(toc_entries)+1}"
        add_bookmark(p, bm)
        toc_entries.append((sr, title, bm, True))
        return p

    def add_h2(title: str):
        p = doc.add_paragraph(title, style="Heading 2")
        bm = f"_Sec_{len(toc_entries)+1}"
        add_bookmark(p, bm)
        toc_entries.append(("", f"    {title}", bm, False))
        return p

    def add_code_block(*args):
        code_text = args[-1]
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        cell = tbl.cell(0, 0)
        cell.width = Cm(PRINT_W_CM)
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>'))
        tcPr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:left w:val="single" w:sz="12" w:space="0" w:color="1B365D"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '</w:tcBorders>'
        ))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.08
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        set_run_font(p.add_run(code_text.strip()), size_pt=8.5, font_name="Consolas", color_rgb=(15, 23, 42))
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(4)

    def add_figure(*args, **kwargs):
        # Accept (doc, path, cap, w) or (doc, path, fig_id, cap, w)
        a = list(args[1:]) if not isinstance(args[0], Path) else list(args)
        img_path = a[0]
        if len(a) >= 3 and isinstance(a[1], str) and isinstance(a[2], str):
            fig_id, caption = a[1], a[2]
            width_cm = a[3] if len(a) > 3 else kwargs.get("width_cm", 14.0)
        else:
            chap_state["fig"] += 1
            fig_id = f"{chap_state['id']}.{chap_state['fig']}"
            caption = a[1]
            width_cm = a[2] if len(a) > 2 else kwargs.get("width_cm", 14.0)
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(5)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(str(img_path), width=Cm(min(width_cm, PRINT_W_CM)))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.line_spacing = 1.15
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(7)
        bm = f"_Fig_{fig_id.replace('.', '_')}"
        add_bookmark(p_cap, bm)
        set_run_font(p_cap.add_run(f"Figure {fig_id}: "), size_pt=10.5, bold=True, italic=True, color_rgb=(30, 41, 59))
        set_run_font(p_cap.add_run(caption), size_pt=10.5, italic=True, color_rgb=(30, 41, 59))
        lof_entries.append((f"Figure {fig_id}", caption, bm))

    def add_styled_table(*args, **kwargs):
        if not isinstance(args[0], str):
            tab_id, caption, headers, rows, col_widths_cm = args[1], args[2], args[3], args[4], args[5]
            font_pt = args[6] if len(args) > 6 else kwargs.get("font_pt", 10)
        else:
            tab_id, caption, headers, rows, col_widths_cm = args[0], args[1], args[2], args[3], args[4]
            font_pt = args[5] if len(args) > 5 else kwargs.get("font_pt", 10)
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.line_spacing = 1.15
        p_cap.paragraph_format.space_before = Pt(6)
        p_cap.paragraph_format.space_after = Pt(3)
        p_cap.paragraph_format.keep_with_next = True
        bm = f"_Tab_{tab_id.replace('.', '_')}"
        add_bookmark(p_cap, bm)
        set_run_font(p_cap.add_run(f"Table {tab_id}: "), size_pt=10.5, bold=True, italic=True, color_rgb=(30, 41, 59))
        set_run_font(p_cap.add_run(caption), size_pt=10.5, italic=True, color_rgb=(30, 41, 59))
        lot_entries.append((f"Table {tab_id}", caption, bm))

        tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '</w:tblBorders>'
        ))

        def style_row(row_obj, vals, is_header=False, alt=False, is_last_row=False):
            trPr = row_obj._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            if is_header:
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            for idx, val in enumerate(vals):
                cell = row_obj.cells[idx]
                cell.width = Cm(col_widths_cm[idx])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                tcPr = cell._tc.get_or_add_tcPr()
                if is_header:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B365D"/>'))
                elif alt:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
                tcPr.append(parse_xml(
                    f'<w:tcMar {nsdecls("w")}>'
                    '<w:top w:w="55" w:type="dxa"/><w:bottom w:w="55" w:type="dxa"/>'
                    '<w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/>'
                    '</w:tcMar>'
                ))
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                if is_header or (len(rows) <= 13 and not is_last_row):
                    p.paragraph_format.keep_with_next = True
                set_run_font(p.add_run(str(val)), size_pt=font_pt, bold=is_header, color_rgb=(255, 255, 255) if is_header else (0, 0, 0))

        style_row(tbl.rows[0], headers, is_header=True)
        for i, r_vals in enumerate(rows):
            style_row(tbl.rows[i + 1], r_vals, is_header=False, alt=(i % 2 == 1), is_last_row=(i == len(rows) - 1))
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 1.0
        set_run_font(sp.add_run(""), size_pt=2)

    # =========================================================================
    # SECTION 1: FRONT MATTER (Roman numerals starting at iv after 3 pasted pages)
    # =========================================================================
    apply_a4_and_chrome(doc.sections[0], page_num_fmt="lowerRoman", restart_at=4, link_prev=False)

    # ABSTRACT (no citations inside abstract!)
    add_h1("ABSTRACT", sr="", page_break=False)
    add_body(doc,
        "Technical interviews test how well a student understands computer science concepts and explains them clearly. "
        "Manual mock interviews are hard to scale, while simple quiz tools only check exact words or multiple-choice options. "
        "AI Interview Analyzer is a web-based technical interview practice and evaluation system built with FastAPI, SQLAlchemy, "
        "MySQL/SQLite, Vanilla JavaScript, scikit-learn, and Sentence Transformers."
    )
    add_body(doc,
        f"The system uses a curated corpus of {ds['raw_original_count']:,} technical question-answer pairs. After removing "
        f"near-duplicate, incomplete, and template-noise records during dataset auditing, "
        f"{ds['clean_unique_count']:,} clean active questions remain. These were split into disjoint Train ({ds['splits']['train']:,}), "
        f"Validation ({ds['splits']['val']:,}), and Test ({ds['splits']['test']:,}) sets. Five classical models and a Majority Baseline "
        f"were trained to predict rule-based difficulty labels. Selected by validation macro-F1 ({lr_row['val_macro_f1']:.4f}), Logistic "
        f"Regression (C={best_c}) reached {lr_row['test_accuracy']*100:.2f}% test accuracy, {lr_row['test_macro_f1']:.4f} macro-F1, and "
        f"{lr_row['test_macro_roc_auc']:.4f} macro ROC-AUC."
    )
    add_body(doc,
        f"For answer evaluation, a cached SentenceTransformer ('{st['model_name']}') computes cosine similarity between the student's "
        f"answer and the reference answer. Scores map into Full (>= 0.85), Partial (0.60 to 0.85), and Low (< 0.60) bands, protected by "
        f"7 anti-gaming guards. Across 200 simulated sessions, Maximal Marginal Relevance (MMR) reduced redundancy by "
        f"{mmr['redundancy_reduction_vs_topk_pct']:.2f}% compared with Top-K relevance ranking alone. All {n_pytest} automated tests pass, and "
        f"database checks confirm {db['users_total']} registered accounts, {db['interviews_total']} interview sessions, and "
        f"{db['questions_active']:,} active questions."
    )
    p_kw = doc.add_paragraph()
    set_run_font(p_kw.add_run("Keywords: "), size_pt=12, bold=True)
    set_run_font(p_kw.add_run("Technical Interview Evaluation, Sentence Transformers, Logistic Regression, TF-IDF, MMR, K-Means, FastAPI."), size_pt=12, italic=True)

    # INDEX PLACEHOLDERS (Populated cleanly after all sections are built!)
    doc.add_page_break()
    p_toc_h = doc.add_paragraph("INDEX (TABLE OF CONTENTS)", style="Heading 1")
    p_toc_h.paragraph_format.page_break_before = False
    toc_placeholder = doc.add_paragraph()

    doc.add_page_break()
    p_lof_h = doc.add_paragraph("LIST OF FIGURES", style="Heading 1")
    p_lof_h.paragraph_format.page_break_before = False
    lof_placeholder = doc.add_paragraph()

    doc.add_page_break()
    p_lot_h = doc.add_paragraph("LIST OF TABLES", style="Heading 1")
    p_lot_h.paragraph_format.page_break_before = False
    lot_placeholder = doc.add_paragraph()

    # =========================================================================
    # SECTION 2: MAIN BODY (Arabic numerals starting at 1)
    # =========================================================================
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_a4_and_chrome(sec2, page_num_fmt="decimal", restart_at=1, link_prev=False)

    # CHAPTER 1: INTRODUCTION
    add_h1("CHAPTER 1: INTRODUCTION", sr="1")
    add_h2("1.1 Overview")
    add_body(doc,
        "Campus placements test how clearly students understand core subjects such as databases, operating systems, computer networks, "
        "and web engineering. AI Interview Analyzer is a full-stack web platform that automates technical interview practice. It selects "
        "balanced questions, checks microphone and camera readiness, transcribes spoken answers locally using faster-whisper [11], scores "
        "answers semantically with Sentence Transformers [1, 2], and provides an Admin panel for live monitoring."
    )

    add_h2("1.2 Problem Definition")
    add_body(doc,
        "Existing practice tools face four clear problems. First, static question PDFs do not evaluate answers. Second, exact-keyword "
        "graders fail when a student writes a correct answer using different words. Third, random question picking repeats similar topics "
        "and ignores difficulty balance. Fourth, many prototype ML projects hide data leakage, synthetic test inflation, or old dummy data "
        "in the database. This project solves all four issues with a clean, reproducible design."
    )

    add_h2("1.3 Existing Systems Comparison")
    add_body(doc,
        "Table 1.1 compares popular coding and interview platforms—such as LeetCode [12], HackerRank [13], and generic LLM chat tools—with "
        "AI Interview Analyzer."
    )
    add_styled_table("1.1", "Comparison of Existing Platforms vs. AI Interview Analyzer",
        ["Feature", "LeetCode / HackerRank [13, 14]", "Generic LLM Wrappers", "AI Interview Analyzer"],
        [
            ["Primary Focus", "Coding & MCQ tests", "Open chat prompts", "Conceptual technical Q&A"],
            ["Answer Evaluation", "Unit test pass/fail", "Cloud LLM (opaque cost)", "Local all-MiniLM-L6-v2 + 7 guards"],
            ["Question Selection", "Manual topic filters", "LLM prompt output", "Difficulty mix + MMR + history"],
            ["Reproducibility", "Static test suites", "Non-deterministic", "Fixed seed=42 + local execution"],
            ["Admin Governance", "Enterprise SaaS only", "Limited API logs", "RBAC, live DB stats & audit_logs"],
        ],
        [3.1, 3.8, 3.6, 4.15], font_pt=10
    )

    add_h2("1.4 Objectives of the Project")
    for lead, desc in [
        ("Clean Technical Question Bank: ", f"Remove near-duplicates from {ds['raw_original_count']:,} records to keep {ds['clean_unique_count']:,} unique questions with zero train-test overlap."),
        ("Semantic Answer Evaluation: ", "Use cached all-MiniLM-L6-v2 embeddings [1, 2] with configurable thresholds and 7 anti-gaming edge guards."),
        ("Difficulty-Based Question Selection: ", "Balance Easy, Medium, and Hard questions with role/skill filters, MMR diversity [4], and no-repeat history."),
        ("Multi-Model Classification Study: ", "Train and compare five scikit-learn classifiers [3] using 5-fold StratifiedKFold GridSearchCV."),
        ("Strong Project Governance: ", "Keep all metrics in one JSON file (reports/metrics.json), purge test records, and verify everything with pytest."),
    ]:
        add_bullet(lead, desc)

    add_h2("1.5 Scope of the System")
    add_body(doc,
        "The system is strictly Technical-Only. Non-technical behavioral and mixed modes were removed from the active user interface and "
        "question selection pipeline so every module focuses on verified technical concepts."
    )

    add_h2("1.6 Hardware and Software Requirements")
    add_body(doc,
        "Table 1.2 lists the verified hardware and software environment pinned in requirements.txt and requirements-ml.txt."
    )
    add_styled_table("1.2", "Hardware and Software Requirements (with Pinned Versions)",
        ["Category", "Component & Version", "Role in System"],
        [
            ["Hardware", "x86_64 CPU, >= 8 GB RAM, Mic & Webcam", "Local inference, WebRTC device check"],
            ["Runtime", "Python 3.11 (venv), Node.js", "Backend API & JS syntax verification"],
            ["Web & DB", "FastAPI [8], SQLAlchemy [9], MySQL 8.0 / SQLite", "REST API (62 routes) & database"],
            ["ML & NLP", "scikit-learn 1.9.0 [3], sentence-transformers 5.7.0 [1]", "Classification & semantic scoring"],
            ["Deep Learning", "torch 2.13.0, transformers 5.15.0, faster-whisper 1.2.1 [11]", "MiniLM embeddings & local ASR"],
            ["Plots & Docs", "matplotlib 3.11.1 [5], seaborn [6], python-docx", "300-DPI charts & Word/PDF report"],
        ],
        [2.6, 6.4, 5.65], font_pt=9.5
    )

    # CHAPTER 2: DATASET SELECTION
    add_h1("CHAPTER 2: DATASET SELECTION", sr="2")
    add_h2("2.1 Dataset Source and Selection")
    add_body(doc,
        "The question bank is built strictly from public technical interview datasets on Hugging Face (full selection log in data/audit/dataset_selection.md). "
        "Five candidate datasets were evaluated: (1) Vineeshsuiii/Software_Engineering_interview_datasets [21] (accepted: 1,341 unique questions with Correctness == 'Correct'), "
        "(2) shimogerald/interview-coach-dataset [22] (accepted: 1,227 technical coach Q&A pairs, MIT license), "
        "(3) juasdexter/interview_questions [23] (accepted: 602 Java/PHP/Magento Q&A pairs, Apache-2.0 license), "
        "(4) ali-alkhars/interviews (rejected: 2,292 chat-style prompts with no reference answers and heavy behavioral filler), and "
        "(5) syedmharis/software-engineering-interview-questions-dataset on Kaggle (not used: unavailable without Kaggle API credentials, HTTP 404). "
        "Appendix B also tests our ML pipeline on the public UCI SMS Spam Collection dataset [14]."
    )

    add_h2("2.2 Question Quality Audit, Deduplication, and Rule-Based Role Tagging")
    add_body(doc,
        f"From the {ds['raw_original_count']:,} raw accepted rows across the 3 Hugging Face datasets, scripts/build_external_dataset.py removed "
        f"6 empty/null-answer rows and {ds['near_duplicates_removed']} exact or near-duplicate questions (TF-IDF cosine >= 0.85, including cross-dataset duplicates), "
        f"logging every decision in data/audit/question_audit.csv. This left {ds['clean_unique_count']:,} clean technical questions across 13 columns, "
        f"split into Train ({ds['splits']['train']:,}), Validation ({ds['splits']['val']:,}), and Test ({ds['splits']['test']:,}) with seed=42. "
        f"Because source datasets did not share a unified taxonomy, role, domain, and primary skill tags were assigned using simple documented keyword rules "
        f"in config/taxonomy_rules.yaml. Table 2.1 shows the resulting distribution across the single official 6-role list used in the UI, MySQL, and this report."
    )
    add_styled_table("2.1", "Clean Question Counts Across the 6 Official UI / DB Roles (Rule-Tagged)",
        ["Official UI / DB Role", "Primary Source Coverage", "Clean Question Count"],
        [
            ["Software Engineer", "Core CS, OOP, DSA, System Design (fallback)", str(ds["role_counts"]["Software Engineer"])],
            ["Backend Developer", "SQL, APIs, Java, PHP, Microservices", str(ds["role_counts"]["Backend Developer"])],
            ["DevOps Engineer", "Docker, Kubernetes, CI/CD, Cloud, Linux", str(ds["role_counts"]["DevOps Engineer"])],
            ["Data Scientist", "ML, Deep Learning, LLMs, Statistics, Pandas", str(ds["role_counts"]["Data Scientist"])],
            ["Full Stack Developer", "HTTP, CORS, WebSockets, Caching, Sessions", str(ds["role_counts"]["Full Stack Developer"])],
            ["Frontend Developer", "HTML, CSS, JavaScript, React, DOM, UI", str(ds["role_counts"]["Frontend Developer"])],
        ],
        [4.4, 6.25, 4.0], font_pt=9.5
    )

    add_h2("2.3 Complete Data Dictionary (All 13 Columns)")
    dd_rows = [[str(r["name"]), str(r["dtype"]), str(r["description"]), str(r["example"])[:40], f"{r['missing_pct']}%"] for _, r in dd.iterrows()]
    add_styled_table("2.2", "Complete Data Dictionary for clean_technical_dataset.csv (13 Columns)",
        ["Column Name", "Dtype", "Description", "Example Value", "Missing %"],
        dd_rows, [2.8, 1.4, 5.2, 3.65, 1.6], font_pt=9
    )

    add_h2("2.4 Target Variables and Weak-Label Heuristic")
    add_body(doc,
        f"The dataset has two targets: weak_difficulty (easy={ds['class_counts']['easy']}, medium={ds['class_counts']['medium']}, "
        f"hard={ds['class_counts']['hard']}) and semantic answer similarity against ideal_answer. In simple words, all difficulty labels are "
        f"rule-based weak labels (is_weak_label=True) created automatically from keyword lists, question character length (>= 44 and >= 65), and "
        f"multi-part connectors ('and', 'vs', 'compare') rather than human annotators. The full heuristic pseudocode is given in Appendix A.1."
    )

    add_h2("2.5 Heuristic Error Audit (Author's Assessment)")
    add_body(doc,
        "Table 2.3 lists 10 real questions from the new dataset where the rule-based weak_difficulty label disagrees with expected conceptual "
        "difficulty. Short definition questions with advanced keywords are often labeled 'hard', while multi-part questions without hard keywords are labeled 'easy'."
    )
    add_styled_table("2.3", "Author's Assessment: Sample Heuristic Discrepancies in clean_technical_dataset.csv",
        ["Question ID", "Stored Label", "Words", "Question Text"],
        [
            ["ext_vineesh_se_74fdf204cf8e2e", "hard", "5", "What is round-robin load balancing?"],
            ["ext_vineesh_se_da0f07a267fabe", "hard", "6", "What are some common sharding strategies?"],
            ["ext_vineesh_se_aa310f40c0e0b4", "hard", "7", "How does CQRS improve performance in microservices?"],
            ["ext_vineesh_se_4734d4317bc987", "hard", "5", "What is Zero Trust Architecture?"],
            ["ext_vineesh_se_baf33ff7f09a38", "hard", "7", "What are the principles behind Service-Oriented Architecture?"],
            ["ext_vineesh_se_6d2121a9bc5ab2", "easy", "9", "What is SQL Injection, and why is it dangerous?"],
            ["ext_vineesh_se_4310d7ba4372a4", "easy", "9", "What is a use case for Redis' sorted sets?"],
            ["ext_vineesh_se_f5cb5f5d12e9d9", "easy", "10", "What is a major advantage of using iteration over recursion?"],
            ["ext_vineesh_se_992eea8e8654bc", "easy", "10", "What is SQL injection and how can it be prevented?"],
            ["ext_vineesh_se_f917418370aad5", "easy", "9", "How would you delete a word from a trie?"],
        ],
        [5.5, 1.8, 1.3, 6.05], font_pt=9.0
    )

    # CHAPTER 3: DATA PREPROCESSING
    add_h1("CHAPTER 3: DATA PREPROCESSING", sr="3")
    add_h2("3.1 Text Normalization and Skill Standardization")
    add_body(doc,
        "Text normalization in ml/ml_pipeline/text_utils.py cleans Unicode characters, converts text to lowercase, and collapses extra spaces. "
        "Skill aliases (such as 'HTML5' to 'HTML' and 'CSS3' to 'CSS') are standardized using config/skill_synonyms.yaml so candidate resumes "
        "and question tags match consistently."
    )

    add_h2("3.2 Near-Duplicate Removal, Missing Values, and Outliers")
    add_body(doc,
        f"Pairwise TF-IDF cosine similarity [15] was computed across all {ds['raw_original_count']:,} raw questions before splitting. Any cluster "
        f"with cosine >= 0.85 kept one representative, deactivating {ds['near_duplicates_removed']} near-duplicates in MySQL (is_active=0). "
        f"Cross-split maximum TF-IDF similarity remains below 0.85 across all pairs (train-val: "
        f"{ds['max_cross_split_tfidf_cosine_train_fit']['train_val']}, train-test: "
        f"{ds['max_cross_split_tfidf_cosine_train_fit']['train_test']}, val-test: "
        f"{ds['max_cross_split_tfidf_cosine_train_fit']['val_test']}). Table 3.1 summarizes missing value and IQR outlier checks."
    )
    iqr = ds["outliers_iqr"]
    add_styled_table("3.1", f"Missing Values and IQR Outlier Summary (N = {n_total:,})",
        ["Feature", "Missing Count", "Missing %", "IQR Lower / Upper Fence", "Outliers (%)"],
        [
            ["question_id / text / labels", "0", "0.0%", "Categorical / Text", "0 (0.0%)"],
            ["Question Word Count", "0", "0.0%", f"{iqr['q_words']['lower_fence']} / {iqr['q_words']['upper_fence']}", f"{iqr['q_words']['outlier_count']} ({iqr['q_words']['outlier_pct']}%)"],
            ["Question Char Length", "0", "0.0%", f"{iqr['q_chars']['lower_fence']} / {iqr['q_chars']['upper_fence']}", f"{iqr['q_chars']['outlier_count']} ({iqr['q_chars']['outlier_pct']}%)"],
            ["Ideal Answer Word Count", "0", "0.0%", f"{iqr['a_words']['lower_fence']} / {iqr['a_words']['upper_fence']}", f"{iqr['a_words']['outlier_count']} ({iqr['a_words']['outlier_pct']}%)"],
            ["Ideal Answer Char Length", "0", "0.0%", f"{iqr['a_chars']['lower_fence']} / {iqr['a_chars']['upper_fence']}", f"{iqr['a_chars']['outlier_count']} ({iqr['a_chars']['outlier_pct']}%)"],
        ],
        [4.2, 2.2, 1.8, 3.6, 2.85], font_pt=9.5
    )

    add_h2("3.3 Leakage-Free Pipeline Vectorization")
    add_body(doc,
        "Every classifier uses TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True) inside a scikit-learn Pipeline [3]. "
        "The vectorizer is fitted strictly on training folds so validation and test text never leak into IDF weights."
    )
    add_code_block(doc, """
# Leakage-free TF-IDF Pipeline (scripts/phase4_train_and_compare.py)
pipe = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=8000,
                              sublinear_tf=True, lowercase=True, strip_accents="unicode")),
    ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=42)),
])
gs = GridSearchCV(pipe, param_grid={"clf__C": [0.5, 1.0, 2.0, 4.0, 8.0]}, cv=cv, scoring="f1_macro")
gs.fit(X_train, y_train)
""")

    # CHAPTER 4: EDA
    add_h1("CHAPTER 4: EXPLORATORY DATA ANALYSIS (EDA)", sr="4")
    add_h2("4.1 Univariate Analysis")
    add_body(doc,
        f"Across all {ds['clean_unique_count']:,} active questions, class counts are imbalanced: Medium has {ds['class_counts']['medium']} "
        f"({ds['class_counts']['medium']*100.0/n_total:.2f}%), Hard has {ds['class_counts']['hard']} ({ds['class_counts']['hard']*100.0/n_total:.2f}%), "
        f"and Easy has {ds['class_counts']['easy']} ({ds['class_counts']['easy']*100.0/n_total:.2f}%). Software Engineering & Architecture "
        f"({ds['domain_counts']['Software Engineering & Architecture']}) and Cloud & Cybersecurity "
        f"({ds['domain_counts']['Cloud & Cybersecurity']}) are the largest domains, while Data Engineering & Governance "
        f"({ds['domain_counts']['Data Engineering & Governance']}) is the smallest."
    )

    add_h2("4.2 Bivariate Analysis")
    add_body(doc,
        f"Grouping text length by weak_difficulty shows that Easy questions average {biv.loc['easy','q_chars']:.2f} characters "
        f"({biv.loc['easy','q_words']:.2f} words), Medium questions average {biv.loc['medium','q_chars']:.2f} characters "
        f"({biv.loc['medium','q_words']:.2f} words), and Hard questions average {biv.loc['hard','q_chars']:.2f} characters "
        f"({biv.loc['hard','q_words']:.2f} words). Hard answers are also slightly longer ({biv.loc['hard','a_words']:.2f} words "
        f"vs. {biv.loc['easy','a_words']:.2f} words for Easy)."
    )

    add_h2("4.3 Statistical Summary")
    stat_rows = []
    for lbl, col in [("Question Words", "q_words"), ("Question Chars", "q_chars"), ("Ideal Answer Words", "a_words"), ("Ideal Answer Chars", "a_chars")]:
        s = clean_df[col]
        stat_rows.append([
            lbl, f"{s.mean():.2f}", f"{s.std():.2f}", str(int(s.min())),
            f"{s.median():.1f}", str(int(s.max())), f"{ds['skewness'][col]:.4f}",
        ])
    add_styled_table("4.1", f"Full Statistical Summary of Text Length Features (N = {n_total:,})",
        ["Feature", "Mean", "Std Dev", "Min", "Median", "Max", "Skewness"],
        stat_rows, [3.6, 1.7, 1.8, 1.5, 1.8, 1.6, 2.65], font_pt=9.5
    )

    add_h2("4.4 Correlation Analysis")
    add_body(doc,
        f"Pearson correlation confirms strong correlation between word count and character count for questions "
        f"(r = {corr.loc['q_words','q_chars']:.3f}) and answers (r = {corr.loc['a_words','a_chars']:.3f}). "
        f"Question character length correlates moderately with weak_difficulty (r = {corr.loc['q_chars','diff_num']:.3f}), "
        f"followed by question word count (r = {corr.loc['q_words','diff_num']:.3f}) and answer character length "
        f"(r = {corr.loc['a_chars','diff_num']:.3f})."
    )

    # CHAPTER 5: VISUALIZATION
    add_h1("CHAPTER 5: VISUALIZATION USING MATPLOTLIB AND SEABORN", sr="5")
    add_body(doc, "All figures were produced at 300 DPI using Matplotlib [5] and Seaborn [6] with readable fonts (>= 10pt).")
    add_h2("5.1 Domain and Role Distributions")
    add_figure(doc, FIG_DIR / "eda_domain_role_counts.png", f"Distribution of All 10 Technical Domains and 6 Official Job Roles (N = {n_total:,})", 14.2)
    add_body(doc,
        f"Figure 5.1 shows that Software Engineer ({ds['role_counts']['Software Engineer']}) and DevOps Engineer "
        f"({ds['role_counts']['DevOps Engineer']}) hold the largest pools, while Frontend Developer has {ds['role_counts']['Frontend Developer']} questions."
    )

    add_h2("5.2 Length Histograms and Difficulty Boxplots")
    add_figure(doc, FIG_DIR / "eda_distributions.png", "Question & Ideal Answer Word Histograms and Character Length Boxplot by Difficulty", 14.2)
    add_body(doc,
        f"Figure 5.2 illustrates right-skewed question character lengths (skewness {ds['skewness']['q_chars']:.4f}) and higher character medians in the Hard difficulty tier."
    )

    add_h2("5.3 Correlation Heatmap")
    add_figure(doc, FIG_DIR / "eda_correlation_heatmap.png", "Seaborn Pearson Correlation Heatmap Across Length Features and Difficulty", 11.0)
    add_body(doc,
        f"Figure 5.3 confirms that question character length (r = {corr.loc['q_chars','diff_num']:.3f}) has the strongest linear association with weak_difficulty among length features."
    )

    # CHAPTER 6: MODEL EVALUATION AND PERFORMANCE METRICS
    add_h1("CHAPTER 6: MODEL EVALUATION AND PERFORMANCE METRICS", sr="6")
    add_h2("6.1 Problem Formulation and Metrics")
    add_body(doc,
        f"The difficulty prediction task is a 3-class imbalanced classification problem (Easy, Medium, Hard). Because majority-class guessing "
        f"already yields {maj_row['test_accuracy']*100:.2f}% accuracy, Macro-F1 is used as the primary metric alongside Accuracy, Macro Precision, Macro Recall, Confusion Matrices, "
        f"and Macro One-vs-Rest ROC-AUC [7]. Answer evaluation is a semantic similarity task scored from 0 to 100 and banded into Low, Partial, and Full."
    )

    add_h2("6.2 Train-Validation-Test Protocol")
    add_body(doc,
        f"Models were tuned with 5-fold StratifiedKFold GridSearchCV on Train ({ds['splits']['train']:,}), compared on Validation ({ds['splits']['val']:,}) "
        f"to select the winner, and evaluated once on Test ({ds['splits']['test']:,})."
    )

    add_h2("6.3 Sentence Transformer Answer Evaluator, Thresholds, and Fallback")
    add_body(doc,
        f"Candidate answers are scored in backend/app/evaluator.py using cached SentenceTransformer ('{st['model_name']}') cosine similarity [1, 2]. "
        f"If the neural model cannot be loaded (for instance, in an offline test environment), the evaluator gracefully falls back to classical "
        f"TF-IDF cosine plus keyword and length rules, and the UI displays an explicit 'Fallback: Heuristic Mode' badge."
    )
    val_part_cos = st_val["cosine_stats_by_band"]["Partial"]["mean_cosine"]
    test_part_cos = st_test["cosine_stats_by_band"]["Partial"]["mean_cosine"]
    cal_acc = st["test_metrics_val_calibrated"]["band_accuracy"] * 100.0
    add_body(doc,
        f"Because no human-graded short-answer benchmark was used, the evaluator was tested on constructed pairs (not human-graded data). "
        f"Under baseline thresholds (0.85 / 0.60), Partial answers averaged {val_part_cos:.4f} cosine "
        f"on validation and {test_part_cos:.4f} on test, causing Partial recall of {st_test['per_band_metrics']['Partial']['recall']:.4f} and test band accuracy "
        f"of {st_test['band_accuracy']*100:.2f}% (Pearson r = {st_test['pearson_r']:.4f}, Spearman r = {st_test['spearman_r']:.4f}, MAE = {st_test['mae']:.2f}). "
        f"Validation-calibrated thresholds (0.97 / 0.55) reached {cal_acc:.2f}% on these constructed pairs because Full pairs were exact copies (cosine = 1.0). "
        f"Therefore, production keeps 0.85 / 0.60."
    )
    add_figure(doc, FIG_DIR / "st_sanity_check_confusion_matrix.png", "Sentence Transformer Sanity Check (Constructed Pairs: Baseline 0.85/0.60 vs. Calibrated 0.97/0.55)", 14.0)

    sc_rows = []
    for c in s2["scorer_10_cases_constructed"]:
        m_cos = f"{c['minilm_cosine']:.4f}" if c["minilm_cosine"] is not None else "—"
        sc_rows.append([
            str(c["case"]), m_cos, f"{c['tfidf_cosine']:.4f}",
            f"{c['final_score']:.2f}", str(c["grade"] or "Empty"),
        ])
    add_styled_table("6.1", "10-Case Answer Scorer Check on Constructed Pairs (Not Human-Graded Data)",
        ["Test Case", "MiniLM Cosine", "TF-IDF Cosine", "Final Score", "Band"],
        sc_rows, [4.2, 2.6, 2.6, 2.6, 2.65], font_pt=9.5
    )
    add_body(doc,
        "Table 6.1 demonstrates why MiniLM outperforms keyword overlap on paraphrases (0.8886 vs. 0.2822 TF-IDF cosine, scoring 88.86 Full) "
        "while the 7 guards catch copied prompts (10.0), keyword stuffing (0.0), negated answers (0.0), and factual contradictions (35.0)."
    )

    # CHAPTER 7: MODEL BUILDING
    add_h1("CHAPTER 7: MODEL BUILDING", sr="7")
    add_h2("7.1 Five Algorithms and Hyperparameter Tuning")
    add_body(doc,
        "Five classifiers plus a Majority Baseline were trained inside TF-IDF(1,2-gram, max_features=8000) pipelines using 5-fold StratifiedKFold GridSearchCV (seed=42) [3]: "
        "Logistic Regression (C in {0.5, 1, 2, 4, 8}, class_weight='balanced'), Linear SVM (C in {0.25, 0.5, 1, 2, 4}), Multinomial Naive Bayes (alpha in {0.1, 0.25, 0.5, 1, 2}), "
        "KNN with cosine metric (k in {3, 5, 9, 15, 25}), and Decision Tree (max_depth in {10, 20, 40, None}, min_samples_leaf in {1, 3, 5})."
    )

    add_h2("7.2 Model Comparison and Best Model Selection")
    comp_rows = []
    for _, r in comp.iterrows():
        cv_s = f"{r['cv_f1_mean']:.4f} +/- {r['cv_f1_std']:.4f}" if pd.notna(r["cv_f1_mean"]) else "—"
        roc_s = f"{r['test_macro_roc_auc']:.4f}" if pd.notna(r["test_macro_roc_auc"]) else "—"
        comp_rows.append([
            str(r["model"]), cv_s, f"{r['train_accuracy']:.4f}", f"{r['val_macro_f1']:.4f}",
            f"{r['test_accuracy']:.4f}", f"{r['test_precision_macro']:.4f}", f"{r['test_recall_macro']:.4f}",
            f"{r['test_macro_f1']:.4f}", roc_s, f"{r['fit_seconds']:.2f}s",
        ])
    add_styled_table("7.1", f"Multi-Model 5-Fold CV, Validation, and Test Comparison (N_test = {n_test})",
        ["Model", "CV F1", "Train Acc", "Val F1", "Test Acc", "Test Prec", "Test Rec", "Test F1", "ROC-AUC", "Time"],
        comp_rows, [2.7, 2.1, 1.25, 1.2, 1.25, 1.25, 1.25, 1.2, 1.25, 1.2], font_pt=8.5
    )

    ci = p4["best_model_bootstrap_95ci_test"]
    val_diff = lr_row["val_macro_f1"] - svm_row["val_macro_f1"]
    add_body(doc,
        f"Selected by Validation Macro-F1 ({lr_row['val_macro_f1']:.4f}), Logistic Regression (C={best_c}) outperformed Linear SVM ({svm_row['val_macro_f1']:.4f}) by {val_diff:.4f}; "
        f"because this margin is within one CV standard deviation (+/- {lr_row['cv_f1_std']:.4f}), Logistic Regression and Linear SVM are statistically comparable. "
        f"Note that Majority Baseline Validation F1 ({maj_row['val_macro_f1']:.4f}) equals its Test F1 ({maj_row['test_macro_f1']:.4f}) because both splits have "
        f"nearly identical Medium proportions. On test, Logistic Regression achieved "
        f"{lr_row['test_accuracy']*100:.2f}% accuracy (95% CI [{ci['accuracy_95ci'][0]:.4f}, {ci['accuracy_95ci'][1]:.4f}]), {lr_row['test_macro_f1']:.4f} "
        f"macro-F1 (95% CI [{ci['macro_f1_95ci'][0]:.4f}, {ci['macro_f1_95ci'][1]:.4f}]), and {lr_row['test_macro_roc_auc']:.4f} macro ROC-AUC [7]."
    )
    add_body(doc,
        f"Importantly, Logistic Regression exhibits clear overfitting: training accuracy is {lr_row['train_accuracy']:.4f} compared with 5-fold CV Macro-F1 "
        f"of {lr_row['cv_f1_mean']:.4f}, because 8,000 sparse TF-IDF n-grams easily memorize {n_train:,} training prompts (see learning curve in Figure 7.5). "
        f"Table 7.2 reports per-class test metrics for Logistic Regression."
    )
    pc = p4["best_model_per_class_test"]
    add_styled_table("7.2", f"Per-Class Held-Out Test Performance for Logistic Regression (N_test = {n_test})",
        ["Difficulty Class", "Precision", "Recall", "F1-Score", "Support"],
        [
            ["Easy", f"{pc['Easy']['precision']:.4f}", f"{pc['Easy']['recall']:.4f}", f"{pc['Easy']['f1']:.4f}", str(pc['Easy']['support'])],
            ["Medium", f"{pc['Medium']['precision']:.4f}", f"{pc['Medium']['recall']:.4f}", f"{pc['Medium']['f1']:.4f}", str(pc['Medium']['support'])],
            ["Hard", f"{pc['Hard']['precision']:.4f}", f"{pc['Hard']['recall']:.4f}", f"{pc['Hard']['f1']:.4f}", str(pc['Hard']['support'])],
            ["Macro Average", f"{lr_row['test_precision_macro']:.4f}", f"{lr_row['test_recall_macro']:.4f}", f"{lr_row['test_macro_f1']:.4f}", str(n_test)],
        ],
        [3.6, 2.75, 2.75, 2.75, 2.8], font_pt=10
    )

    add_figure(doc, FIG_DIR / "model_comparison.png", "Validation Macro-F1, Test Macro-F1, and Test Accuracy Across All Models", 14.0)
    add_figure(doc, FIG_DIR / "hyperparameter_heatmap.png", "Hyperparameter Grid Tuning (Decision Tree Heatmap & Logistic Regression C Curve)", 14.0)
    add_figure(doc, FIG_DIR / "confusion_matrices_all_models.png", "Per-Model Test Confusion Matrices (Class Order: Easy, Medium, Hard)", 14.2)
    cm_s = p4["cm_error_summary"]
    dt_er = cm_s["Decision Tree"]["easy_recall"] * 100.0
    lr_er = cm_s["Logistic Regression"]["easy_recall"] * 100.0
    lr_mh = cm_s["Logistic Regression"]["medium_to_hard_errors"]
    lr_hm = cm_s["Logistic Regression"]["hard_to_medium_errors"]
    nb_hm = cm_s["Multinomial Naive Bayes"]["hard_to_medium_errors"]
    add_body(doc,
        f"Inspecting the real confusion matrices in Figure 7.3 shows that Decision Tree achieves the highest Easy recall ({dt_er:.2f}%), "
        f"whereas Logistic Regression achieves {lr_row['test_accuracy']*100:.2f}% accuracy with {lr_er:.2f}% Easy recall, {lr_mh} Medium-to-Hard errors, and {lr_hm} Hard-to-Medium errors. "
        f"Multinomial Naive Bayes has {nb_hm} Hard-to-Medium errors and 0.00% Easy recall."
    )
    add_figure(doc, FIG_DIR / "roc_curves_difficulty.png", "Macro-Average OvR ROC Curves and Per-Class ROC Curves for Logistic Regression", 14.0)
    add_figure(doc, FIG_DIR / "learning_curve_best_model.png", "Learning Curve for Logistic Regression Showing Train vs. 5-Fold CV Gap", 13.4)
    add_figure(doc, FIG_DIR / "feature_importance_lr.png", "Top 15 Positive TF-IDF Terms per Difficulty Class in Logistic Regression", 14.2)
    add_body(doc,
        "In Figure 7.6, top positive Hard terms include 'and', 'vs', 'compare', and 'difference between'. These match the heuristic connector rules "
        "directly, confirming that the classifier learned the rule-based heuristic rather than intrinsic human difficulty."
    )

    add_h2("7.3 Ablation, McNemar Test, Probability Calibration, and Error Analysis")
    abl_rows = [[str(a["features"]), f"{a['test_accuracy']*100:.2f}%", f"{a['test_macro_f1']:.4f}"] for a in s2["ablation"]]
    add_styled_table("7.3", "Feature Ablation Study on Held-Out Test Split",
        ["Feature Set", "Test Accuracy", "Test Macro-F1"],
        abl_rows, [6.8, 3.9, 3.95], font_pt=9.5
    )
    mcn = s2["mcnemar_lr_vs_svm"]
    bri = s2["calibration_brier_scores"]
    add_body(doc,
        f"Table 7.3 confirms that TF-IDF n-grams carry the primary signal ({s2['ablation'][1]['test_macro_f1']:.4f} Macro-F1) compared with text length alone "
        f"({s2['ablation'][0]['test_macro_f1']:.4f}). An exact McNemar test comparing Logistic Regression and Linear SVM on the {n_test} test questions found "
        f"{mcn['lr_only_correct']} LR-only vs. {mcn['svm_only_correct']} SVM-only wins (p = {mcn['exact_binomial_p_value']:.4f}), confirming no statistically "
        f"significant difference at alpha = 0.05. Probability calibration (Figure 7.7) yielded Brier scores of {bri['easy']:.4f} (Easy), {bri['medium']:.4f} (Medium), "
        f"and {bri['hard']:.4f} (Hard). Reviewing 15 misclassified examples in reports/metrics.json showed that all 15 errors fall near length and keyword "
        f"boundaries of the rule-based heuristic."
    )
    add_figure(doc, FIG_DIR / "calibration_lr.png", "Logistic Regression Probability Calibration Curves and Brier Scores", 13.4)

    add_h2("7.4 Difficulty-Based Question Selection Engine")
    add_body(doc,
        f"Table 7.4 shows the exact 9-row difficulty distribution matrix loaded from config/difficulty_mix.yaml (and MySQL system_settings). "
        f"Table 7.5 shows the real per-skill coverage in the {n_total:,}-question bank; narrower skills like React or SQL have fewer direct matches, "
        f"so the selector transparently relaxes filters to related role pools when needed (documented as a coverage limitation)."
    )
    mix_rows = []
    for exp_lvl in ("entry", "mid", "senior"):
        for sel_d in ("beginner", "medium", "hard"):
            d = diff_cfg["difficulty_mix"][exp_lvl][sel_d]
            lbl_d = "Easy (Beginner)" if sel_d == "beginner" else sel_d.capitalize()
            mix_rows.append([exp_lvl.capitalize(), lbl_d, f"{int(round(d['easy']*100))}%", f"{int(round(d['medium']*100))}%", f"{int(round(d['hard']*100))}%"])
    add_styled_table("7.4", "Configured Difficulty Mix Matrix from config/difficulty_mix.yaml",
        ["Experience Level", "Selected Difficulty", "Easy %", "Medium %", "Hard %"],
        mix_rows, [3.4, 3.6, 2.55, 2.55, 2.55], font_pt=9.5
    )

    skill_rows = [[str(k), str(v), f"{v*100.0/ds['clean_unique_count']:.1f}%"] for k, v in list(ds["skill_counts"].items())[:10]]
    add_styled_table("7.5", f"Top 10 Primary Skill Coverage in the Active Question Bank (N = {n_total:,})",
        ["Primary Skill Tag", "Active Questions", "Share of Corpus"],
        skill_rows, [6.2, 4.2, 4.25], font_pt=9.5
    )

    # CHAPTER 8: ADVANCED TECHNIQUES AND PATTERN DISCOVERY
    add_h1("CHAPTER 8: ADVANCED TECHNIQUES AND PATTERN DISCOVERY", sr="8")
    add_h2("8.1 K-Means and DBSCAN Clustering")
    db_best = next(d for d in p5["dbscan_grid"] if d["eps"] == 0.9 and d["min_samples"] == 5)
    add_body(doc,
        f"All {ds['clean_unique_count']:,} questions were vectorized with TF-IDF and compressed with TruncatedSVD(n_components=100, random_state=42), "
        f"retaining {p5['svd_100_explained_variance']*100:.2f}% variance (even 300 SVD components retained only {p5['svd_300_explained_variance']*100:.2f}% "
        f"variance with silhouette {p5['svd_300_k11_silhouette']:.4f} and NMI {p5['svd_300_k11_nmi']:.4f}). K-Means [16] was tested for k = 2..12, "
        f"selecting k = {p5['selected_k']} at peak silhouette {p5['selected_k_silhouette']:.4f} [18]. Table 8.1 shows all 12 DBSCAN [17] runs across eps 0.5 to 1.1; "
        f"at eps = 0.9 and min_samples = 5, DBSCAN produced {db_best['n_clusters']} clusters with {db_best['noise_pct']}% noise (below 0.9 fragments into >25 micro-clusters, "
        f"and eps = 1.1 collapses into 1 cluster)."
    )
    add_figure(doc, FIG_DIR / "kmeans_elbow_silhouette.png", "K-Means Elbow Curve and Silhouette Score Across k = 2..12", 14.0)

    db_rows = [[str(d["eps"]), str(d["min_samples"]), str(d["n_clusters"]), f"{d['n_noise']} ({d['noise_pct']}%)"] for d in p5["dbscan_grid"]]
    add_styled_table("8.1", "Full DBSCAN Grid Search Across eps (0.5–1.1) and min_samples (All 12 Rows)",
        ["eps", "min_samples", "Clusters Found", "Noise Points (%)"],
        db_rows, [2.5, 3.2, 4.0, 4.95], font_pt=9.5
    )

    add_h2("8.2 Interpretation of Clusters vs. Domains")
    add_figure(doc, FIG_DIR / "kmeans_cluster_domain_heatmap.png", f"Cross-Tabulation Heatmap of K-Means Clusters (k={p5['selected_k']}) vs. Domain Categories", 14.2)
    add_figure(doc, FIG_DIR / "kmeans_2d_svd.png", "2D TruncatedSVD Visualization Colored by K-Means Cluster (Left) and Domain (Right)", 14.2)
    add_body(doc,
        f"K-Means (k={p5['selected_k']}) achieved Adjusted Rand Index (ARI) = {p5['ari_vs_domain']:.4f} [19] and Normalized Mutual Information "
        f"(NMI) = {p5['nmi_vs_domain']:.4f} [20] against the 10 domains, with low silhouette ({p5['selected_k_silhouette']:.4f}). Because SVD keeps only "
        f"{p5['svd_100_explained_variance']*100:.2f}% variance and TF-IDF clusters group by shared template words rather than domain labels, clusters do not cleanly separate the 10 domains."
    )

    cl_rows = [
        [cname, str(p5["cluster_sizes"][cname]), ", ".join(p5["top10_terms_per_cluster"][cname][:8])]
        for cname in sorted(p5["cluster_sizes"].keys(), key=lambda x: int(x.split()[-1]))
    ]
    add_styled_table("8.2", f"K-Means (k={p5['selected_k']}) Cluster Sizes and Top 8 TF-IDF Terms",
        ["Cluster", "Questions", "Top 8 Representative TF-IDF Terms"],
        cl_rows, [2.2, 2.0, 10.45], font_pt=9.5
    )

    add_h2("8.3 MMR Diversity vs. Relevance Experiment")
    rel_ret = mmr["mmr_query_relevance_mean"] * 100.0 / mmr["topk_query_relevance_mean"]
    add_body(doc,
        f"Over 200 simulated 10-question sessions from the same candidate pool, Random selection had the lowest pairwise similarity ({mmr['random_pairwise_sim_mean']:.4f}) "
        f"and lowest query relevance ({mmr['random_query_relevance_mean']:.4f}). Pure Top-K relevance ranking achieved the highest query relevance ({mmr['topk_query_relevance_mean']:.4f}) "
        f"but high redundancy ({mmr['topk_relevance_pairwise_sim_mean']:.4f}). MMR (lambda={mmr['mmr_lambda']}) [4] reduced pairwise redundancy by "
        f"{mmr['redundancy_reduction_vs_topk_pct']:.2f}% compared with Top-K only ({mmr['mmr_pairwise_sim_mean']:.4f}), while retaining {rel_ret:.1f}% of Top-K query relevance ({mmr['mmr_query_relevance_mean']:.4f})."
    )
    add_figure(doc, FIG_DIR / "mmr_diversity_comparison.png", "Pairwise Cosine Similarity: Random vs. Top-K Relevance vs. MMR (200 Sessions)", 13.0)

    # CHAPTER 9: SYSTEM DESIGN AND IMPLEMENTATION
    add_h1("CHAPTER 9: SYSTEM DESIGN AND IMPLEMENTATION", sr="9")
    add_h2("9.1 Architecture, ER Diagram, and Data Flow Diagrams")
    add_figure(doc, FIG_DIR / "arch_system.png", "Production System Architecture (Frontend, FastAPI, ML Engines with 7 Guards, Local ASR & DB)", 14.2)
    add_figure(doc, FIG_DIR / "er_schema_cardinality.png", "Entity-Relationship Diagram in Crow's Foot Notation Including audit_logs", 14.2)
    add_figure(doc, FIG_DIR / "dfd_level0.png", "Level-0 Context Data Flow Diagram (DFD)", 13.8)
    add_figure(doc, FIG_DIR / "dfd_level1.png", "Level-1 Data Flow Diagram with Bidirectional Candidate and Admin Flows", 14.2)

    add_h2("9.2 Core API Endpoints")
    add_styled_table("9.1", "Core FastAPI Backend Endpoints and Modules",
        ["Endpoint", "Module", "Purpose"],
        [
            ["POST /api/auth/login & /register", "api/auth.py", "JWT authentication & bcrypt password verification"],
            ["POST /api/profile/resume", "api/profile.py", "Resume parsing & role/skill detection"],
            ["POST /api/interview/generate", "api/interviews.py", "Difficulty mix + MMR + no-repeat selection"],
            ["POST /api/interview/evaluate", "api/interviews.py", "MiniLM semantic scoring, 7 guards & adaptive tier"],
            ["GET /api/interview/result/{id}", "api/interviews.py", "Session score, strengths, missing concepts & tips"],
            ["GET /api/admin/dashboard & /ml-models", "api/admin.py", "Live DB totals, model health & retrain/rollback"],
            ["POST /api/transcribe", "speech_analyzer.py", "Local faster-whisper CPU int8 speech-to-text [11]"],
        ],
        [5.2, 3.3, 6.15], font_pt=9.5
    )

    add_h2("9.3 Live Application Screenshots (1440x900)")
    add_body(doc,
        "Figures 9.5 through 9.11 show live Playwright screenshots (1440x900) with real semantic scoring active and personal emails masked."
    )
    for idx, (fname, cap) in enumerate([
        ("fig_8_2.png", "Technical Interview Setup Screen (Role, Skills, Difficulty & Question Count)"),
        ("fig_8_3.png", "Microphone & Camera Hardware Readiness Check (Audio-Only Camera Off)"),
        ("fig_8_4.png", "Live Practice View Showing Semantic Score (MiniLM) Evaluation"),
        ("fig_8_5.png", f"Admin Overview Dashboard ({db['users_total']} Registered Accounts, {db['interviews_total']} Sessions, {db['questions_active']:,} Active Questions)"),
        ("fig_8_6.png", "Admin Question Bank Management View"),
        ("fig_8_7.png", "Admin Interview Records Table (Including Skipped Session #357)"),
        ("fig_8_8.png", "Admin ML Models & System Health Showing Active Logistic Regression Model"),
    ], 5):
        add_figure(doc, SHOT_DIR / fname, cap, 14.0)

    # CHAPTER 10: TESTING
    add_h1("CHAPTER 10: TESTING", sr="10")
    add_body(doc,
        f"All {n_pytest} automated tests pass via pytest (Figure 10.1), alongside Node.js syntax checks and scripts/consistency_check.py (confirming "
        f"{db['users_total']} registered accounts, {db['interviews_total']} sessions, and {db['questions_active']:,} active questions). Note that "
        f"Session #357 in the Admin table shows 0 answered questions and 0.0% score because the candidate skipped all 5 questions (questions_skipped=5)."
    )
    add_figure(doc, SHOT_DIR / "fig_10_1_pytest.png", f"Real Terminal Output Confirming {n_pytest} Automated Pytest Cases Passed", 14.0)
    add_styled_table("10.1", "Test Modules and UI / Negative Security Test Cases",
        ["Test ID", "Test Module / Case", "Scenario Tested", "Observed Result"],
        [
            ["TM-01", "test_answer_scorer_ml.py", "Full, partial, off-topic & <5 word answers", "PASS: Full >=85, <5w <=10, off-topic <=20"],
            ["TM-02", "test_evaluator_rules.py", "Empty answer, copied prompt, spam & contradiction", "PASS: Empty=0, copy<=10, contradiction<=35"],
            ["TM-03", "test_ml_pipeline.py", "Split disjointness & single active model check", "PASS: 0 overlap, 1 active joblib model"],
            ["TM-04", "test_ml_question_engine_v2.py", "Difficulty mix, MMR, adaptive tier & /api/ml/metrics", "PASS: Exact counts & zero answer leaks"],
            ["TM-05", "test_end_to_end_real_db.py", "Resume upload -> generate -> evaluate -> result", "PASS: End-to-end DB flow HTTP 200"],
            ["TM-06", "test_admin_step3*.py & 4_5", "Admin CRUD, retrain/rollback & audit_logs", "PASS: Audit logged, rollback restores bytes"],
            ["NEG-01", "Negative Auth Test", "Wrong login password submitted to /api/auth/login", "PASS: Rejected with HTTP 401 Unauthorized"],
            ["NEG-02", "Negative RBAC Test", "Non-admin user requests /api/admin/dashboard", "PASS: Blocked with HTTP 403 Forbidden"],
            ["CON-01", "scripts/consistency_check.py", "Live MySQL counts vs reports/metrics.json", "PASS: All DB counts match metrics.json"],
        ],
        [1.5, 4.0, 4.7, 4.45], font_pt=9.2
    )
    add_styled_table("10.2", "End-to-End QA Bug Log and Fixes (BUG-01 to BUG-06)",
        ["Bug ID", "Component", "Issue Found", "Resolution"],
        [
            ["BUG-01", "backend/app/evaluator.py", "Exact comparative answers triggered false contradiction penalty (35.0)", "Skip contradiction guard when cos >= 0.98 or exact match (now 100.0)"],
            ["BUG-02", "UI & Admin API", "Displayed 'Heuristic Score' even when MiniLM was active", "Renamed to 'Semantic Score (MiniLM)' + fallback mode badge"],
            ["BUG-03", "MySQL users & interviews", "Leftover test accounts distorted admin counts", "Backed up DB, purged test rows, added consistency_check.py"],
            ["BUG-04", "questions & CSV split", "Old internal dataset had unverified external origin", "Replaced active pool with 3 audited HF datasets (2,810 clean Qs)"],
            ["BUG-05", "Admin Session #357", "Completed session showed 0 answered and 0.0% score", "Verified 5 skipped questions in DB; kept real record intact"],
            ["BUG-06", "build_external_dataset.py", "Loaded lowercase difficulty instead of Easy/Medium/Hard", "Normalized difficulty to Title-Case in script and MySQL"],
        ],
        [1.6, 3.6, 4.7, 4.75], font_pt=9.0
    )

    # CHAPTER 11: CONCLUSION, LIMITATIONS AND FUTURE WORK
    add_h1("CHAPTER 11: CONCLUSION AND FUTURE WORK", sr="11")
    add_h2("11.1 Conclusion")
    add_body(doc,
        f"AI Interview Analyzer provides a complete, reproducible technical interview platform. From {ds['clean_unique_count']:,} audited questions, "
        f"Logistic Regression (C={best_c}) achieved {lr_row['test_accuracy']*100:.2f}% test accuracy and {lr_row['test_macro_roc_auc']:.4f} "
        f"ROC-AUC on weak heuristic labels, cached all-MiniLM-L6-v2 provides semantic evaluation with 7 anti-gaming guards, MMR cuts redundancy "
        f"by {mmr['redundancy_reduction_vs_topk_pct']:.2f}% over Top-K ranking, and all {n_pytest} tests pass."
    )

    add_h2("11.2 Limitations")
    for lead, desc in [
        ("Rule-Based Weak Difficulty Labels: ", f"All {n_total:,} difficulty labels are rule-based weak labels (is_weak_label=True); the classifier learns heuristic rules rather than human-rated difficulty."),
        ("Rule-Based Role and Domain Tags: ", "Role, domain, and skill tags were assigned via keyword rules in config/taxonomy_rules.yaml because the source datasets lacked unified tags."),
        ("Answer Scorer Tested on Constructed Pairs: ", "Semantic scoring was tested on constructed pairs rather than external human-graded student answers."),
        ("Small Real Session Count & Narrower Role Pools: ", f"Only {db['interviews_total']} real sessions exist in MySQL, and narrower roles (such as Frontend Developer: {ds['role_counts']['Frontend Developer']} questions) trigger pool fallback when needed."),
    ]:
        add_bullet(lead, desc)

    add_h2("11.3 Future Work")
    for lead, desc in [
        ("Live Code Execution Sandbox: ", "Add isolated container-based unit test grading for algorithm and data-structure programming tasks."),
        ("Multi-Turn Follow-Up Probing: ", "Generate follow-up technical questions conditioned on missing keywords detected in the candidate's first answer."),
        ("Acoustic Confidence & Prosody Fusion: ", "Combine speech rate and pause stability with semantic scores for holistic communication coaching."),
    ]:
        add_bullet(lead, desc)

    # CHAPTER 12: BIBLIOGRAPHY
    add_h1("CHAPTER 12: BIBLIOGRAPHY", sr="12")
    refs = [
        "[1] N. Reimers and I. Gurevych, \"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\" Proc. EMNLP-IJCNLP, 2019. https://arxiv.org/abs/1908.10084 (Accessed: 2026-12-04).",
        "[2] Hugging Face, \"sentence-transformers/all-MiniLM-L6-v2 Model Card,\" 2021. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 (Accessed: 2026-12-04).",
        "[3] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" JMLR, vol. 12, pp. 2825–2830, 2011. https://scikit-learn.org/ (Accessed: 2026-12-04).",
        "[4] J. Carbonell and J. Goldstein, \"The use of MMR, diversity-based reranking for reordering documents,\" Proc. ACM SIGIR, 1998, pp. 335–336. https://dl.acm.org/doi/10.1145/290941.291025 (Accessed: 2026-12-04).",
        "[5] J. D. Hunter, \"Matplotlib: A 2D Graphics Environment,\" Computing in Science & Engineering, vol. 9, no. 3, pp. 90–95, 2007. https://matplotlib.org/ (Accessed: 2026-12-04).",
        "[6] M. L. Waskom, \"seaborn: statistical data visualization,\" JOSS, vol. 6, no. 60, p. 3021, 2021. https://seaborn.pydata.org/ (Accessed: 2026-12-04).",
        "[7] T. Fawcett, \"An introduction to ROC analysis,\" Pattern Recognition Letters, vol. 27, no. 8, pp. 861–874, 2006. https://doi.org/10.1016/j.patrec.2005.10.010 (Accessed: 2026-12-04).",
        "[8] S. Ramirez, \"FastAPI Web Framework,\" 2024. https://fastapi.tiangolo.com/ (Accessed: 2026-12-04).",
        "[9] M. Bayer, \"SQLAlchemy ORM,\" 2024. https://www.sqlalchemy.org/ (Accessed: 2026-12-04).",
        "[10] A. Radford et al., \"Robust Speech Recognition via Large-Scale Weak Supervision (Whisper),\" OpenAI, 2022. https://arxiv.org/abs/2212.04356 (Accessed: 2026-12-04).",
        "[11] SYSTRAN, \"faster-whisper: CTranslate2 implementation of Whisper,\" GitHub, 2024. https://github.com/SYSTRAN/faster-whisper (Accessed: 2026-12-04).",
        "[12] LeetCode, \"Technical Interview Coding Platform,\" 2024. https://leetcode.com/ (Accessed: 2026-12-04).",
        "[13] HackerRank, \"Developer Skills Assessment Platform,\" 2024. https://www.hackerrank.com/ (Accessed: 2026-12-04).",
        "[14] T. A. Almeida and J. M. G. Hidalgo, \"SMS Spam Collection Dataset,\" UCI ML Repository, 2011. https://archive.ics.uci.edu/dataset/228/sms+spam+collection (Accessed: 2026-12-04).",
        "[15] G. Salton and C. Buckley, \"Term-weighting approaches in automatic text retrieval,\" Information Processing & Management, vol. 24, no. 5, pp. 513–523, 1988. https://doi.org/10.1016/0306-4573(88)90021-0 (Accessed: 2026-12-04).",
        "[16] J. MacQueen, \"Some methods for classification and analysis of multivariate observations,\" Proc. 5th Berkeley Symp., 1967. https://projecteuclid.org/euclid.bsmsp/1200512992 (Accessed: 2026-12-04).",
        "[17] M. Ester et al., \"A density-based algorithm for discovering clusters (DBSCAN),\" Proc. KDD, 1996, pp. 226–231. https://cdn.aaai.org/KDD/1996/KDD96-037.pdf (Accessed: 2026-12-04).",
        "[18] P. J. Rousseeuw, \"Silhouettes: a graphical aid to the interpretation and validation of cluster analysis,\" J. Comput. Appl. Math., vol. 20, pp. 53–65, 1987. https://doi.org/10.1016/0377-0427(87)90125-7 (Accessed: 2026-12-04).",
        "[19] L. Hubert and P. Arabie, \"Comparing partitions,\" Journal of Classification, vol. 2, pp. 193–218, 1985. https://doi.org/10.1007/BF01908075 (Accessed: 2026-12-04).",
        "[20] A. Strehl and J. Ghosh, \"Cluster ensembles—a knowledge reuse framework,\" JMLR, vol. 3, pp. 583–617, 2002. https://www.jmlr.org/papers/v3/strehl02a.html (Accessed: 2026-12-04).",
        "[21] Vineeshsuiii, \"Software_Engineering_interview_datasets,\" Hugging Face, https://huggingface.co/datasets/Vineeshsuiii/Software_Engineering_interview_datasets (License: Not specified in HF card; Accessed: 2026-12-05).",
        "[22] shimogerald, \"interview-coach-dataset,\" Hugging Face, https://huggingface.co/datasets/shimogerald/interview-coach-dataset (License: MIT; Accessed: 2026-12-05).",
        "[23] juasdexter, \"interview_questions,\" Hugging Face, https://huggingface.co/datasets/juasdexter/interview_questions (License: Apache-2.0; Accessed: 2026-12-05).",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.25

    # APPENDIX A & APPENDIX B
    add_h1("APPENDIX A: HEURISTIC PSEUDOCODE AND KEY CODE LISTINGS", sr="A")
    add_h2("A.1 Rule-Based Difficulty Heuristic Pseudocode")
    add_code_block(doc, """
FUNCTION assign_weak_difficulty(question):
    ql = clean_ml_text(question)
    IF any keyword in HARD_KEYWORDS appears in ql: RETURN "hard"
    IF any keyword in MEDIUM_KEYWORDS appears in ql AND (len(question) >= 65 OR multi_part): RETURN "hard"
    IF ql matches "what is/are X":
        IF X not in BASIC_WHAT_IS_CONCEPTS: RETURN "medium"
        IF len(question) < 65 and no MEDIUM_KEYWORDS: RETURN "easy"
    IF any keyword in MEDIUM_KEYWORDS appears in ql: RETURN "medium"
    RETURN "medium" IF len(question) >= 44 ELSE "easy"
""")

    add_h2("A.2 Sentence Transformer Evaluator and 7 Anti-Gaming Guards")
    add_code_block(doc, """
# backend/app/evaluator.py
st_model = _get_sentence_transformer("all-MiniLM-L6-v2")
if st_model is not None:
    embs = st_model.encode([ref, cand], normalize_embeddings=True, show_progress_bar=False)
    cos = float(max(0.0, min(1.0, float(np.dot(embs[0], embs[1])))))
    if cos >= 0.85: raw = 85.0 + ((cos - 0.85) / 0.15) * 15.0
    elif cos >= 0.60: raw = 50.0 + ((cos - 0.60) / 0.25) * 34.0
    else: raw = (cos / 0.60) * 49.0
# 7 Guards: empty=0, <5w<=10, copy<=10, off-topic(<0.35)<=20, long(*0.7), spam_cap, contradiction<=35
""")

    add_h1("APPENDIX B: PUBLIC BENCHMARK ON UCI SMS SPAM COLLECTION", sr="B")
    add_body(doc,
        f"As a second public-data check, we benchmarked the exact same TF-IDF(1,2-gram, max_features=8000) "
        f"+ Logistic Regression (5-fold StratifiedKFold GridSearchCV, seed=42) pipeline on the public UCI SMS Spam Collection [14] ({uci['n_total']:,} messages, "
        f"{uci['spam_pct']}% spam, split {uci['n_train']:,} train / {uci['n_val']:,} val / {uci['n_test']:,} test). Table B.1 reports the real results."
    )
    add_styled_table("B.1", "Pipeline Benchmark Results on Public UCI SMS Spam Collection [14]",
        ["Benchmark Metric", "Observed Value"],
        [
            ["Dataset & Source", uci["dataset_name"]],
            ["Split Sizes (Train / Val / Test)", f"{uci['n_train']} / {uci['n_val']} / {uci['n_test']}"],
            ["Best Hyperparameter (5-Fold CV)", str(uci["best_params"])],
            ["5-Fold CV Macro-F1", f"{uci['cv_f1_macro']:.4f}"],
            ["Validation Accuracy / Macro-F1", f"{uci['val_accuracy']*100:.2f}% / {uci['val_macro_f1']:.4f}"],
            ["Held-Out Test Accuracy", f"{uci['test_accuracy']*100:.2f}%"],
            ["Held-Out Test Precision / Recall (Macro)", f"{uci['test_precision_macro']:.4f} / {uci['test_recall_macro']:.4f}"],
            ["Held-Out Test Macro-F1 / ROC-AUC", f"{uci['test_macro_f1']:.4f} / {uci['test_roc_auc']:.4f}"],
        ],
        [6.5, 8.15], font_pt=10
    )

    # =========================================================================
    # POPULATE 4-COLUMN TOC, LOF, LOT WITH SIGN COLUMN & REAL PAGEREF FIELDS
    # =========================================================================
    def fill_index_table(anchor_p, headers: List[str], entries: List[Tuple], is_toc=False):
        tbl = doc.add_table(rows=1 + len(entries), cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        widths = [1.6, 8.65, 2.0, 2.4]  # Wider Page No. (2.0 cm) prevents 2-line wrapping; Sign = 2.4 cm
        tbl._tbl.tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '</w:tblBorders>'
        ))

        def set_row(row_obj, vals, is_hdr=False):
            trPr = row_obj._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            if is_hdr:
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            for i in range(4):
                c = row_obj.cells[i]
                c.width = Cm(widths[i])
                c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                tcPr = c._tc.get_or_add_tcPr()
                if is_hdr:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="1B365D"/>'))
                tcPr.append(parse_xml(
                    f'<w:tcMar {nsdecls("w")}>'
                    '<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                    '<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>'
                    '</w:tcMar>'
                ))

        set_row(tbl.rows[0], headers, is_hdr=True)
        for i, htxt in enumerate(headers):
            p = tbl.rows[0].cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i in (0, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.keep_with_next = True
            set_run_font(p.add_run(htxt), size_pt=10, bold=True, color_rgb=(255, 255, 255), font_name="Verdana")

        for r_idx, item in enumerate(entries, 1):
            set_row(tbl.rows[r_idx], item, is_hdr=False)
            c0, c1, c2, c3 = tbl.rows[r_idx].cells
            if is_toc:
                sr, title, bm_or_pg, is_b = item
                p0 = c0.paragraphs[0]
                p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p0.paragraph_format.space_after = Pt(0)
                set_run_font(p0.add_run(sr), size_pt=12, bold=is_b, font_name="Times New Roman")

                p1 = c1.paragraphs[0]
                p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p1.paragraph_format.space_after = Pt(0)
                set_run_font(p1.add_run(title), size_pt=12, bold=is_b, font_name="Times New Roman")

                p2 = c2.paragraphs[0]
                p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p2.paragraph_format.space_after = Pt(0)
                if bm_or_pg.startswith("_"):
                    add_field(p2, f"PAGEREF {bm_or_pg} \\h", size_pt=12, bold=is_b)
                else:
                    set_run_font(p2.add_run(bm_or_pg), size_pt=12, bold=is_b, font_name="Times New Roman")
            else:
                lbl, cap, bm = item
                p0 = c0.paragraphs[0]
                p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p0.paragraph_format.space_after = Pt(0)
                set_run_font(p0.add_run(lbl), size_pt=12, bold=True, font_name="Times New Roman")

                p1 = c1.paragraphs[0]
                p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p1.paragraph_format.space_after = Pt(0)
                set_run_font(p1.add_run(cap), size_pt=12, font_name="Times New Roman")

                p2 = c2.paragraphs[0]
                p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p2.paragraph_format.space_after = Pt(0)
                add_field(p2, f"PAGEREF {bm} \\h", size_pt=12)

            p3 = c3.paragraphs[0]
            p3.paragraph_format.space_after = Pt(0)

        # Move table immediately after anchor_p
        anchor_p._p.addnext(tbl._tbl)

    # Prepend Title Page / Certificate / Acknowledgement entries to TOC for pasted front pages
    full_toc = [
        ("", "Title Page", "i", True),
        ("", "College Certificate", "ii", True),
        ("", "Acknowledgement", "iii", True),
    ] + toc_entries

    fill_index_table(toc_placeholder, ["Sr. No.", "Particulars (Chapter / Section)", "Page No.", "Sign"], full_toc, is_toc=True)
    fill_index_table(lof_placeholder, ["Fig. No.", "Figure Caption", "Page No.", "Sign"], lof_entries, is_toc=False)
    fill_index_table(lot_placeholder, ["Table No.", "Table Caption", "Page No.", "Sign"], lot_entries, is_toc=False)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Saved DOCX: {OUT_DOCX}")

    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        wdoc = word.Documents.Open(str(OUT_DOCX.resolve()))
        wdoc.Fields.Update()
        wdoc.Save()
        wdoc.SaveAs(str(OUT_PDF.resolve()), FileFormat=17)
        wdoc.Close(False)
    finally:
        word.Quit()
    print(f"Exported PDF: {OUT_PDF}")

    import pymupdf
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    for old_png in PREVIEW_DIR.glob("*.png"):
        old_png.unlink()
    pdf = pymupdf.open(str(OUT_PDF))
    print(f"TOTAL PDF PAGES: {len(pdf)}")
    for idx, page in enumerate(pdf, 1):
        pix = page.get_pixmap(dpi=120)
        pix.save(str(PREVIEW_DIR / f"page_{idx:02d}.png"))
        txt = (page.get_text("text") or "").strip()
        print(f"  Page {idx:02d} | chars={len(txt):4d} | imgs={len(page.get_images()):2d}")


if __name__ == "__main__":
    build_doc()
