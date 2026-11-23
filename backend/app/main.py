from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd
import tempfile
import os
import logging
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, Response, FileResponse
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from typing import Optional, Any, Dict, Tuple, List
from sqlalchemy.orm import Session
from speech.transcribe import get_whisper_model, parse_whisper_result
from backend.app.evaluator import AnswerEvaluator
from nlp.answer_analyzer import extract_key_concepts
from backend.app.questions import get_interview_questions, generate_personalized_questions
from backend.app.speech_analyzer import SpeechAnalyzer
from computer_vision.visual_analyzer import process_visual_observations, VisualAnalysisRequest, VisualAnalysisResponse
from backend.app.database import create_database_if_not_exists, ensure_schema_updates, engine, Base, get_db
import backend.app.models  # Ensures all models (User, Interview, QuestionResult, UserProfile) are loaded into Base metadata
from backend.app.api import interviews, auth, profile, admin
from backend.app.auth import get_current_user_optional
from backend.app.audio_validator import validate_audio_recording, SafeTemporaryAudioFile
from ml.rubric_utils import compute_concept_coverage, compute_keyword_alignment, compute_technical_depth
from backend.app.rate_limiter import rate_limit

logger = logging.getLogger(__name__)

MODEL_FILE = os.path.join("ml", "models", "answer_scorer.joblib")

# ==============================
# APPLICATION LIFESPAN & INITIALIZATION
# ==============================

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting up via lifespan handler...")
    try:
        create_database_if_not_exists()
        Base.metadata.create_all(bind=engine)
        ensure_schema_updates()
        logger.info("Database startup initialization complete.")
    except Exception as e:
        logger.warning("Database initialization notice: %s. Running API in stateless evaluation mode.", e)

    # Ensure uploads directory structure exists
    os.makedirs("uploads/resumes", exist_ok=True)
    os.makedirs("uploads/avatars", exist_ok=True)

    yield
    logger.info("Application shutting down...")


