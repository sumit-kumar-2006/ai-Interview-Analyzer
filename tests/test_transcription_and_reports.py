import os
import sys
import uuid
import ast
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Ensure test mode
os.environ.setdefault("APP_ENV", "testing")
os.environ.setdefault("DB_FALLBACK_SQLITE", "true")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.main import app
from backend.app.database import SessionLocal, engine, Base
import backend.app.models
from backend.app.models import User, Question, Interview, QuestionResult
from backend.app.auth import create_access_token, get_password_hash
from speech.transcribe import FasterWhisperWrapper, parse_whisper_result

client = TestClient(app)


@pytest.fixture(autouse=True, scope="module")
def ensure_db_tables():
    """Ensure database schema is created and populated with at least one question for tests."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(Question).filter(
            Question.source_dataset == "academic_train",
            Question.is_active == 1
        ).first()
        if not existing:
            q = Question(
                source_dataset="academic_train",
                source_id="academic_train_test_001",
                question_text="Explain what a generator function is in JavaScript.",
                reference_answer="A generator function is declared with function* and uses yield to produce a sequence of values lazily.",
                role="Software Engineer",
                difficulty="Medium",
                category="Frontend & Web Development",
                skill="JavaScript",
                is_active=1
            )
            db.add(q)
            db.commit()
    finally:
        db.close()


@pytest.fixture
def test_user():
    db = SessionLocal()
    email = f"report_user_{uuid.uuid4().hex[:6]}@example.com"
    user = User(
        email=email,
        hashed_password=get_password_hash("testpass123"),
        full_name="Report Test User"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    yield {"user": user, "token": token}

    try:
        user_interviews = db.query(Interview.id).filter(Interview.user_id == user.id).all()
        int_ids = [r[0] for r in user_interviews]
        if int_ids:
            db.query(QuestionResult).filter(QuestionResult.interview_id.in_(int_ids)).delete(synchronize_session=False)
        db.query(Interview).filter(Interview.user_id == user.id).delete(synchronize_session=False)
        db.query(User).filter(User.id == user.id).delete(synchronize_session=False)
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def test_post_reference_answers_success():
    """Verify POST /interview/reference-answers returns mapped answers for given IDs."""
    db = SessionLocal()
    try:
        q = db.query(Question).filter(Question.reference_answer.isnot(None), Question.is_active == 1).first()
        assert q is not None

        res = client.post(
            "/interview/reference-answers",
            json={"question_ids": [q.id]}
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "success"
        assert str(q.id) in data["reference_answers"]
        assert data["reference_answers"][str(q.id)] == q.reference_answer
    finally:
        db.close()


def test_post_reference_answers_max_limit():
    """Verify POST /interview/reference-answers strictly enforces max 20 questions limit."""
    res = client.post(
        "/interview/reference-answers",
        json={"question_ids": list(range(1, 22))}  # 21 question IDs
    )
    assert res.status_code == 400
    assert "maximum 20" in res.json()["detail"].lower()


def test_questions_endpoints_never_leak_reference_answers():
    """Verify GET and POST /interview/questions never leak reference_answer, rubric, or evaluation_spec."""
    # Test GET
    get_res = client.get("/interview/questions?count=5")
    assert get_res.status_code == 200
    questions = get_res.json().get("questions", [])
    assert len(questions) > 0
    for q in questions:
        assert "reference_answer" not in q, f"Leaked reference_answer in GET: {q}"
        assert "expected_answer" not in q, f"Leaked expected_answer in GET: {q}"
        assert "rubric" not in q, f"Leaked rubric in GET: {q}"
        assert "evaluation_spec" not in q, f"Leaked evaluation_spec in GET: {q}"

    # Test POST
    post_res = client.post("/interview/questions", json={"count": 5})
    assert post_res.status_code == 200
    questions = post_res.json().get("questions", [])
    assert len(questions) > 0
    for q in questions:
        assert "reference_answer" not in q, f"Leaked reference_answer in POST: {q}"
        assert "expected_answer" not in q, f"Leaked expected_answer in POST: {q}"
        assert "rubric" not in q, f"Leaked rubric in POST: {q}"
        assert "evaluation_spec" not in q, f"Leaked evaluation_spec in POST: {q}"


def test_create_interview_populates_reference_answer_server_side(test_user):
    """Verify create_interview fills reference_answer server-side from Question bank when missing."""
    db = SessionLocal()
    try:
        q = db.query(Question).filter(Question.reference_answer.isnot(None), Question.is_active == 1).first()
        assert q is not None, "Active question with reference_answer required"

        token = test_user["token"]
        payload = {
            "duration_seconds": 120,
            "overall_score": 85.0,
            "technical_score": 85.0,
            "communication_score": 80.0,
            "questions_answered": 1,
            "questions_skipped": 0,
            "question_results": [
                {
                    "question_number": 1,
                    "question": q.question_text,
                    "reference_answer": None,  # Omitted by client
                    "transcript": "Candidate response explaining concepts.",
                    "final_score": 85.0,
                    "semantic_similarity": 82.0,
                    "relevance_score": 88.0,
                    "concept_coverage": 80.0,
                    "completeness": 85.0
                }
            ]
        }

        res = client.post(
            "/api/interviews",
            json=payload,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert res.status_code == 201
        data = res.json()
        inv_id = data["id"]
        assert len(data["question_results"]) == 1
        assert data["question_results"][0]["reference_answer"] == q.reference_answer

        # Also verify persisted in fresh database session
        db.close()
        fresh_db = SessionLocal()
        try:
            saved_q = fresh_db.query(QuestionResult).filter(QuestionResult.interview_id == inv_id).first()
            assert saved_q is not None
            assert saved_q.reference_answer == q.reference_answer
        finally:
            fresh_db.close()
    finally:
        db.close()


def test_no_generative_ai_or_llm_imports():
    """Verify backend question selection and evaluation paths contain zero generative AI / LLM imports."""
    forbidden = {"openai", "gemini", "ollama", "llm_provider", "anthropic", "langchain"}
    scan_paths = [
        "backend/app/questions.py",
        "backend/app/evaluator.py",
        "backend/app/api/interviews.py",
        "nlp/answer_analyzer.py",
        "nlp/contradiction_detector.py",
        "ml/ml_pipeline/stage4_train_classifiers.py",
        "ml/ml_pipeline/question_selector.py",
    ]

    for fpath in scan_paths:
        if os.path.exists(fpath):
            with open(fpath, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=fpath)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for bad in forbidden:
                            assert bad not in alias.name.lower(), (
                                f"Forbidden import '{alias.name}' in {fpath}"
                            )
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    for bad in forbidden:
                        assert bad not in mod.lower(), (
                            f"Forbidden from-import '{mod}' in {fpath}"
                        )


def test_whisper_hallucination_guard():
    """Verify FasterWhisperWrapper drops segments with no_speech_prob > 0.6 and avg_logprob < -1.0."""
    wrapper = FasterWhisperWrapper.__new__(FasterWhisperWrapper)
    wrapper.model_size = "mock-whisper"
    wrapper.device = "cpu"
    wrapper.compute_type = "int8"

    class MockSegment:
        def __init__(self, start, end, text, no_speech_prob, avg_logprob):
            self.start = start
            self.end = end
            self.text = text
            self.no_speech_prob = no_speech_prob
            self.avg_logprob = avg_logprob

    seg1 = MockSegment(0.0, 2.0, "FastAPI uses Pydantic models for validation.", 0.05, -0.3)
    seg2 = MockSegment(2.0, 4.0, "Thank you for watching, please subscribe.", 0.85, -1.5)

    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([seg1, seg2], MagicMock(language="en", duration=4.0))
    wrapper.model = mock_model

    result = wrapper.transcribe("fake.wav", initial_prompt="FastAPI, Pydantic")
    assert result["status"] == "success"
    assert "FastAPI uses Pydantic" in result["text"]
    assert "Thank you for watching" not in result["text"]
    assert result["dropped_segments"] == 1
    assert len(result["segments"]) == 1


def test_whisper_silence_returns_no_speech():
    """Verify FasterWhisperWrapper marks status as no_speech when all segments are silence."""
    wrapper = FasterWhisperWrapper.__new__(FasterWhisperWrapper)
    wrapper.model_size = "mock-whisper"
    wrapper.device = "cpu"
    wrapper.compute_type = "int8"

    class MockSegment:
        def __init__(self, start, end, text, no_speech_prob, avg_logprob):
            self.start = start
            self.end = end
            self.text = text
            self.no_speech_prob = no_speech_prob
            self.avg_logprob = avg_logprob

    seg_silent = MockSegment(0.0, 2.0, "...", 0.95, -2.1)
    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([seg_silent], MagicMock(language="en", duration=2.0))
    wrapper.model = mock_model

    result = wrapper.transcribe("silent.wav")
    assert result["status"] == "no_speech"
    assert result["text"] == ""

    transcript, speech_detected = parse_whisper_result(result)
    assert transcript == ""
    assert speech_detected is False


def test_whisper_initial_prompt_forwarded():
    """Verify initial_prompt with candidate/question skills is forwarded to model.transcribe."""
    wrapper = FasterWhisperWrapper.__new__(FasterWhisperWrapper)
    wrapper.model_size = "mock-whisper"
    wrapper.device = "cpu"
    wrapper.compute_type = "int8"

    mock_model = MagicMock()
    mock_model.transcribe.return_value = ([], MagicMock(language="en", duration=0.0))
    wrapper.model = mock_model

    wrapper.transcribe("fake.wav", initial_prompt="Technical interview answer. Terms: Kubernetes, Docker")
    _, kwargs = mock_model.transcribe.call_args
    assert kwargs.get("initial_prompt") == "Technical interview answer. Terms: Kubernetes, Docker"
    assert kwargs.get("temperature") == 0.0
    assert kwargs.get("condition_on_previous_text") is False


def test_weasyprint_failure_returns_503(monkeypatch):
    """Verify WeasyPrint rendering failure returns a clean 503 status code with GTK3 instructions."""
    db = SessionLocal()
    try:
        user = User(
            email=f"pdf_user_{uuid.uuid4().hex[:6]}@example.com",
            hashed_password=get_password_hash("testpass"),
            full_name="PDF Candidate"
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        interview = Interview(
            user_id=user.id,
            duration_seconds=120,
            overall_score=85.0
        )
        db.add(interview)
        db.commit()
        db.refresh(interview)
        token = create_access_token({"sub": str(user.id)})

        # Mock render_weasyprint_pdf to simulate missing GTK3 runtime error
        def mock_failing_render(report):
            raise OSError("cannot load library 'gobject-2.0-0': error 0x7e. GTK3 runtime missing.")

        monkeypatch.setattr("backend.app.api.interviews.render_weasyprint_pdf", mock_failing_render)

        # 1. Test GET /interviews/{id}/pdf
        res_get = client.get(
            f"/api/interviews/{interview.id}/pdf",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert res_get.status_code == 503
        assert "PDF generation service is currently unavailable" in res_get.json()["detail"]
        assert "GTK3" in res_get.json()["detail"]

        # 2. Test POST /interviews/preview-pdf
        preview_payload = {
            "duration_seconds": 60,
            "overall_score": 75.0,
            "question_results": []
        }
        res_post = client.post(
            "/api/interviews/preview-pdf",
            json=preview_payload
        )
        assert res_post.status_code == 503
        assert "PDF generation service is currently unavailable" in res_post.json()["detail"]
        assert "GTK3" in res_post.json()["detail"]
    finally:
        db.close()


def test_in_memory_rate_limiter_triggers_429():
    """Verify in-memory rate limiter enforces request limits and returns HTTP 429 with Retry-After header."""
    from backend.app.rate_limiter import InMemoryRateLimiter
    from fastapi import Request, HTTPException

    limiter = InMemoryRateLimiter()
    limiter.reset()

    # Create mock request with client host
    mock_req = MagicMock(spec=Request)
    mock_req.client = MagicMock(host="192.168.1.100")
    mock_req.headers = {}

    # Force enabled
    limiter.is_enabled = lambda: True

    # 3 allowed requests
    for _ in range(3):
        limiter.check(mock_req, "test_endpoint", limit_per_minute=3)

    # 4th request must raise HTTPException 429
    with pytest.raises(HTTPException) as exc_info:
        limiter.check(mock_req, "test_endpoint", limit_per_minute=3)

    assert exc_info.value.status_code == 429
    assert "Rate limit exceeded" in exc_info.value.detail
    assert "Retry-After" in exc_info.value.headers


def test_clean_transcript_text_sentences():
    """Verify Whisper transcript cleanup produces properly capitalized and punctuated sentences."""
    from speech.transcribe import _clean_transcript_text

    assert _clean_transcript_text("  python uses   gil for memory safety  ") == "Python uses gil for memory safety."
    assert _clean_transcript_text("Node.js uses an event loop ,and handles async I/O") == "Node.js uses an event loop, and handles async I/O."
    assert _clean_transcript_text("") == ""


def test_sentence_alignment_and_no_false_contradiction():
    """Verify multi-sentence paraphrased answers score high without NLI false-positive contradiction."""
    from backend.app.evaluator import AnswerEvaluator

    ev = AnswerEvaluator()
    res = ev.evaluate(
        "What is a generator function in Python?",
        (
            "So basically in Python a generator uses yield instead of return. "
            "It evaluates lazily on demand rather than allocating the entire list in memory upfront. "
            "That gives constant memory usage for large streams."
        ),
        "A generator function uses the yield keyword to produce values lazily on demand, avoiding full upfront memory allocation."
    )
    assert res["score_type"] in {"sentence_transformer", "heuristic score"}
    assert res["final_score"] >= 55.0, f"Expected heuristic score >= 55, got {res}"
    assert res["semantic_similarity"] >= 20.0
    assert res["incorrect_claims"] == []


