import pytest
from backend.app.services.resume_parser import (
    parse_resume,
    extract_text_from_file_bytes,
)
from backend.app.questions import (
    is_duplicate_question,
    generate_personalized_questions,
)
from backend.app.database import SessionLocal
import backend.app.models as models


def test_resume_parsing_python_backend_synonym_normalization():
    """Verify skill extraction, canonical synonym merging, clean count, and detected role."""
    resume_text = b"""
    John Doe
    Email: john@example.com
    Skills: Python, Django, FastAPI, REST APIs, MySQL, Redis, Docker, Git, OOPs
    Experience: 3 years building backend microservices.
    Projects:
    - E-Commerce API: Built catalog API with Python and Django.
    """
    parsed = parse_resume(resume_text, "resume.txt")
    skills = parsed["skills"]
    assert "Python" in skills
    assert "Django" in skills
    assert "FastAPI" in skills
    assert "MySQL" in skills
    assert "OOP" in skills
    assert "Java" not in skills
    assert "PHP" not in skills
    assert parsed["clean_skill_count"] == len(skills)
    assert parsed["projects"] == []
    assert parsed["detected_role"] == "Backend Developer"


def test_resume_parsing_html5_css3_merging():
    """Verify HTML5->HTML and CSS3->CSS synonym merging without duplicate skill inflation."""
    resume_text = b"""
    Jane Doe - Full Stack Developer
    Skills: Python, Django, HTML5, HTML, CSS3, CSS, JavaScript, React, MySQL, Git
    Experience: 4 years full stack engineering.
    """
    parsed = parse_resume(resume_text, "fs_resume.txt")
    skills = parsed["skills"]
    assert "HTML" in skills and "HTML5" not in skills
    assert "CSS" in skills and "CSS3" not in skills
    assert len(skills) == len(set(skills))
    assert parsed["clean_skill_count"] == len(skills)
    assert parsed["detected_role"] == "Full Stack Developer"


def test_resume_parsing_cybersecurity_stack():
    """Verify skill extraction for Cybersecurity profile without inventing unmentioned skills."""
    resume_text = b"""
    Alex Rivera - Security Analyst
    Skills: Cybersecurity, Penetration Testing, OWASP Top 10, Wireshark, Cryptography, SIEM, Firewalls
    Experience: 2 years conducting web penetration audits.
    """
    parsed = parse_resume(resume_text, "alex_cyber.txt")
    skills = parsed["skills"]
    assert "Cybersecurity" in skills
    assert "Penetration Testing" in skills
    assert "OWASP" in skills
    assert "Wireshark" in skills
    assert "Django" not in skills


def test_scanned_pdf_detection():
    """Handle scanned PDFs gracefully by showing a helpful error when text cannot be extracted."""
    dummy_scanned_pdf = (
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R >>\nendobj\nxref\n0 4\ntrailer\n<< /Root 1 0 R >>\n%%EOF"
    )
    with pytest.raises(ValueError) as excinfo:
        extract_text_from_file_bytes(dummy_scanned_pdf, "scanned_doc.pdf")
    assert "Scanned PDF" in str(excinfo.value) or "no extractable text" in str(excinfo.value)


def test_question_duplicate_prevention():
    """Ensure exact and near-duplicate questions are detected by TF-IDF similarity."""
    existing_questions = [
        {"question": "What is polymorphism in object oriented programming?"},
        {"question": "How does database normalization reduce redundancy?"},
    ]
    assert is_duplicate_question("What is polymorphism in object oriented programming?", existing_questions) is True
    assert is_duplicate_question("Explain polymorphism in object oriented programming with examples.", existing_questions) is True
    assert is_duplicate_question("What are the advantages of B-Tree indexes in MySQL?", existing_questions) is False


def test_personalized_question_selection_uses_real_db_rows_only():
    """Verify generate_personalized_questions returns only real DB questions with no reference leak."""
    python_profile = {
        "target_role": "Backend Developer",
        "skills": ["Python", "SQL", "REST"],
        "experience_level": "Mid Level",
    }
    java_profile = {
        "target_role": "Software Engineer",
        "skills": ["Java", "Spring", "Algorithms"],
        "experience_level": "Mid Level",
    }

    py_questions = generate_personalized_questions(python_profile, num_questions=5)
    java_questions = generate_personalized_questions(java_profile, num_questions=5)
    assert len(py_questions) == 5
    assert len(java_questions) == 5

    db = SessionLocal()
    try:
        for q in py_questions + java_questions:
            assert isinstance(q["id"], int) and q["id"] > 0
            row = db.query(models.Question).filter(models.Question.id == q["id"]).first()
            assert row is not None and row.is_active == 1
    finally:
        db.close()