app = FastAPI(
    title="AI Interview Analyzer API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Database API Routers
# Primary consistent /api namespace
app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(interviews.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

# Backward-compatible un-prefixed routers for test suites
app.include_router(auth.router)
app.include_router(interviews.router)
app.include_router(admin.router)

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#1677FF"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>'
    return Response(content=svg, media_type="image/svg+xml")

@app.get("/style.css", include_in_schema=False)
def get_style_css():
    return FileResponse("frontend/style.css", media_type="text/css")

@app.get("/script.js", include_in_schema=False)
def get_script_js():
    return FileResponse("frontend/script.js", media_type="application/javascript")

if os.path.exists("frontend/assets"):
    app.mount("/assets", StaticFiles(directory="frontend/assets"), name="frontend_assets")

if os.path.exists("frontend"):
    app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend_dir")

os.makedirs("uploads/resumes", exist_ok=True)
os.makedirs("uploads/avatars", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/", include_in_schema=False)
@app.get("/dashboard", include_in_schema=False)
@app.get("/start-interview", include_in_schema=False)
@app.get("/device-check", include_in_schema=False)
@app.get("/interview", include_in_schema=False)
@app.get("/results", include_in_schema=False)
@app.get("/profile", include_in_schema=False)
@app.get("/analytics", include_in_schema=False)
@app.get("/reports", include_in_schema=False)
@app.get("/admin", include_in_schema=False)
def serve_spa():
    return FileResponse("frontend/index.html", media_type="text/html")

# Root mount for profile subpaths (e.g. /profile/analytics) for existing test suites
app.include_router(profile.router)

# ==============================
# LOAD MODELS & SINGLETONS
# ==============================

logger.info("Loading scoring model...")
scoring_model = joblib.load(MODEL_FILE) if os.path.exists(MODEL_FILE) else None

logger.info("Loading embedding model...")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

logger.info("Loading faster-whisper model...")
whisper_model = get_whisper_model()

logger.info("Initializing AnswerEvaluator...")
evaluator = AnswerEvaluator(embedding_model)

logger.info("Initializing SpeechAnalyzer...")
speech_analyzer = SpeechAnalyzer()

logger.info("All model singletons successfully initialized.")


# ==============================
# REQUEST MODEL
# ==============================

class ScoreRequest(BaseModel):
    question: str
    candidate_answer: str
    reference_answer: str


# ==============================
# HEALTH
# ==============================

@app.get("/api/health")
@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "AI Interview Analyzer"
    }


# ==============================
# INTERVIEW QUESTIONS
# ==============================

class QuestionsRequest(BaseModel):
    count: Optional[int] = 5
    difficulty: Optional[str] = None
    role: Optional[str] = None
    experience_level: Optional[str] = None
    interview_type: Optional[str] = None
    parsed_resume: Optional[dict] = None


class ReferenceAnswersRequest(BaseModel):
    question_ids: List[int]


def _build_candidate_profile_context(
    source: Any,
    current_user: Optional[backend.app.models.User],
    db: Session
) -> Tuple[Optional[Dict[str, Any]], int, Optional[str], Optional[str], Optional[str], Optional[str]]:
    """
    Consolidated helper to build candidate profile context, parameters, and resume data
    shared across GET and POST /interview/questions.
    """
    if isinstance(source, dict):
        count = int(source.get("count") or 5)
        difficulty = source.get("difficulty")
        role = source.get("role")
        experience_level = source.get("experience_level")
        interview_type = source.get("interview_type")
        parsed_resume = source.get("parsed_resume")
    elif hasattr(source, "count"):
        count = int(source.count or 5)
        difficulty = getattr(source, "difficulty", None)
        role = getattr(source, "role", None)
        experience_level = getattr(source, "experience_level", None)
        interview_type = getattr(source, "interview_type", None)
        parsed_resume = getattr(source, "parsed_resume", None)
    else:
        count = 5
        difficulty = role = experience_level = interview_type = parsed_resume = None

    valid_count = max(1, min(count, 20))
    profile_dict = None

    if current_user:
        user_prof = db.query(backend.app.models.UserProfile).filter(
            backend.app.models.UserProfile.user_id == current_user.id
        ).first()
        if user_prof:
            profile_dict = {
                "name": user_prof.name,
                "education": user_prof.education,
                "college": user_prof.college,
                "experience_type": user_prof.experience_type,
                "years_of_experience": user_prof.years_of_experience,
                "target_role": role or user_prof.target_role,
                "skills": user_prof.skills,
                "programming_languages": user_prof.programming_languages,
                "projects": user_prof.projects,
                "resume_text": user_prof.resume_text,
                "resume_filename": user_prof.resume_filename,
                "parsed_resume": parsed_resume or user_prof.parsed_resume,
                "job_description": user_prof.job_description,
                "interview_difficulty": difficulty or user_prof.interview_difficulty,
                "experience_level": experience_level,
                "interview_type": interview_type
            }

    if not profile_dict:
        profile_dict = {
            "target_role": role or "Software Engineer",
            "interview_difficulty": difficulty or "Intermediate",
            "experience_level": experience_level or "Mid Level",
            "interview_type": interview_type or "Mixed Interview",
            "parsed_resume": parsed_resume
        }
    elif parsed_resume:
        profile_dict["parsed_resume"] = parsed_resume

    return profile_dict, valid_count, difficulty, role, experience_level, interview_type


@app.get("/api/interview/questions")
@app.get("/interview/questions")
def get_questions(
    count: int = Query(default=5, ge=1, le=20),
    difficulty: Optional[str] = None,
    role: Optional[str] = None,
    experience_level: Optional[str] = None,
    interview_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional)
):
    params = {
        "count": count,
        "difficulty": difficulty,
        "role": role,
        "experience_level": experience_level,
        "interview_type": interview_type
    }
    profile_dict, valid_count, diff, r, exp, itype = _build_candidate_profile_context(params, current_user, db)

    raw_questions = generate_personalized_questions(
        profile_data=profile_dict,
        num_questions=valid_count,
        difficulty=diff,
        role=r,
        experience_level=exp,
        interview_type=itype,
        db=db,
        user_id=current_user.id if current_user else None
    )

    if not raw_questions:
        raise HTTPException(
            status_code=404,
            detail="No suitable academic interview questions found in active pool."
        )

    # Strictly serialize via QuestionPublic: NEVER expose reference_answer or evaluation_spec!
    public_questions = []
    for q in raw_questions:
        public_questions.append({
            "id": q["id"],
            "question": q["question"],
            "question_text": q.get("question_text", q["question"]),
            "source_id": q.get("source_id", ""),
            "category": q.get("category", "Academic Technical"),
            "difficulty": q.get("difficulty", diff or "Medium"),
            "role": q.get("role", r or "Software Engineer"),
            "skill": q.get("skill")
        })

    return {
        "status": "success",
        "personalized": profile_dict is not None,
        "count": len(public_questions),
        "questions": public_questions,
        "matched_skills": getattr(raw_questions, "matched_skills", []),
        "unmatched_skills": getattr(raw_questions, "unmatched_skills", []),
        "notice": getattr(raw_questions, "notice", None)
    }


@app.post("/api/interview/questions")
@app.post("/interview/questions")
def get_questions_post(
    req: QuestionsRequest,
    db: Session = Depends(get_db),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional)
):
    profile_dict, valid_count, diff, r, exp, itype = _build_candidate_profile_context(req, current_user, db)

    raw_questions = generate_personalized_questions(
        profile_data=profile_dict,
        num_questions=valid_count,
        difficulty=diff,
        role=r,
        experience_level=exp,
        interview_type=itype,
        db=db,
        user_id=current_user.id if current_user else None
    )

    if not raw_questions:
        raise HTTPException(
            status_code=404,
            detail="No suitable academic interview questions found in active pool."
        )

    # Strictly serialize via QuestionPublic: NEVER expose reference_answer or evaluation_spec!
    public_questions = []
    for q in raw_questions:
        public_questions.append({
            "id": q["id"],
            "question": q["question"],
            "question_text": q.get("question_text", q["question"]),
            "source_id": q.get("source_id", ""),
            "category": q.get("category", "Academic Technical"),
            "difficulty": q.get("difficulty", diff or "Medium"),
            "role": q.get("role", r or "Software Engineer"),
            "skill": q.get("skill")
        })

    return {
        "status": "success",
        "personalized": profile_dict is not None,
        "count": len(public_questions),
        "questions": public_questions,
        "matched_skills": getattr(raw_questions, "matched_skills", []),
        "unmatched_skills": getattr(raw_questions, "unmatched_skills", []),
        "notice": getattr(raw_questions, "notice", None)
    }


