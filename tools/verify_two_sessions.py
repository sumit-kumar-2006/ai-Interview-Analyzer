import os
import sys
import uuid
from fastapi.testclient import TestClient

# Ensure test mode with SQLite fallback
os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("DB_FALLBACK_SQLITE", "true")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.main import app
from backend.app.database import SessionLocal, engine, Base
import backend.app.models
from backend.app.models import User, Question, Interview, QuestionResult
from backend.app.auth import create_access_token, get_password_hash

client = TestClient(app)


def run_session(user_id, token, session_num, resume_payload):
    print(f"\n--- Starting Full Voice Interview Session #{session_num} ---")

    # 1. Fetch Personalized Questions
    res_q = client.post(
        "/api/interview/questions",
        json={
            "count": 5,
            "role": "Software Engineer",
            "difficulty": "Medium",
            "parsed_resume": resume_payload
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert res_q.status_code == 200, f"Questions failed: {res_q.text}"
    q_data = res_q.json()
    questions = q_data["questions"]
    q_ids = [q["id"] for q in questions]
    q_texts = [q["question"] for q in questions]
    print(f"Session #{session_num} Question IDs: {q_ids}")
    print(f"Session #{session_num} Matched Skills: {q_data.get('matched_skills')}")

    # 2. Voice Audio Transcription with skills prompt
    with open("speech/test.wav", "rb") as f:
        audio_bytes = f.read()

    current_q = questions[0]
    trans_res = client.post(
        "/api/transcribe-audio",
        files={"audio": ("test.wav", audio_bytes, "audio/wav")},
        data={
            "question_id": str(current_q["id"]),
            "question_skill": current_q.get("skill") or "Python",
            "candidate_skills": "Python, Docker, AWS, SQL"
        }
    )
    assert trans_res.status_code == 200, f"Transcription failed: {trans_res.text}"
    trans_data = trans_res.json()
    raw_transcript = trans_data["transcript"]
    print(f"Raw Whisper STT: '{raw_transcript[:60]}...'")

    # 3. Candidate Edits Transcript
    edited_transcript = f"{raw_transcript} Specifically implemented with structured error handling and clean modular boundaries."
    print("Candidate edited transcript in review card.")

    # 4. Submit Answer for Evaluation
    eval_res = client.post(
        "/api/evaluate-answer",
        json={
            "question": current_q["question"],
            "candidate_answer": edited_transcript,
            "question_id": current_q["id"]
        }
    )
    assert eval_res.status_code == 200, f"Evaluation failed: {eval_res.text}"
    eval_data = eval_res.json()
    print(f"Evaluation Score: {eval_data['score']} / 100")
    print(f"Correct Concepts: {eval_data.get('correct_concepts', [])}")

    # 5. Fetch Reference Answers solely for Report
    ref_res = client.post(
        "/api/interview/reference-answers",
        json={"question_ids": q_ids}
    )
    assert ref_res.status_code == 200, f"Reference answers failed: {ref_res.text}"
    ref_data = ref_res.json()
    print(f"Reference answers fetched for {len(ref_data['reference_answers'])} questions.")

    # 6. Save Interview Record
    interview_payload = {
        "duration_seconds": 240,
        "overall_score": eval_data["score"],
        "technical_score": eval_data["score"],
        "communication_score": 85.0,
        "questions_answered": 1,
        "questions_skipped": 0,
        "target_role": "Software Engineer",
        "question_results": [
            {
                "question_number": 1,
                "question": current_q["question"],
                "reference_answer": ref_data["reference_answers"].get(str(current_q["id"])),
                "transcript": edited_transcript,
                "final_score": eval_data["score"],
                "semantic_similarity": eval_data.get("semantic_similarity", 80.0),
                "relevance_score": eval_data.get("relevance_score", 85.0),
                "concept_coverage": eval_data.get("concept_coverage", 80.0),
                "completeness": eval_data.get("completeness", 85.0),
                "communication_score": 85.0,
                "ai_feedback": eval_data.get("explanation"),
                "strengths": eval_data.get("strengths", []),
                "areas_for_improvement": eval_data.get("weaknesses", []),
                "correct_concepts": eval_data.get("correct_concepts", []),
                "missing_concepts": eval_data.get("missing_concepts", [])
            }
        ]
    }
    create_res = client.post(
        "/api/interviews",
        json=interview_payload,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert create_res.status_code == 201, f"Create interview failed: {create_res.text}"
    interview_id = create_res.json()["id"]
    print(f"Saved Interview ID: {interview_id}")

    # 7. Generate WeasyPrint PDF Report
    pdf_res = client.get(
        f"/api/interviews/{interview_id}/pdf",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert pdf_res.status_code == 200, f"PDF export failed: {pdf_res.text}"
    assert pdf_res.headers.get("content-type") == "application/pdf"
    pdf_bytes = pdf_res.content
    print(f"PDF Generated successfully ({len(pdf_bytes):,} bytes).")

    return q_ids, q_texts


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    email = f"verified_user_{uuid.uuid4().hex[:6]}@example.com"
    user = User(
        email=email,
        hashed_password=get_password_hash("testpass123"),
        full_name="Verified Candidate"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id)})
    db.close()

    resume_payload = {
        "name": "Verified Candidate",
        "skills": ["Python", "Docker", "AWS", "SQL", "Kubernetes"],
        "target_role": "Software Engineer",
        "experience_level": "Senior"
    }

    # Run session 1
    q1_ids, q1_texts = run_session(user.id, token, 1, resume_payload)

    # Run session 2 with SAME resume
    q2_ids, q2_texts = run_session(user.id, token, 2, resume_payload)

    print("\n========================================================")
    print("VERIFICATION: QUESTION VARIANCE BETWEEN SESSIONS")
    print("========================================================")
    print(f"Session 1 Questions: {q1_ids}")
    print(f"Session 2 Questions: {q2_ids}")

    overlap = set(q1_ids) & set(q2_ids)
    print(f"Overlapping Question IDs: {overlap} ({len(overlap)} of 5)")
    assert q1_ids != q2_ids, "Questions must differ between sessions for same resume!"
    print("✓ SUCCESS: Question variance confirmed across duplicate sessions!")


if __name__ == "__main__":
    main()
