"""
Combine 9.8 and 9.9 into 9.8 on Page 23, pulling the last lines onto Page 23.
Total pages = exactly 24.
"""

with open('scripts/build_verified_24page_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx_97 = text.find('add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis"')
idx_ch10 = text.find('# CHAPTER 10 — BIBLIOGRAPHY & TECHNICAL REFERENCES')

new_ch9_end = '''add_section_heading(doc, "9.7 Subsystem Integrity & Coverage Analysis", space_before=1, space_after=0)
    add_body_p(doc, "Every tier of the system exhibits robust fault tolerance. The non-answer guard ensures evasive inputs consume zero ML inference time, while the audio pipeline gracefully handles variable sample rates and missing ffmpeg codecs.", space_after=1.0)

    add_section_heading(doc, "9.8 Identified Limitations & Future Technical Roadmap", space_before=1, space_after=0)
    add_body_p(doc, "While optimized for verbal technical interviews, current limitations include absence of dynamic code syntax execution and acoustic sensitivity to ambient background noise. Future enhancements encompass integrating Monaco-based live coding sandboxes, multilingual ASR, and interactive system design evaluations.", space_after=1.0)

    '''

text = text[:idx_97] + new_ch9_end + text[idx_ch10:]

with open('scripts/build_verified_24page_report.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated Chapter 9 conclusion successfully!")