@app.post("/api/interview/reference-answers")
@app.post("/interview/reference-answers")
def get_reference_answers(
    req: ReferenceAnswersRequest,
    db: Session = Depends(get_db)
):
    """
    Dedicated endpoint to fetch reference answers solely for the post-interview final report.
    Guarantees questions endpoints NEVER leak reference answers.
    Restricted to at most 20 question IDs per request.
    """
    if len(req.question_ids) > 20:
        raise HTTPException(
            status_code=400,
            detail="Maximum 20 question IDs allowed per request."
        )

    questions = db.query(backend.app.models.Question).filter(
        backend.app.models.Question.id.in_(req.question_ids)
    ).all()

    ref_map = {}
    for q in questions:
        ref_map[str(q.id)] = q.reference_answer or "Not available"

    return {
        "status": "success",
        "reference_answers": ref_map
    }


# ==============================
# ENVIRONMENT & SECURITY CONFIGURATION
# ==============================

def is_legacy_scoring_enabled() -> bool:
    """
    Checks if legacy score prediction is permitted.
    In production (default), legacy evaluation endpoint is disabled to prevent
    bypassing canonical server-side database ground truth evaluation.
    Only enabled when ALLOW_LEGACY_SCORING='true' or APP_ENV='testing'.
    """
    env = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "production")).lower()
    return env == "testing" or os.getenv("ALLOW_LEGACY_SCORING", "false").lower() == "true"


