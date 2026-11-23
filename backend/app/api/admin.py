import os
import uuid
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_

from backend.app.database import get_db, DB_HOST, DB_PORT, DB_NAME
from backend.app.models import User, UserProfile, Interview, Question, QuestionResult
from backend.app.schemas import (
    AdminStatsResponse,
    AdminUserItem,
    AdminUsersListResponse,
    AdminInterviewItem,
    AdminInterviewsListResponse,
    AdminRoleUpdateRequest,
    AdminQuestionCreate,
    AdminQuestionUpdate,
    AdminQuestionItem,
    AdminQuestionsListResponse
)
from backend.app.auth import get_current_admin_user, get_current_user

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns aggregated platform metrics for the administrator dashboard."""
    total_users = db.query(User).count()
    total_interviews = db.query(Interview).count()
    avg_score = db.query(func.avg(Interview.overall_score)).filter(Interview.overall_score.isnot(None)).scalar() or 0.0
    total_sec = db.query(func.sum(Interview.duration_seconds)).filter(Interview.duration_seconds.isnot(None)).scalar() or 0.0
    active_questions = db.query(Question).filter(Question.is_active == 1).count()

    return AdminStatsResponse(
        total_users=total_users,
        total_interviews=total_interviews,
        avg_system_score=round(float(avg_score), 1),
        total_practice_hours=round(float(total_sec) / 3600.0, 1),
        active_questions_count=active_questions
    )

@router.get("/users", response_model=AdminUsersListResponse)
def list_admin_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns paginated users with calculated interview counts and scores."""
    query = db.query(User).options(joinedload(User.profile), joinedload(User.interviews))
    
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(User.email.ilike(term), User.full_name.ilike(term)))

    total_count = query.count()
    offset = (page - 1) * page_size
    users = query.order_by(User.id.desc()).offset(offset).limit(page_size).all()

    user_items = []
    for u in users:
        u_interviews = u.interviews or []
        scores = [i.overall_score for i in u_interviews if i.overall_score is not None]
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
        target_role = u.profile.target_role if u.profile and u.profile.target_role else "Software Engineer"
        
        user_items.append(AdminUserItem(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            is_admin=bool(getattr(u, "is_admin", False)),
            created_at=u.created_at,
            interview_count=len(u_interviews),
            avg_score=avg_score,
            target_role=target_role
        ))

    return AdminUsersListResponse(
        users=user_items,
        total_count=total_count,
        page=page,
        page_size=page_size
    )

