from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse, Response, FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.concurrency import run_in_threadpool
from urllib.parse import urlparse
from pydantic import BaseModel
import joblib
import numpy as np
import pandas as pd
import tempfile
import os
import json
import uuid
import logging
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, Response, FileResponse

from typing import Optional, Any, Dict, Tuple, List
from sqlalchemy.orm import Session, joinedload
from speech.transcribe import get_whisper_model, parse_whisper_result
from backend.app.evaluator import AnswerEvaluator
from nlp.answer_analyzer import extract_key_concepts, compute_tfidf_similarity
from backend.app.questions import get_interview_questions, generate_personalized_questions, record_question_history, _format_question_deck_item, _load_user_history
from ml.ml_pipeline.question_selector import compute_adaptive_difficulty, select_adaptive_next_question
from backend.app.speech_analyzer import SpeechAnalyzer
from computer_vision.visual_analyzer import process_visual_observations, VisualAnalysisRequest, VisualAnalysisResponse
from backend.app.database import create_database_if_not_exists, ensure_schema_updates, engine, Base, get_db
import backend.app.models  # Ensures all models (User, Interview, QuestionResult, UserProfile) are loaded into Base metadata
from backend.app.api import interviews, auth, profile, admin
from backend.app.auth import get_current_user_optional
from backend.app.audio_validator import validate_audio_recording, SafeTemporaryAudioFile
from backend.app.rate_limiter import rate_limit

logger = logging.getLogger(__name__)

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

_default_origins = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://localhost:3000",
    "http://testserver",
]
_env_origins = [
    o.strip() for o in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()
]
ALLOWED_CORS_ORIGINS = _env_origins or _default_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Requested-With"],
)


@app.middleware("http")
async def security_headers_and_csrf_middleware(request: Request, call_next):
    # Serve SPA HTML when a browser directly navigates/refreshes /admin/<tab>
    if (
        request.method == "GET"
        and request.url.path.startswith("/admin/")
        and "text/html" in (request.headers.get("accept") or "").lower()
        and not request.headers.get("authorization")
    ):
        return FileResponse("frontend/index.html", media_type="text/html")

    # Anti-CSRF Origin validation on mutating admin requests from browser origins
    if request.method in ("POST", "PUT", "PATCH", "DELETE") and (
        request.url.path.startswith("/api/admin") or request.url.path.startswith("/admin")
    ):
        origin = request.headers.get("origin")
        if origin:
            parsed_orig = urlparse(origin)
            orig_root = f"{parsed_orig.scheme}://{parsed_orig.netloc}" if parsed_orig.scheme and parsed_orig.netloc else origin
            host_header = (request.headers.get("host") or "").split(":")[0].lower()
            orig_host = (parsed_orig.hostname or "").lower()
            if orig_root not in ALLOWED_CORS_ORIGINS and orig_host != host_header:
                return JSONResponse(
                    status_code=403,
                    content={"status": "error", "detail": "Cross-origin state-changing request rejected by CSRF policy."},
                )

    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(self), microphone=(self)")
    return response