def is_test_fallback_allowed() -> bool:
    """
    Checks if the standalone unit-test fallback is permitted on /evaluate-answer.
    In production (default), 'question_id' is strictly mandatory and all evaluations MUST
    retrieve canonical reference answers server-side from MySQL.
    The fallback is strictly restricted to isolated test runners when
    ALLOW_TEST_FALLBACK='true' or APP_ENV='testing'.
    """
    env = os.getenv("APP_ENV", os.getenv("ENVIRONMENT", "production")).lower()
    return env == "testing" or os.getenv("ALLOW_TEST_FALLBACK", "false").lower() == "true"


# ==============================
# LEGACY TEXT SCORE
# ==============================

@app.post("/api/predict-score")
@app.post("/predict-score")
def predict_score(request: ScoreRequest):
    if not is_legacy_scoring_enabled():
        raise HTTPException(
            status_code=403,
            detail="Legacy evaluation endpoint '/predict-score' is disabled in production. Use canonical '/evaluate-answer' with a valid question_id."
        )

    eval_result = evaluator.evaluate(
        question=request.question,
        candidate_answer=request.candidate_answer,
        reference_answer=request.reference_answer
    )

    answer_embedding = embedding_model.encode([request.candidate_answer])
    reference_embedding = embedding_model.encode([request.reference_answer])
    question_embedding = embedding_model.encode([request.question])

    question_similarity = float(cosine_similarity(question_embedding, answer_embedding)[0][0])
    reference_similarity = float(cosine_similarity(reference_embedding, answer_embedding)[0][0])

    sem_similarity_for_rf = reference_similarity if (request.reference_answer and request.reference_answer.strip()) else question_similarity
    cov = compute_concept_coverage(request.question, request.candidate_answer)
    align = compute_keyword_alignment(request.question, request.candidate_answer)
    depth = compute_technical_depth(request.candidate_answer)

    features = pd.DataFrame([{
        "semantic_similarity": max(0.0, min(1.0, sem_similarity_for_rf)),
        "question_length": len(request.question),
        "answer_length": len(request.candidate_answer),
        "concept_coverage": cov,
        "keyword_alignment": align,
        "technical_depth": depth
    }])

    try:
        rf_predicted = float(np.clip(scoring_model.predict(features)[0], 0, 100))
    except Exception:
        rf_predicted = eval_result["final_score"]

    return {
        "question_similarity": round(question_similarity, 4),
        "reference_similarity": round(reference_similarity, 4),
        "question_length": len(request.question),
        "answer_length": len(request.candidate_answer),
        "predicted_score": round(rf_predicted, 2),
        "rf_predicted_score": round(rf_predicted, 2),
        "evaluation": eval_result
    }


class EvaluateAnswerRequest(BaseModel):
    question_id: Optional[int] = None
    question: Optional[str] = ""
    candidate_answer: str
    reference_answer: Optional[str] = ""  # Client-supplied value is ignored for security
    evaluation_spec: Optional[dict] = None  # Client-supplied rubric is ignored for security
    speech_analysis: Optional[dict] = None
    visual_analysis: Optional[dict] = None
    attempt_number: Optional[int] = 1


# ==============================
# ANSWER EVALUATION (STAGE 2: SECURE MULTI-FACTOR EVALUATION)
# ==============================