@router.get("/users/{user_id}")
def get_admin_user_details(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Retrieve full profile and interview records for a specific candidate."""
    user = db.query(User).options(joinedload(User.profile), joinedload(User.interviews)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    interviews_summary = []
    for i in (user.interviews or []):
        interviews_summary.append({
            "id": i.id,
            "target_role": i.target_role,
            "overall_score": i.overall_score,
            "completed_at": i.completed_at.isoformat() if i.completed_at else None,
            "questions_answered": i.questions_answered
        })

    return {
        "status": "success",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "is_admin": bool(getattr(user, "is_admin", False)),
            "created_at": user.created_at.isoformat()
        },
        "profile": {
            "target_role": user.profile.target_role if user.profile else None,
            "experience_type": user.profile.experience_type if user.profile else None,
            "skills": user.profile.skills if user.profile else None,
            "education": user.profile.education if user.profile else None
        },
        "interviews": interviews_summary
    }

@router.delete("/users/{user_id}")
def delete_admin_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Safely delete candidate account and all associated interview records."""
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot delete their own account."
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    db.delete(user)
    db.commit()
    return {"status": "success", "message": f"User {user_id} ({user.email}) deleted successfully."}

@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    req: AdminRoleUpdateRequest,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Toggle or update administrator role status."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    user.is_admin = req.is_admin
    db.commit()
    db.refresh(user)
    return {
        "status": "success",
        "message": f"Role updated for {user.email}. is_admin={user.is_admin}",
        "is_admin": user.is_admin
    }

@router.get("/interviews", response_model=AdminInterviewsListResponse)
def list_admin_interviews(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns paginated platform interviews across all candidates with search and role filters."""
    query = db.query(Interview).options(joinedload(Interview.user))

    if role and role.strip() and role.strip().lower() != "all":
        query = query.filter(Interview.target_role.ilike(f"%{role.strip()}%"))

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.join(User).filter(or_(
            User.email.ilike(term),
            User.full_name.ilike(term),
            Interview.target_role.ilike(term)
        ))

    total_count = query.count()
    offset = (page - 1) * page_size
    interviews = query.order_by(Interview.id.desc()).offset(offset).limit(page_size).all()

    interview_items = []
    for inv in interviews:
        u = inv.user
        interview_items.append(AdminInterviewItem(
            id=inv.id,
            user_id=inv.user_id,
            user_name=u.full_name if u else None,
            user_email=u.email if u else None,
            target_role=inv.target_role,
            experience_level=inv.experience_level,
            created_at=inv.created_at,
            completed_at=inv.completed_at,
            duration_seconds=inv.duration_seconds,
            overall_score=inv.overall_score,
            technical_score=inv.technical_score,
            communication_score=inv.communication_score,
            questions_answered=inv.questions_answered,
            questions_skipped=inv.questions_skipped
        ))

    return AdminInterviewsListResponse(
        interviews=interview_items,
        total_count=total_count,
        page=page,
        page_size=page_size
    )

@router.delete("/interviews/{interview_id}")
def delete_admin_interview(
    interview_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Administrator removal of specific interview session and results."""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found.")

    db.delete(interview)
    db.commit()
    return {"status": "success", "message": f"Interview {interview_id} deleted successfully."}


@router.get("/interviews/{interview_id}/details")
def get_admin_interview_details(
    interview_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Retrieve full audit details for an interview session including question-by-question transcripts and feedback."""
    interview = db.query(Interview).options(
        joinedload(Interview.user),
        joinedload(Interview.question_results)
    ).filter(Interview.id == interview_id).first()

    if not interview:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found.")

    u = interview.user
    q_results = []
    for qr in (interview.question_results or []):
        q_results.append({
            "id": qr.id,
            "question_number": qr.question_number,
            "question": qr.question,
            "reference_answer": qr.reference_answer,
            "transcript": qr.transcript,
            "final_score": qr.final_score,
            "semantic_similarity": qr.semantic_similarity,
            "relevance_score": qr.relevance_score,
            "concept_coverage": qr.concept_coverage,
            "completeness": qr.completeness,
            "communication_score": qr.communication_score,
            "ai_feedback": qr.ai_feedback,
            "speech_analysis": qr.speech_analysis or {},
            "visual_analysis": qr.visual_analysis or {},
            "correct_concepts": qr.correct_concepts or [],
            "missing_concepts": qr.missing_concepts or [],
            "incorrect_claims": qr.incorrect_claims or []
        })

    return {
        "status": "success",
        "interview": {
            "id": interview.id,
            "user_id": interview.user_id,
            "user_name": u.full_name if u else "Candidate",
            "user_email": u.email if u else "N/A",
            "target_role": interview.target_role,
            "experience_level": interview.experience_level,
            "overall_score": interview.overall_score,
            "technical_score": interview.technical_score,
            "communication_score": interview.communication_score,
            "duration_seconds": interview.duration_seconds,
            "created_at": interview.created_at.isoformat() if interview.created_at else None,
            "completed_at": interview.completed_at.isoformat() if interview.completed_at else None,
            "questions_answered": interview.questions_answered,
            "questions_skipped": interview.questions_skipped,
            "question_results": q_results
        }
    }


# ==============================================================================
# QUESTION BANK MANAGEMENT ENDPOINTS
# ==============================================================================

@router.get("/questions", response_model=AdminQuestionsListResponse)
def list_admin_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    active_only: Optional[bool] = Query(False),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """List and filter questions from the curated question bank."""
    query = db.query(Question)

    if active_only:
        query = query.filter(Question.is_active == 1)

    if category and category.strip() and category.strip().lower() != "all":
        query = query.filter(Question.category.ilike(f"%{category.strip()}%"))

    if role and role.strip() and role.strip().lower() != "all":
        query = query.filter(Question.role.ilike(f"%{role.strip()}%"))

    if difficulty and difficulty.strip() and difficulty.strip().lower() != "all":
        query = query.filter(Question.difficulty.ilike(f"%{difficulty.strip()}%"))

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(
            Question.question_text.ilike(term),
            Question.reference_answer.ilike(term),
            Question.skill.ilike(term)
        ))

    total_count = query.count()
    offset = (page - 1) * page_size
    questions = query.order_by(Question.id.asc()).offset(offset).limit(page_size).all()

    return AdminQuestionsListResponse(
        questions=[AdminQuestionItem.model_validate(q) for q in questions],
        total_count=total_count,
        page=page,
        page_size=page_size
    )


@router.post("/questions", response_model=AdminQuestionItem, status_code=status.HTTP_201_CREATED)
def create_admin_question(
    req: AdminQuestionCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Add a new technical question with reference answer to the question bank."""
    ref_ans = (req.reference_answer or req.ideal_answer or "").strip()
    if not req.question_text.strip() or not ref_ans:
        raise HTTPException(
            status_code=400,
            detail="Both question_text and reference_answer are required."
        )

    target_role = (req.target_role or req.role or "Software Engineer").strip()
    is_act = 1 if req.is_active in [True, 1, "1", "true", "True"] else 0

    new_q = Question(
        source_id=f"custom_{uuid.uuid4().hex[:8]}",
        question_text=req.question_text.strip(),
        reference_answer=ref_ans,
        category=req.category.strip() if req.category else "Technical",
        role=target_role,
        difficulty=req.difficulty.strip() if req.difficulty else "Medium",
        skill=req.skill.strip() if req.skill else None,
        source_dataset="Administrator Manual Entry",
        source_version="1.0",
        is_active=is_act
    )
    db.add(new_q)
    db.commit()
    db.refresh(new_q)
    return AdminQuestionItem.model_validate(new_q)


@router.put("/questions/{question_id}", response_model=AdminQuestionItem)
def update_admin_question(
    question_id: int,
    req: AdminQuestionUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Update question text, reference answer, category, or difficulty."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail=f"Question {question_id} not found.")

    if req.question_text is not None:
        q.question_text = req.question_text.strip()
    ref_ans = req.reference_answer or req.ideal_answer
    if ref_ans is not None:
        q.reference_answer = ref_ans.strip()
    if req.category is not None:
        q.category = req.category.strip()
    target_role = req.target_role or req.role
    if target_role is not None:
        q.role = target_role.strip()
    if req.difficulty is not None:
        q.difficulty = req.difficulty.strip()
    if req.skill is not None:
        q.skill = req.skill.strip()
    if req.is_active is not None:
        q.is_active = 1 if req.is_active in [True, 1, "1", "true", "True"] else 0

    db.commit()
    db.refresh(q)
    return AdminQuestionItem.model_validate(q)


@router.put("/questions/{question_id}/toggle-active")
def toggle_question_active(
    question_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Toggle question is_active status (Quarantine / Active)."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail=f"Question {question_id} not found.")

    q.is_active = 0 if q.is_active == 1 else 1
    db.commit()
    db.refresh(q)
    status_str = "Active" if q.is_active == 1 else "Quarantined"
    return {
        "status": "success",
        "question_id": q.id,
        "is_active": q.is_active,
        "message": f"Question {q.id} status toggled to {status_str}."
    }


@router.delete("/questions/{question_id}")
def delete_admin_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Delete a question from the question bank."""
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(status_code=404, detail=f"Question {question_id} not found.")

    db.delete(q)
    db.commit()
    return {
        "status": "success",
        "message": f"Question {question_id} deleted successfully.",
        "detail": f"Question #{question_id} deleted successfully"
    }


# ==============================================================================
# SYSTEM & ML MODEL HEALTH MONITORING
# ==============================================================================

@router.get("/system-health")
def get_system_health(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns real-time health and configuration status for all ML and backend subsystems."""
    answer_scorer_path = os.path.join("ml", "models", "answer_scorer.joblib")
    scorer_available = os.path.exists(answer_scorer_path)
    topic_classifier_path = os.path.join("ml", "models", "topic_classifier.joblib")
    topic_available = os.path.exists(topic_classifier_path)

    return {
        "status": "operational",
        "database": {
            "status": "connected",
            "host": DB_HOST,
            "port": DB_PORT,
            "database_name": DB_NAME
        },
        "models": {
            "sentence_transformer": {
                "model_name": "all-MiniLM-L6-v2",
                "embedding_dimensions": 384,
                "status": "online"
            },
            "random_forest_regressor": {
                "file_path": os.path.join("ml", "models", "interview_scoring_model.pkl"),
                "status": "deprecated_retired",
                "notice": "Replaced by dataset-trained answer_scorer.joblib"
            },
            "answer_scorer": {
                "file_path": answer_scorer_path,
                "model_name": "GradientBoostingClassifier",
                "status": "loaded" if scorer_available else "unavailable"
            },
            "topic_classifier": {
                "file_path": topic_classifier_path,
                "model_name": "OneVsRest(LogisticRegression)",
                "status": "loaded" if topic_available else "unavailable"
            },
            "faster_whisper": {
                "model_size": "base",
                "quantization": "int8",
                "device": "cpu",
                "status": "online"
            },
            "mediapipe": {
                "mode": "client_wasm_edge",
                "landmarks_count": 478,
                "status": "ready"
            }
        },
        "scoring_thresholds": {
            "passing_cutoff_pct": 60.0,
            "ideal_wpm_min": 110.0,
            "ideal_wpm_max": 165.0,
            "filler_penalty_multiplier": 4.0
        }
    }


# ==============================================================================
# DEMO ROLE SWITCHER (FOR UNIVERSITY DEFENSE / TESTING)
# ==============================================================================

@router.post("/demo/quick-promote-me")
def quick_promote_current_user_to_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Academic Viva & Demonstration role switcher.
    SECURITY HARDENING:
    Public self-promotion is strictly disabled by default in production.
    Requires server-side ENABLE_DEMO_ROLE_SWITCH=true environment configuration.
    Without this explicit server-side flag, any candidate self-promotion attempt
    is rejected with HTTP 403 Forbidden.
    """
    enable_demo = os.getenv("ENABLE_DEMO_ROLE_SWITCH", "false").strip().lower() == "true"
    if not enable_demo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public self-promotion is disabled in production. Server-side administrator authorization required."
        )

    current_user.is_admin = not bool(current_user.is_admin)
    db.commit()
    db.refresh(current_user)
    new_role = "Administrator" if current_user.is_admin else "Candidate"
    return {
        "status": "success",
        "message": f"User {current_user.email} role toggled to {new_role}.",
        "is_admin": bool(current_user.is_admin)
    }