@app.exception_handler(Exception)
async def global_sanitized_exception_handler(request: Request, exc: Exception):
    """Logs internal tracebacks server-side and never leaks stack traces to clients."""
    logger.exception("Unhandled exception during %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"status": "error", "detail": "An internal server error occurred."},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Returns clean field validation messages without internal Python object reprs or traces."""
    safe_errors = [
        {"loc": list(err.get("loc", [])), "msg": str(err.get("msg", "Invalid input")), "type": str(err.get("type", "value_error"))}
        for err in exc.errors()[:10]
    ]
    return JSONResponse(
        status_code=422,
        content={"status": "error", "detail": safe_errors},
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

if os.path.exists("ml/evaluation"):
    app.mount("/ml-eval-assets", StaticFiles(directory="ml/evaluation"), name="ml_eval_assets")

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
@app.get("/admin/{subpath:path}", include_in_schema=False)
@app.get("/ml-metrics", include_in_schema=False)
def serve_spa():
    return FileResponse("frontend/index.html", media_type="text/html")

# Root mount for profile subpaths (e.g. /profile/analytics) for existing test suites
app.include_router(profile.router)

# ==============================
# LOAD MODELS & SINGLETONS
# ==============================

logger.info("Loading faster-whisper model...")
whisper_model = get_whisper_model()

logger.info("Initializing classical heuristic AnswerEvaluator...")
evaluator = AnswerEvaluator()

logger.info("Initializing SpeechAnalyzer...")
speech_analyzer = SpeechAnalyzer()

logger.info("All classical ML singletons initialized.")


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


class InterviewGenerateRequest(BaseModel):
    role: Optional[str] = None
    skills: Optional[Any] = None
    experience_level: Optional[str] = "Mid Level"
    interview_type: Optional[str] = "Mixed"
    difficulty: Optional[str] = "Medium"
    count: Optional[int] = 5
    num_questions: Optional[int] = None
    mode: Optional[str] = "AUDIO"
    session_id: Optional[str] = None
    parsed_resume: Optional[dict] = None
    record_history: Optional[bool] = True


def _serialize_public_question(
    q: Dict[str, Any],
    default_diff: Optional[str] = None,
    default_role: Optional[str] = None
) -> Dict[str, Any]:
    """Serialize question metadata for public endpoints without ever exposing answers or rubrics."""
    return {
        "id": q["id"],
        "question": q["question"],
        "question_text": q.get("question_text", q["question"]),
        "source_id": q.get("source_id", ""),
        "category": q.get("category", "Academic Technical"),
        "interview_type": q.get("interview_type", "technical"),
        "difficulty": q.get("difficulty", default_diff or "Medium"),
        "is_weak_label": bool(q.get("is_weak_label", True)),
        "role": q.get("role", default_role or "Software Engineer"),
        "skill": q.get("skill")
    }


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
            has_resume = bool(parsed_resume or user_prof.resume_filename)
            profile_dict = {
                "name": user_prof.name,
                "education": user_prof.education,
                "college": user_prof.college,
                "experience_type": user_prof.experience_type,
                "years_of_experience": user_prof.years_of_experience,
                "target_role": role or (user_prof.target_role if has_resume else None),
                "skills": user_prof.skills if has_resume else "",
                "programming_languages": user_prof.programming_languages if has_resume else "",
                "projects": user_prof.projects,
                "resume_text": user_prof.resume_text if has_resume else "",
                "resume_filename": user_prof.resume_filename,
                "parsed_resume": parsed_resume or (user_prof.parsed_resume if has_resume else None),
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
    public_questions = [
        _serialize_public_question(q, default_diff=diff, default_role=r)
        for q in raw_questions
    ]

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
    public_questions = [
        _serialize_public_question(q, default_diff=diff, default_role=r)
        for q in raw_questions
    ]

    return {
        "status": "success",
        "personalized": profile_dict is not None,
        "count": len(public_questions),
        "questions": public_questions,
        "matched_skills": getattr(raw_questions, "matched_skills", []),
        "unmatched_skills": getattr(raw_questions, "unmatched_skills", []),
        "notice": getattr(raw_questions, "notice", None)
    }


@app.post("/api/interview/generate")
@app.post("/interview/generate")
def generate_interview_session(
    req: InterviewGenerateRequest,
    db: Session = Depends(get_db),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional)
):
    """
    ML-driven personalized interview deck generator.
    Respects config difficulty distribution, interview_type split, skill/role cosine relevance,
    MMR topic diversity, user_question_history deduplication, and Easy -> Hard pacing.
    Never leaks reference_answer or ideal_answer prior to candidate submission.
    """
    profile_dict, valid_count, diff, r, exp, itype = _build_candidate_profile_context(req, current_user, db)
    if req.num_questions is not None:
        valid_count = max(1, min(int(req.num_questions), 100))

    if req.skills is not None:
        if isinstance(req.skills, list):
            skill_str = ", ".join(str(s).strip() for s in req.skills if str(s).strip())
        else:
            skill_str = str(req.skills).strip()
        if skill_str:
            existing = (profile_dict.get("skills") or "").strip()
            profile_dict["skills"] = f"{skill_str}, {existing}".strip(", ") if existing else skill_str

    session_id = (req.session_id or "").strip() or f"sess_{uuid.uuid4().hex[:12]}"

    raw_questions = generate_personalized_questions(
        profile_data=profile_dict,
        num_questions=valid_count,
        difficulty=diff,
        role=r,
        experience_level=exp,
        interview_type=itype,
        db=db,
        user_id=current_user.id if current_user else None,
        session_id=session_id,
        record_history=bool(req.record_history),
        mode=req.mode,
    )

    if not raw_questions:
        raise HTTPException(
            status_code=404,
            detail="No suitable interview questions found in active pool."
        )

    public_questions = [
        _serialize_public_question(q, default_diff=diff, default_role=r)
        for q in raw_questions
    ]

    type_counts = {
        "technical": sum(1 for q in public_questions if (q.get("interview_type") or "technical").lower() == "technical"),
        "behavioral": sum(1 for q in public_questions if (q.get("interview_type") or "").lower() == "behavioral"),
    }
    diff_counts = {
        "easy": sum(1 for q in public_questions if (q.get("difficulty") or "").lower() == "easy"),
        "medium": sum(1 for q in public_questions if (q.get("difficulty") or "").lower() == "medium"),
        "hard": sum(1 for q in public_questions if (q.get("difficulty") or "").lower() == "hard"),
    }

    return {
        "status": "success",
        "session_id": session_id,
        "personalized": profile_dict is not None,
        "count": len(public_questions),
        "counts": {**type_counts, **diff_counts},
        "questions": public_questions,
        "matched_skills": getattr(raw_questions, "matched_skills", []),
        "unmatched_skills": getattr(raw_questions, "unmatched_skills", []),
        "relaxation_notice": getattr(raw_questions, "relaxation_notice", None),
        "selection_meta": getattr(raw_questions, "selection_meta", {}),
        "notice": getattr(raw_questions, "notice", None)
    }


@app.get("/api/questions/stats")
@app.get("/questions/stats")
def get_question_bank_stats(db: Session = Depends(get_db)):
    """
    Returns real active question counts per interview type (technical / behavioral / mixed)
    and per mapped UI role from the database `questions` table.
    """
    from ml.ml_pipeline.text_utils import load_role_mapping
    active_qs = db.query(backend.app.models.Question).filter(
        backend.app.models.Question.is_active == 1
    ).all()

    tech_qs = [
        q for q in active_qs
        if (getattr(q, "interview_type", None) or ("behavioral" if "behavioral" in (q.category or "").lower() else "technical")).lower() == "technical"
    ]
    beh_qs = [
        q for q in active_qs
        if (getattr(q, "interview_type", None) or ("behavioral" if "behavioral" in (q.category or "").lower() else "technical")).lower() == "behavioral"
    ]

    role_cfg = (load_role_mapping().get("ui_roles") or {})
    per_role: Dict[str, int] = {}
    for ui_role, info in role_cfg.items():
        ds_roles = {str(r).lower() for r in (info.get("dataset_roles") or [])}
        per_role[ui_role] = sum(1 for q in tech_qs if (q.role or "").strip().lower() in ds_roles)

    return {
        "status": "success",
        "total_active": len(active_qs),
        "by_type": {
            "technical": len(tech_qs),
            "behavioral": len(beh_qs),
            "mixed": len(active_qs),
        },
        "by_role": per_role,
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

    q_sim = compute_tfidf_similarity(request.candidate_answer, request.question or "") / 100.0 if request.question else 0.0
    ref_sim = compute_tfidf_similarity(request.candidate_answer, request.reference_answer or "") / 100.0 if request.reference_answer else 0.0

    return {
        "question_similarity": round(q_sim, 4),
        "reference_similarity": round(ref_sim, 4),
        "question_length": len(request.question),
        "answer_length": len(request.candidate_answer),
        "score_type": "heuristic score",
        "predicted_score": round(eval_result["score"], 2),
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
    q_obj = None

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
                q_obj = q_match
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

    q_category = (getattr(q_obj, "interview_type", None) or getattr(q_obj, "category", None)) if q_obj else None

    # Perform evaluation against verified reference answer
    eval_result = evaluator.evaluate(
        question=actual_question,
        candidate_answer=cand_text,
        reference_answer=actual_ref_answer,
        evaluation_spec=actual_spec,
        question_category=q_category
    )

    return {
        "status": "success",
        "question_id": req.question_id,
        "score_type": "heuristic score",
        "score": eval_result["final_score"],
        "sub_scores": eval_result.get("sub_scores", {}),
        "matched_keywords": eval_result.get("matched_keywords", []),
        "missing_keywords": eval_result.get("missing_keywords", []),
        "predicted_score": eval_result["final_score"],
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
        "what_was_good": eval_result.get("what_was_good", eval_result.get("strengths", [])),
        "what_was_missing": eval_result.get("what_was_missing", eval_result.get("weaknesses", [])),
        "improvement_tips": eval_result.get("improvement_tips", eval_result.get("improvement_suggestions", [])),
        "star_analysis": eval_result.get("star_analysis"),
        "areas_for_improvement": eval_result.get("weaknesses", []),
        "explanation": eval_result.get("explanation", ""),
        "feedback": eval_result.get("feedback", ""),
        "ai_feedback": eval_result.get("feedback", ""),
        "improvement_suggestions": eval_result.get("improvement_suggestions", []),
        "speech_analysis": req.speech_analysis or {},
        "visual_analysis": req.visual_analysis or {},
        "attempt_number": req.attempt_number or 1
    }


class InterviewEvaluateRequest(BaseModel):
    question_id: Optional[int] = None
    question: Optional[str] = ""
    candidate_answer: str
    session_id: Optional[str] = None
    recent_scores: Optional[List[float]] = None
    current_difficulty: Optional[str] = None
    role: Optional[str] = None
    interview_type: Optional[str] = None
    asked_question_ids: Optional[List[int]] = None
    include_next_question: Optional[bool] = False
    speech_analysis: Optional[dict] = None
    visual_analysis: Optional[dict] = None
    attempt_number: Optional[int] = 1


@app.post("/api/interview/evaluate", dependencies=[Depends(rate_limit("evaluate_answer", default_limit=60))])
@app.post("/interview/evaluate", dependencies=[Depends(rate_limit("evaluate_answer", default_limit=60))])
def interview_evaluate_answer(
    req: InterviewEvaluateRequest,
    db: Session = Depends(get_db),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional)
):
    """
    Evaluates a candidate's submitted answer using the non-leaking AnswerEvaluator
    (technical rubric + semantic + keyword/depth + STAR analysis for behavioral questions),
    persists score to user_question_history when session_id is supplied, and returns
    adaptive difficulty progression + next question if requested.
    """
    cand_text = (req.candidate_answer or "").strip()
    if req.question_id is None or req.question_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Field 'question_id' must be a positive integer."
        )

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
            detail=f"Question with ID {req.question_id} is inactive or quarantined."
        )

    q_category = getattr(q_obj, "interview_type", None) or getattr(q_obj, "category", None)
    current_tier = req.current_difficulty or q_obj.difficulty or "Medium"

    if not cand_text:
        adaptive_info = compute_adaptive_difficulty(list(req.recent_scores or []) + [0.0], current_tier=current_tier)
        return {
            "status": "success",
            "question_id": req.question_id,
            "session_id": req.session_id,
            "score": 0.0,
            "final_score": 0.0,
            "what_was_good": [],
            "what_was_missing": ["No answer provided."],
            "ideal_answer": q_obj.reference_answer or "Not available",
            "improvement_tips": ["Provide a complete explanation addressing the core question."],
            "star_analysis": None,
            "adaptive_difficulty": adaptive_info,
            "next_question": None,
            "relevance_score": 0.0,
            "concept_coverage": 0.0,
            "completeness": 0.0,
            "semantic_similarity": 0.0,
            "strengths": [],
            "weaknesses": ["No answer provided."],
            "ai_feedback": "No answer was submitted for this question."
        }

    key_concepts = extract_key_concepts(q_obj.reference_answer or "")
    actual_spec = {
        "expected_answer": q_obj.reference_answer or "",
        "required_concepts": key_concepts[:5],
        "rubric": {"accuracy": 60, "clarity": 40}
    }
    eval_result = evaluator.evaluate(
        question=q_obj.question_text,
        candidate_answer=cand_text,
        reference_answer=q_obj.reference_answer or "",
        evaluation_spec=actual_spec,
        question_category=q_category
    )
    score_val = float(eval_result["final_score"])

    if req.session_id:
        hist = db.query(backend.app.models.UserQuestionHistory).filter(
            backend.app.models.UserQuestionHistory.session_id == req.session_id,
            backend.app.models.UserQuestionHistory.question_id == req.question_id
        ).first()
        if hist:
            hist.score = score_val
        else:
            db.add(backend.app.models.UserQuestionHistory(
                user_id=current_user.id if current_user else None,
                question_id=req.question_id,
                session_id=req.session_id,
                score=score_val
            ))
        try:
            db.commit()
        except Exception as exc:
            db.rollback()
            logger.warning("Could not persist score to user_question_history: %s", exc)

    updated_scores = list(req.recent_scores or []) + [score_val]
    adaptive_info = compute_adaptive_difficulty(updated_scores, current_tier=current_tier)
    next_diff_tier = adaptive_info.get("recommended_difficulty", "medium").capitalize()
    adaptive_info["next_difficulty"] = next_diff_tier

    next_question_public = None
    if req.include_next_question:
        try:
            profile_dict, _, _, r, exp, itype = _build_candidate_profile_context(
                {"count": 1, "difficulty": next_diff_tier, "role": req.role, "interview_type": req.interview_type},
                current_user,
                db
            )
            extra_exclude = set(req.asked_question_ids or []) | {req.question_id}
            if req.session_id:
                sess_hist_ids = {
                    h.question_id for h in db.query(backend.app.models.UserQuestionHistory)
                    .filter(backend.app.models.UserQuestionHistory.session_id == req.session_id)
                    .all()
                }
                extra_exclude |= sess_hist_ids

            active_pool = db.query(backend.app.models.Question).filter(
                backend.app.models.Question.is_active == 1
            ).all()
            hist_map, _ = _load_user_history(db, current_user.id if current_user else None)
            ad_res = select_adaptive_next_question(
                all_active_questions=active_pool,
                recent_scores=updated_scores,
                current_difficulty=current_tier,
                already_asked_ids=extra_exclude,
                role=r,
                skills=(profile_dict or {}).get("skills"),
                interview_type=itype,
                user_history_last_asked=hist_map,
                session_seed=f"{req.session_id or 'adaptive'}_{len(updated_scores)}",
            )
            nq = ad_res.get("question")
            if nq is not None:
                if req.session_id:
                    record_question_history(db, current_user.id if current_user else None, [nq.id], req.session_id)
                nq_item = _format_question_deck_item(nq, [], default_role=r, default_diff=next_diff_tier)
                next_question_public = _serialize_public_question(nq_item, next_diff_tier, r)
        except Exception as exc:
            logger.warning("Adaptive next-question selection failed: %s", exc)

    return {
        "status": "success",
        "question_id": req.question_id,
        "session_id": req.session_id,
        "score_type": "heuristic score",
        "score": score_val,
        "final_score": score_val,
        "sub_scores": eval_result.get("sub_scores", {}),
        "matched_keywords": eval_result.get("matched_keywords", []),
        "missing_keywords": eval_result.get("missing_keywords", []),
        "what_was_good": eval_result.get("what_was_good", eval_result.get("strengths", [])),
        "what_was_missing": eval_result.get("what_was_missing", eval_result.get("weaknesses", [])),
        "ideal_answer": q_obj.reference_answer or "Not available",
        "improvement_tips": eval_result.get("improvement_tips", eval_result.get("improvement_suggestions", [])),
        "star_analysis": eval_result.get("star_analysis"),
        "adaptive_difficulty": adaptive_info,
        "next_question": next_question_public,
        "relevance_score": eval_result["relevance_score"],
        "concept_coverage": eval_result["concept_coverage"],
        "completeness": eval_result.get("completeness", score_val),
        "semantic_similarity": eval_result["semantic_similarity"],
        "correct_concepts": eval_result.get("correct_concepts", []),
        "missing_concepts": eval_result.get("missing_concepts", []),
        "strengths": eval_result.get("strengths", []),
        "weaknesses": eval_result.get("weaknesses", []),
        "feedback": eval_result.get("feedback", ""),
        "explanation": eval_result.get("explanation", ""),
        "ai_feedback": eval_result.get("feedback", "")
    }


@app.get("/api/interview/result/{session_id}")
@app.get("/interview/result/{session_id}")
def get_interview_session_result(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[backend.app.models.User] = Depends(get_current_user_optional)
):
    """
    Returns aggregated session summary: overall_score, per-skill breakdown,
    strengths, weaknesses, improvement tips, and per-question review items.
    Supports either saved numeric Interview.id or generated UUID session_id.
    """
    if session_id.isdigit():
        interview_id = int(session_id)
        interview = (
            db.query(backend.app.models.Interview)
            .options(joinedload(backend.app.models.Interview.question_results))
            .filter(backend.app.models.Interview.id == interview_id)
            .first()
        )
        if not interview:
            raise HTTPException(status_code=404, detail=f"Interview session '{session_id}' not found.")
        if interview.user_id is not None and (not current_user or current_user.id != interview.user_id):
            raise HTTPException(status_code=403, detail="Not authorized to access this interview session.")

        skill_scores: Dict[str, List[float]] = {}
        strengths: List[str] = []
        weaknesses: List[str] = []
        tips: List[str] = []
        questions_out: List[Dict[str, Any]] = []

        for qr in interview.question_results:
            q_score = float(qr.final_score or 0.0)
            q_row = (
                db.query(backend.app.models.Question)
                .filter(backend.app.models.Question.question_text == qr.question)
                .first()
            )
            skill_name = (q_row.skill if q_row and q_row.skill else "General")
            skill_scores.setdefault(skill_name, []).append(q_score)

            for s in (qr.strengths or []):
                if s not in strengths:
                    strengths.append(s)
            for w in (qr.areas_for_improvement or []):
                if w not in weaknesses:
                    weaknesses.append(w)

            questions_out.append({
                "question_number": qr.question_number,
                "question_id": q_row.id if q_row else None,
                "question": qr.question,
                "skill": skill_name,
                "difficulty": q_row.difficulty if q_row else "Medium",
                "score": round(q_score, 1),
                "transcript": qr.transcript or "",
                "ideal_answer": qr.reference_answer or "Not available",
                "strengths": qr.strengths or [],
                "weaknesses": qr.areas_for_improvement or [],
                "feedback": qr.ai_feedback or ""
            })

        per_skill = {
            k: {"avg_score": round(sum(vals) / len(vals), 1), "count": len(vals)}
            for k, vals in skill_scores.items()
        }
        if not tips:
            if weaknesses:
                tips.append(f"Prioritize reviewing: {'; '.join(weaknesses[:3])}")
            tips.append("Include concrete examples, key technical terms, and structured framing (STAR for behavioral).")

        return {
            "status": "success",
            "session_id": session_id,
            "score_type": "heuristic score",
            "overall_score": round(float(interview.overall_score or 0.0), 1),
            "per_skill_breakdown": per_skill,
            "top_3_strengths": strengths[:3],
            "top_3_weaknesses": weaknesses[:3],
            "strengths": strengths[:3],
            "weaknesses": weaknesses[:3],
            "improvement_tips": tips,
            "questions": questions_out
        }

    history_rows = (
        db.query(backend.app.models.UserQuestionHistory, backend.app.models.Question)
        .join(
            backend.app.models.Question,
            backend.app.models.Question.id == backend.app.models.UserQuestionHistory.question_id
        )
        .filter(backend.app.models.UserQuestionHistory.session_id == session_id)
        .order_by(backend.app.models.UserQuestionHistory.id.asc())
        .all()
    )
    if not history_rows:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")

    scored_vals: List[float] = []
    skill_scores = {}
    questions_out = []
    for idx, (h, q) in enumerate(history_rows, start=1):
        skill_name = q.skill or "General"
        q_score = float(h.score) if h.score is not None else None
        if q_score is not None:
            scored_vals.append(q_score)
            skill_scores.setdefault(skill_name, []).append(q_score)
        questions_out.append({
            "question_number": idx,
            "question_id": q.id,
            "question": q.question_text,
            "skill": skill_name,
            "difficulty": q.difficulty or "Medium",
            "interview_type": getattr(q, "interview_type", "technical") or "technical",
            "score": round(q_score, 1) if q_score is not None else None,
            "ideal_answer": q.reference_answer or "Not available"
        })

    per_skill = {
        k: {"avg_score": round(sum(vals) / len(vals), 1), "count": len(vals)}
        for k, vals in skill_scores.items()
    }
    overall = round(sum(scored_vals) / len(scored_vals), 1) if scored_vals else 0.0
    sorted_skills = sorted(per_skill.items(), key=lambda kv: kv[1]["avg_score"], reverse=True)
    strong_skills = [k for k, v in sorted_skills if v["avg_score"] >= 70.0][:3]
    weak_skills = [k for k, v in reversed(sorted_skills) if v["avg_score"] < 55.0][:3]
    strengths = [f"Strong performance on {s}" for s in strong_skills] if strong_skills else (
        ["Completed session responses."] if scored_vals else []
    )
    weaknesses = [f"Needs deeper review on {s}" for s in weak_skills]
    tips = [
        f"Focus next practice session on missing topics/skills: {', '.join(weak_skills)}." if weak_skills
        else "Maintain balanced practice across Easy, Medium, and Hard difficulty tiers."
    ]

    return {
        "status": "success",
        "session_id": session_id,
        "score_type": "heuristic score",
        "overall_score": overall,
        "per_skill_breakdown": per_skill,
        "top_3_strengths": strengths[:3],
        "top_3_weaknesses": weaknesses[:3],
        "strengths": strengths[:3],
        "weaknesses": weaknesses[:3],
        "improvement_tips": tips,
        "questions": questions_out
    }


@app.get("/api/ml/metrics")
@app.get("/ml/metrics")
def get_ml_metrics():
    """
    Returns honest, measured offline evaluation metrics, dataset split counts,
    weak-label disclosure, and paths to confusion matrices generated on disk.
    """
    def _read_json_safe(path: str) -> Optional[Any]:
        if not os.path.exists(path):
            return None
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception as exc:
            logger.warning("Failed reading ML evaluation artifact %s: %s", path, exc)
            return None

    from ml.ml_pipeline.question_selector import load_selection_config
    splits_summary = _read_json_safe(os.path.join("ml", "ml_pipeline", "stage2_split_summary.json")) or _read_json_safe(os.path.join("ml", "ml_pipeline", "unified_splits_summary.json"))
    comparison = _read_json_safe(os.path.join("ml", "evaluation", "stage4_model_comparison.json"))
    stage4_meta = _read_json_safe(os.path.join("models", "stage4_models_metadata.json"))
    cm_diff = _read_json_safe(os.path.join("ml", "evaluation", "confusion_matrix_difficulty.json"))
    st_metrics = _read_json_safe(os.path.join("ml", "evaluation", "st_scorer_metrics.json"))
    sel_cfg = load_selection_config()

    gold_eval = None
    if isinstance(comparison, dict):
        raw_gold = comparison.get("gold_evaluation")
        if isinstance(raw_gold, dict) and raw_gold.get("status") == "evaluated":
            gold_eval = raw_gold

    return {
        "status": "success",
        "dataset_splits": splits_summary,
        "classifier_comparison": comparison,
        "stage4_metadata": stage4_meta,
        "gold_evaluation": gold_eval,
        "answer_scorer": st_metrics,
        "confusion_matrices": {
            "difficulty": {
                "data": cm_diff,
                "image_url": "/ml-eval-assets/confusion_matrix_difficulty.png"
                if os.path.exists(os.path.join("ml", "evaluation", "confusion_matrix_difficulty.png")) else None
            }
        },
        "selection_config": sel_cfg,
        "disclosures": [
            "Scope: Technical-only (1,768 clean unique rows from the 1,806 internal curated dataset; behavioral excluded because no verified real dataset was available).",
            "Difficulty labels (Easy/Medium/Hard) are weak/heuristic labels (is_weak_label=True); the single best difficulty classifier (Logistic Regression) measures how well it learns the heuristic.",
            "Answer evaluation uses cached Sentence Transformer (all-MiniLM-L6-v2) cosine similarity with configurable thresholds (>= 0.85 Full, 0.60-0.85 Partial, < 0.60 Low) and edge-case guards."
        ]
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

def _build_whisper_prompt(
    question_text: Optional[str] = None,
    question_skill: Optional[str] = None,
    candidate_skills: Optional[str] = None
) -> str:
    """
    Constructs a cleanly punctuated Whisper initial_prompt with technical vocabulary
    and question context (never including confidential reference answers).
    """
    prompt_terms: List[str] = []
    if candidate_skills:
        prompt_terms.extend([s.strip() for s in candidate_skills.split(",") if s.strip()])
    if question_skill and question_skill.strip() and question_skill.strip() not in prompt_terms:
        prompt_terms.append(question_skill.strip())

    parts = ["Technical software engineering interview Q&A in clear, punctuated English sentences."]
    if question_text and question_text.strip():
        q_clean = " ".join(question_text.strip().split())[:180]
        parts.append(f"Question: {q_clean}")
    if prompt_terms:
        parts.append(f"Key technical terms: {', '.join(prompt_terms[:16])}.")
    return " ".join(parts)[:380]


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
    q_obj = None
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

    # 4. Formulate technical vocabulary and sentence-style prompt
    effective_skill = question_skill or (q_obj.skill if q_obj else None) or (q_obj.category if q_obj else None)
    initial_prompt = _build_whisper_prompt(
        question_text=q_obj.question_text if q_obj else None,
        question_skill=effective_skill,
        candidate_skills=candidate_skills,
    )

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
            temp_path,
            initial_prompt=_build_whisper_prompt(question_text=question)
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