@app.post("/api/evaluate-answer", dependencies=[Depends(rate_limit("evaluate", default_limit=60))])
@app.post("/evaluate-answer", dependencies=[Depends(rate_limit("evaluate", default_limit=60))])
def evaluate_answer(
    req: EvaluateAnswerRequest,
    db: Session = Depends(get_db)
):
    """
    Stage 2: Evaluates the candidate's submitted answer with strict backend security:
    - Retrieves the true reference answer directly from the MySQL database.
    - Completely ignores any reference answer or rubric supplied by the client.
    - Validates empty answers, invalid question IDs, and inactive questions.
    - Strictly omits the reference answer and rubric from the returned JSON response.
    """
    cand_text = (req.candidate_answer or "").strip()

    # Rule E: Empty answer or whitespace detection
    if not cand_text:
        return {
            "status": "success",
            "question_id": req.question_id,
            "score": 0.0,
            "predicted_score": 0.0,
            "final_score": 0.0,
            "technical_score": 0.0,
            "relevance_score": 0.0,
            "concept_coverage": 0.0,
            "completeness": 0.0,
            "semantic_similarity": 0.0,
            "correct_concepts": [],
            "missing_concepts": [],
            "incorrect_claims": [],
            "strengths": [],
            "weaknesses": ["No answer provided. Please articulate your technical response to receive evaluation."],
            "areas_for_improvement": ["No answer provided."],
            "explanation": "No response was recorded for evaluation.",
            "ai_feedback": "Please speak or write your answer clearly before submitting.",
            "improvement_suggestions": ["Ensure your microphone is active and provide a substantive explanation."],
            "speech_analysis": req.speech_analysis or {},
            "visual_analysis": req.visual_analysis or {},
            "attempt_number": req.attempt_number or 1
        }

    actual_question = ""
    actual_ref_answer = ""
    actual_spec = None

    if req.question_id is not None:
        if req.question_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid question_id. Must be a positive integer."
            )

        # 1. Secure Server-Side Lookup by question_id
        q_obj = db.query(backend.app.models.Question).filter(
            backend.app.models.Question.id == req.question_id
        ).first()

        if not q_obj:
            raise HTTPException(
                status_code=404,
                detail=f"Question with ID {req.question_id} not found in question bank."
            )

        if q_obj.is_active != 1:
            raise HTTPException(
                status_code=400,
                detail=f"Question with ID {req.question_id} is inactive or quarantined and cannot be used for live evaluation."
            )

        actual_question = q_obj.question_text
        actual_ref_answer = q_obj.reference_answer
        key_concepts = extract_key_concepts(actual_ref_answer)
        actual_spec = {
            "expected_answer": actual_ref_answer,
            "required_concepts": key_concepts[:5],
            "rubric": {"accuracy": 60, "clarity": 40}
        }
    else:
        # question_id is missing: strictly forbidden in production
        if not is_test_fallback_allowed():
            raise HTTPException(
                status_code=400,
                detail="Field 'question_id' is mandatory. Answer evaluation must reference a verified academic question from the database."
            )

        # Standalone isolated unit-test fallback (strictly forbidden in production)
        if req.question and req.question.strip():
            # 2. Lookup by question text in active database pool
            q_match = db.query(backend.app.models.Question).filter(
                backend.app.models.Question.question_text == req.question.strip(),
                backend.app.models.Question.is_active == 1
            ).first() if db else None

            if q_match:
                actual_question = q_match.question_text
                actual_ref_answer = q_match.reference_answer
                key_concepts = extract_key_concepts(actual_ref_answer)
                actual_spec = {
                    "expected_answer": actual_ref_answer,
                    "required_concepts": key_concepts[:5],
                    "rubric": {"accuracy": 60, "clarity": 40}
                }
            else:
                # Fallback for standalone rule test harnesses with custom test strings
                actual_question = req.question.strip()
                actual_ref_answer = req.reference_answer or ""
                actual_spec = req.evaluation_spec
        else:
            raise HTTPException(
                status_code=400,
                detail="Field 'question_id' is mandatory for answer evaluation."
            )

    # Perform evaluation against verified reference answer
    eval_result = evaluator.evaluate(
        question=actual_question,
        candidate_answer=cand_text,
        reference_answer=actual_ref_answer,
        evaluation_spec=actual_spec
    )

    # Optional RF estimation for informational telemetry (computed securely by AnswerEvaluator)
    rf_score = eval_result.get("rf_predicted_score")

    # Secure Response: reference_answer, expected_answer, and confidential rubric are OMITTED!
    return {
        "status": "success",
        "question_id": req.question_id,
        "score": eval_result["final_score"],
        "predicted_score": eval_result["final_score"],
        "rf_predicted_score": rf_score,
        "academic_classification": eval_result.get("academic_classification"),
        "academic_confidence": eval_result.get("academic_confidence"),
        "final_score": eval_result["final_score"],
        "technical_score": eval_result["final_score"],
        "relevance_score": eval_result["relevance_score"],
        "concept_coverage": eval_result["concept_coverage"],
        "completeness": eval_result.get("completeness", eval_result.get("final_score", 0.0)),
        "semantic_similarity": eval_result["semantic_similarity"],
        "correct_concepts": eval_result.get("correct_concepts", []),
        "missing_concepts": eval_result.get("missing_concepts", []),
        "incorrect_claims": eval_result.get("incorrect_claims", []),
        "contradictions_detected": eval_result.get("contradictions_detected", []),
        "has_contradiction": eval_result.get("has_contradiction", False),
        "strengths": eval_result.get("strengths", []),
        "weaknesses": eval_result.get("weaknesses", []),
        "areas_for_improvement": eval_result.get("weaknesses", []),
        "explanation": eval_result.get("explanation", ""),
        "ai_feedback": eval_result.get("feedback", ""),
        "improvement_suggestions": eval_result.get("improvement_suggestions", []),
        "speech_analysis": req.speech_analysis or {},
        "visual_analysis": req.visual_analysis or {},
        "attempt_number": req.attempt_number or 1
    }


