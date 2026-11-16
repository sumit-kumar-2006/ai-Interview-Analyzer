with open("scripts/build_complete_executive_report.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace spacing in Chapter 9 to pull the 2 lines onto Page 25
old_ch9_end = '''    add_section_heading(doc, "9.2 Hardware & Software Execution Environment")
    add_bullet_p(doc, "Operating System", "Microsoft Windows 11 Home (64-bit), Build 22631.")
    add_bullet_p(doc, "Python Environment", "Python 3.11.0 Virtual Environment (venv) with CTranslate2 and PyTorch 2.6.0+cpu.")
    add_bullet_p(doc, "Database Server", "MySQL Community Server 8.0 running locally on Port 3307 with PyMySQL 1.1.1.")
    add_bullet_p(doc, "Deep Learning Frameworks", "SentenceTransformers 3.4.1 (MiniLM-L6-v2), Faster-Whisper 1.1.1, Google MediaPipe 0.10.21.")
    add_bullet_p(doc, "Backend Framework", "FastAPI 0.115.8, Uvicorn 0.34.0, SQLAlchemy 2.0.38 ORM, Chart.js 4.4.")

    add_section_heading(doc, "9.3 Conclusion & Future Enhancements")
    add_body_p(doc, "The AI Interview Analyzer successfully fulfills all research and implementation objectives. By synthesizing semantic embeddings, ensemble regression trees, speech recognition, and facial landmark tracking, the platform delivers an objective, reproducible, and private technical interview preparation experience.")
    add_body_p(doc, "Recommended future enhancements include: (1) Coding Sandbox Integration: Embedding an interactive in-browser Monaco/WebAssembly code editor for live algorithmic problem solving; (2) Emotion & Micro-expression Analysis: Extending MediaPipe landmarks to compute facial action units for subtle anxiety and confidence tracking; and (3) Multilingual Support: Leveraging Whisper's multilingual translation capabilities to support regional languages.", bold_prefix="Future Scope: ")'''

new_ch9_end = '''    add_section_heading(doc, "9.2 Hardware & Software Execution Environment")
    add_bullet_p(doc, "Operating System", "Microsoft Windows 11 Home (64-bit), Build 22631.", space_after=1)
    add_bullet_p(doc, "Python Environment", "Python 3.11.0 Virtual Environment (venv) with CTranslate2 and PyTorch 2.6.0+cpu.", space_after=1)
    add_bullet_p(doc, "Database Server", "MySQL Community Server 8.0 running locally on Port 3307 with PyMySQL 1.1.1.", space_after=1)
    add_bullet_p(doc, "Deep Learning Frameworks", "SentenceTransformers 3.4.1 (MiniLM-L6-v2), Faster-Whisper 1.1.1, Google MediaPipe 0.10.21.", space_after=1)
    add_bullet_p(doc, "Backend Framework", "FastAPI 0.115.8, Uvicorn 0.34.0, SQLAlchemy 2.0.38 ORM, Chart.js 4.4.", space_after=2)

    add_section_heading(doc, "9.3 Conclusion & Future Enhancements")
    add_body_p(doc, "The AI Interview Analyzer successfully fulfills all research and implementation objectives. By synthesizing semantic embeddings, ensemble regression trees, speech recognition, and facial landmark tracking, the platform delivers an objective, reproducible, and private technical interview preparation experience.", space_after=2)
    add_body_p(doc, "Recommended future enhancements include: (1) Coding Sandbox Integration: Embedding an interactive in-browser Monaco/WebAssembly code editor for live algorithmic problem solving; (2) Emotion & Micro-expression Analysis: Extending MediaPipe landmarks to compute facial action units for subtle anxiety and confidence tracking; and (3) Multilingual Support: Leveraging Whisper's multilingual translation capabilities to support regional languages.", bold_prefix="Future Scope: ", space_after=2)'''

text = text.replace(old_ch9_end, new_ch9_end)

with open("scripts/build_complete_executive_report.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated Chapter 9 spacing.")