# ==============================
# AUDIO RECORDING VALIDATION & UPLOAD (PART B STEP 4)
# ==============================

@app.post("/api/interview/audio/upload", dependencies=[Depends(rate_limit("audio_upload", default_limit=30))])
@app.post("/interview/audio/upload", dependencies=[Depends(rate_limit("audio_upload", default_limit=30))])
async def upload_interview_audio(
    audio: UploadFile = File(...),
    question_id: Optional[int] = Form(None),
    duration_seconds: Optional[float] = Form(None),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Validates uploaded audio recording for interview questions.
    Performs server-side validation on MIME type, container magic bytes,
    file size (max 25MB), and duration (1.0s to 300.0s).
    Does NOT modify Whisper or perform STT (strictly reserved for Step 5).
    Does NOT leak reference answers, rubrics, or evaluation specifications.
    """
    # 1. Verify question_id if provided
    if question_id is not None:
        if question_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Field 'question_id' must be a positive integer."
            )
        q_obj = db.query(backend.app.models.Question).filter(
            backend.app.models.Question.id == question_id
        ).first()
        if not q_obj:
            raise HTTPException(
                status_code=404,
                detail=f"Question with ID {question_id} not found in question bank."
            )
        if q_obj.is_active != 1:
            raise HTTPException(
                status_code=400,
                detail=f"Question with ID {question_id} is inactive or quarantined and cannot be used."
            )

    # 2. Read content safely
    content = await audio.read()

    # 3. Server-side Audio Validation (MIME, magic bytes, size, duration)
    validation_info = validate_audio_recording(
        content=content,
        filename=audio.filename,
        content_type=audio.content_type,
        reported_duration=duration_seconds
    )

    # 4. Safe temporary lifecycle test
    with SafeTemporaryAudioFile(content, suffix=validation_info["format"]) as temp_audio_path:
        assert os.path.exists(temp_audio_path), "Temporary file must exist during active scope"

    # Temporary file is guaranteed to be deleted immediately after context exit
    return {
        "status": "valid",
        "message": "Audio recording validated successfully.",
        "filename": validation_info["sanitized_filename"],
        "format": validation_info["format"],
        "content_type": validation_info["content_type"],
        "size_bytes": validation_info["size_bytes"],
        "duration_seconds": validation_info["duration_seconds"],
        "question_id": question_id
    }


# ==============================
# AUDIO TRANSCRIPTION (PART B STEP 5 DECOUPLED STT)
# ==============================

@app.post("/api/transcribe-audio", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
@app.post("/api/interview/audio/transcribe", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
@app.post("/transcribe-audio", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
@app.post("/interview/audio/transcribe", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
async def transcribe_audio(
    audio: UploadFile = File(...),
    question_id: Optional[int] = Form(None),
    session_id: Optional[int] = Form(None),
    candidate_skills: Optional[str] = Form(None),
    question_skill: Optional[str] = Form(None),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Decoupled Speech-to-Text transcription endpoint.
    Performs server-side validation on audio format, magic bytes, and duration.
    Transcribes audio using Whisper AI without triggering immediate answer grading.
    Returns verbatim transcript and speech fluency metrics for candidate review and editing.
    """
    # 1. Validate question_id if provided
    if question_id is not None:
        if question_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Field 'question_id' must be a positive integer."
            )
        q_obj = db.query(backend.app.models.Question).filter(
            backend.app.models.Question.id == question_id
        ).first()
        if not q_obj:
            raise HTTPException(
                status_code=404,
                detail=f"Question with ID {question_id} not found in question bank."
            )

    # 2. Read audio content safely
    content = await audio.read()

    # 3. Server-side Audio Validation (MIME, magic bytes, size, duration)
    validation_info = validate_audio_recording(
        content=content,
        filename=audio.filename,
        content_type=audio.content_type
    )

    # 4. Formulate technical vocabulary prompt
    prompt_terms = []
    if candidate_skills:
        prompt_terms.extend([s.strip() for s in candidate_skills.split(",") if s.strip()])
    if question_skill and question_skill.strip() and question_skill.strip() not in prompt_terms:
        prompt_terms.append(question_skill.strip())
    initial_prompt = f"Technical interview answer. Terms: {', '.join(prompt_terms)}" if prompt_terms else None

    # 5. Transcribe safely within temporary file scope
    suffix = f".{validation_info['format']}"
    with SafeTemporaryAudioFile(content, suffix=suffix) as temp_audio_path:
        # Run Whisper STT in worker thread to prevent blocking FastAPI async event loop
        result = await run_in_threadpool(
            whisper_model.transcribe,
            temp_audio_path,
            initial_prompt=initial_prompt
        )
        candidate_answer, speech_detected = parse_whisper_result(result)
        speech_analysis = speech_analyzer.analyze(result, temp_audio_path)

    # 6. Handle empty or no-speech audio
    if not speech_detected or not candidate_answer:
        return {
            "status": "no_speech",
            "speech_detected": False,
            "transcript": "",
            "message": "No speech detected — please check your mic and try again.",
            "speech_analysis": speech_analysis,
            "audio_metadata": validation_info
        }

    return {
        "status": "success",
        "speech_detected": True,
        "transcript": candidate_answer,
        "message": "Audio transcribed successfully.",
        "speech_analysis": speech_analysis,
        "language": result.get("language", "en"),
        "audio_metadata": validation_info
    }


# ==============================
# AUDIO → TRANSCRIPT → SCORE
# ==============================

@app.post("/api/transcribe-and-score", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
@app.post("/transcribe-and-score", dependencies=[Depends(rate_limit("transcribe", default_limit=30))])
async def transcribe_and_score(
    audio: UploadFile = File(...),
    question: str = Form(...),
    reference_answer: Optional[str] = Form("")
):

    temp_path = None

    try:
        content = await audio.read()

        # Validate uploaded audio payload before downstream processing
        validate_audio_recording(
            content=content,
            filename=audio.filename,
            content_type=audio.content_type
        )

        # Save uploaded audio temporarily
        suffix = os.path.splitext(
            audio.filename or ".wav"
        )[1]

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_file:

            temp_path = temp_file.name
            temp_file.write(content)

        # ==============================
        # WHISPER TRANSCRIPTION & NO-SPEECH CHECK
        # ==============================

        result = await run_in_threadpool(
            whisper_model.transcribe,
            temp_path
        )

        candidate_answer, speech_detected = parse_whisper_result(result)
        speech_analysis = speech_analyzer.analyze(result, temp_path)

        # 1. No speech detected or empty transcript
        if not speech_detected or not candidate_answer:
            empty_eval = {
                "relevance_score": 0.0,
                "semantic_similarity": 0.0,
                "answer_completeness": 0.0,
                "concept_coverage": 0.0,
                "final_score": 0.0,
                "strengths": [],
                "weaknesses": ["No speech or answer detected."],
                "feedback": "No answer detected. Please record your answer and try again."
            }
            return {
                "filename": audio.filename or "audio.wav",
                "transcript": "",
                "speech_detected": False,
                "question_similarity": 0,
                "reference_similarity": 0,
                "question_length": len(question),
                "answer_length": 0,
                "predicted_score": 0,
                "status": "no_answer",
                "message": "No answer detected. Please record your answer and try again.",
                "evaluation": empty_eval,
                "speech_analysis": speech_analysis
            }

        # 2. Fewer than 3 meaningful words validation
        words = [w for w in candidate_answer.split() if w.strip()]
        if len(words) < 3:
            short_eval = {
                "relevance_score": 0.0,
                "semantic_similarity": 0.0,
                "answer_completeness": 0.0,
                "concept_coverage": 0.0,
                "final_score": 0.0,
                "strengths": [],
                "weaknesses": ["Answer is too short to evaluate."],
                "feedback": "Answer too short. Please provide a more complete answer."
            }
            return {
                "filename": audio.filename or "audio.wav",
                "transcript": candidate_answer,
                "speech_detected": True,
                "question_similarity": 0,
                "reference_similarity": 0,
                "question_length": len(question),
                "answer_length": len(candidate_answer),
                "predicted_score": 0,
                "status": "answer_too_short",
                "message": "Answer too short. Please provide a more complete answer.",
                "evaluation": short_eval,
                "speech_analysis": speech_analysis
            }

        # ==============================
        # EVALUATE WITH ANSWER EVALUATOR
        # ==============================
        eval_result = evaluator.evaluate(
            question=question,
            candidate_answer=candidate_answer,
            reference_answer=reference_answer
        )

        return {
            "filename": audio.filename or "audio.wav",
            "transcript": candidate_answer,
            "speech_detected": True,
            "question_similarity": round(
                eval_result["relevance_score"] / 100.0, 4
            ),
            "reference_similarity": round(
                eval_result["semantic_similarity"] / 100.0, 4
            ),
            "question_length": len(question),
            "answer_length": len(candidate_answer),
            "predicted_score": eval_result["final_score"],
            "relevance_score": eval_result["relevance_score"],
            "concept_coverage": eval_result["concept_coverage"],
            "completeness": eval_result.get("completeness", eval_result.get("final_score", 0.0)),
            "strengths": eval_result["strengths"],
            "areas_for_improvement": eval_result["weaknesses"],
            "ai_feedback": eval_result["feedback"],
            "status": "success",
            "evaluation": eval_result,
            "speech_analysis": speech_analysis
        }

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/api/visual-analysis", response_model=VisualAnalysisResponse)
@app.post("/visual-analysis", response_model=VisualAnalysisResponse)
def analyze_visual_signals(req: VisualAnalysisRequest):
    """
    Endpoint for analyzing aggregated live webcam observations collected during an interview question answer.
    Does NOT alter /predict-score or ML models.
    """
    result = process_visual_observations(req.dict())
    return result
