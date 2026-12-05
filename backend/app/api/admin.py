import os
import io
import json
import shutil
import time
import threading
import uuid
import yaml
from datetime import datetime, timedelta, date
from typing import List, Optional, Dict, Any, Tuple, Callable
from fastapi import APIRouter, BackgroundTasks, Body, Depends, HTTPException, Query, Request, UploadFile, File, Form, status
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, or_, text

from backend.app.database import get_db, SessionLocal, require_mysql_for_admin, DB_HOST, DB_PORT, DB_NAME
from backend.app.models import (
    User,
    UserProfile,
    Interview,
    Question,
    QuestionResult,
    UserQuestionHistory,
    AuditLog,
    DatasetImport,
    MLModel,
    MLTrainingRun,
    Skill,
    SkillSynonym,
    Role,
    SystemSetting,
)
from backend.app.schemas import (
    AdminStatsResponse,
    AdminUserItem,
    AdminUsersListResponse,
    AdminUserStatusRequest,
    AdminInterviewItem,
    AdminInterviewsListResponse,
    AdminRoleUpdateRequest,
    AdminQuestionCreate,
    AdminQuestionUpdate,
    AdminQuestionItem,
    AdminQuestionsListResponse,
    MLRetrainRequest,
    AdminSkillCreate,
    AdminSkillUpdate,
    AdminSynonymCreate,
    AdminSynonymUpdate,
    AdminRoleCreate,
    AdminRoleMappingUpdate,
    AdminSettingsUpdateRequest,
)
from backend.app.auth import get_current_admin_user, get_current_user
from ml.ml_pipeline.text_utils import invalidate_runtime_config_cache, normalize_skill, clean_ml_text

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_mysql_for_admin)],
)

DASHBOARD_CACHE_TTL_SECONDS = 60.0
_DASHBOARD_CACHE_LOCK = threading.Lock()
_DASHBOARD_CACHE: Dict[Tuple[str, str], Tuple[float, Dict[str, Any]]] = {}


def invalidate_admin_dashboard_cache() -> None:
    with _DASHBOARD_CACHE_LOCK:
        _DASHBOARD_CACHE.clear()


def _record_audit(
    db: Session,
    admin_user: User,
    action: str,
    target_type: str,
    target_id: Any = None,
    details: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    """Persists an immutable admin action entry into MySQL `audit_log`."""
    try:
        entry = AuditLog(
            admin_user_id=admin_user.id if admin_user else None,
            admin_email=admin_user.email if admin_user else "system",
            action=action,
            target_type=target_type,
            target_id=str(target_id) if target_id is not None else None,
            details_json=details or {},
            ip_address=ip_address,
        )
        db.add(entry)
    except Exception:
        pass


def _parse_date_range(start_date_str: Optional[str], end_date_str: Optional[str]) -> Tuple[date, date, datetime, datetime]:
    today = datetime.utcnow().date()
    try:
        end_d = date.fromisoformat(end_date_str.strip()) if end_date_str and end_date_str.strip() else today
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid end_date format. Use YYYY-MM-DD.")
    try:
        start_d = (
            date.fromisoformat(start_date_str.strip())
            if start_date_str and start_date_str.strip()
            else (end_d - timedelta(days=29))
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid start_date format. Use YYYY-MM-DD.")

    if start_d > end_d:
        raise HTTPException(status_code=400, detail="start_date cannot be after end_date.")

    start_dt = datetime.combine(start_d, datetime.min.time())
    end_dt = datetime.combine(end_d, datetime.max.time())
    return start_d, end_d, start_dt, end_dt


def _compute_dashboard_payload(db: Session, start_d: date, end_d: date, start_dt: datetime, end_dt: datetime) -> Dict[str, Any]:
    now = datetime.utcnow()
    cutoff_30d = now - timedelta(days=30)

    total_users = db.query(func.count(User.id)).filter(User.deleted_at.is_(None)).scalar() or 0

    # Active users in the last 30 days from real DB activity (interviews OR question history)
    active_uid_inv = db.query(Interview.user_id).filter(
        Interview.user_id.isnot(None),
        Interview.created_at >= cutoff_30d,
    )
    active_uid_hist = db.query(UserQuestionHistory.user_id).filter(
        UserQuestionHistory.user_id.isnot(None),
        UserQuestionHistory.asked_at >= cutoff_30d,
    )
    active_users_30d = (
        db.query(func.count(User.id))
        .filter(
            User.deleted_at.is_(None),
            User.is_active == True,
            or_(User.id.in_(active_uid_inv), User.id.in_(active_uid_hist)),
        )
        .scalar()
        or 0
    )

    total_sessions = (
        db.query(func.count(Interview.id))
        .filter(Interview.created_at >= start_dt, Interview.created_at <= end_dt)
        .scalar()
        or 0
    )
    completed_sessions = (
        db.query(func.count(Interview.id))
        .filter(
            Interview.created_at >= start_dt,
            Interview.created_at <= end_dt,
            or_(Interview.completed_at.isnot(None), Interview.questions_answered > 0),
        )
        .scalar()
        or 0
    )
    avg_score_raw, scored_sessions = (
        db.query(func.avg(Interview.overall_score), func.count(Interview.overall_score))
        .filter(
            Interview.created_at >= start_dt,
            Interview.created_at <= end_dt,
            Interview.overall_score.isnot(None),
        )
        .first()
    )
    average_score = round(float(avg_score_raw), 1) if avg_score_raw is not None else None

    total_questions_active = db.query(func.count(Question.id)).filter(Question.is_active == 1).scalar() or 0
    total_questions_all = db.query(func.count(Question.id)).scalar() or 0

    # Chart 1 & 2: Sessions per day & average score trend
    daily_rows = (
        db.query(
            func.date(Interview.created_at).label("day"),
            func.count(Interview.id).label("session_count"),
            func.avg(Interview.overall_score).label("avg_score"),
            func.count(Interview.overall_score).label("scored_count"),
        )
        .filter(Interview.created_at >= start_dt, Interview.created_at <= end_dt)
        .group_by(func.date(Interview.created_at))
        .order_by(func.date(Interview.created_at).asc())
        .all()
    )
    sessions_per_day = [{"date": str(r.day), "count": int(r.session_count)} for r in daily_rows]
    avg_score_trend = [
        {
            "date": str(r.day),
            "avg_score": round(float(r.avg_score), 1) if r.avg_score is not None else None,
            "scored_count": int(r.scored_count or 0),
        }
        for r in daily_rows
    ]

    # Chart 3: Sessions by type
    type_expr = func.coalesce(func.nullif(func.trim(Interview.interview_type), ""), "Unspecified")
    type_rows = (
        db.query(type_expr.label("label"), func.count(Interview.id).label("cnt"))
        .filter(Interview.created_at >= start_dt, Interview.created_at <= end_dt)
        .group_by(type_expr)
        .order_by(func.count(Interview.id).desc())
        .all()
    )
    sessions_by_type = [{"label": str(r.label), "count": int(r.cnt)} for r in type_rows]

    # Chart 4: Sessions by difficulty
    diff_expr = func.coalesce(
        func.nullif(func.trim(Interview.difficulty), ""),
        func.nullif(func.trim(Interview.experience_level), ""),
        "Unspecified",
    )
    diff_rows = (
        db.query(diff_expr.label("label"), func.count(Interview.id).label("cnt"))
        .filter(Interview.created_at >= start_dt, Interview.created_at <= end_dt)
        .group_by(diff_expr)
        .order_by(func.count(Interview.id).desc())
        .all()
    )
    sessions_by_difficulty = [{"label": str(r.label), "count": int(r.cnt)} for r in diff_rows]

    # Chart 5: Top roles
    role_expr = func.coalesce(func.nullif(func.trim(Interview.target_role), ""), "Unspecified")
    role_rows = (
        db.query(role_expr.label("label"), func.count(Interview.id).label("cnt"))
        .filter(Interview.created_at >= start_dt, Interview.created_at <= end_dt)
        .group_by(role_expr)
        .order_by(func.count(Interview.id).desc())
        .limit(8)
        .all()
    )
    top_roles = [{"label": str(r.label), "count": int(r.cnt)} for r in role_rows]

    # Chart 6: Weakest skills by average score (SQL aggregation across scored history & results)
    skill_col = func.coalesce(func.nullif(func.trim(Question.skill), ""), "General")
    weak_hist_rows = (
        db.query(
            skill_col.label("skill"),
            func.avg(UserQuestionHistory.score).label("avg_score"),
            func.count(UserQuestionHistory.id).label("attempts"),
        )
        .join(Question, UserQuestionHistory.question_id == Question.id)
        .filter(
            UserQuestionHistory.score.isnot(None),
            UserQuestionHistory.asked_at >= start_dt,
            UserQuestionHistory.asked_at <= end_dt,
        )
        .group_by(skill_col)
        .order_by(func.avg(UserQuestionHistory.score).asc())
        .limit(8)
        .all()
    )
    if weak_hist_rows:
        weakest_skills = [
            {"skill": str(r.skill), "avg_score": round(float(r.avg_score), 1), "attempts": int(r.attempts)}
            for r in weak_hist_rows
        ]
    else:
        # Also aggregate from QuestionResult joined to Interview + Question text when history scores are absent
        qr_rows = (
            db.query(
                skill_col.label("skill"),
                func.avg(QuestionResult.final_score).label("avg_score"),
                func.count(QuestionResult.id).label("attempts"),
            )
            .join(Interview, QuestionResult.interview_id == Interview.id)
            .join(Question, QuestionResult.question == Question.question_text)
            .filter(
                QuestionResult.final_score.isnot(None),
                Interview.created_at >= start_dt,
                Interview.created_at <= end_dt,
            )
            .group_by(skill_col)
            .order_by(func.avg(QuestionResult.final_score).asc())
            .limit(8)
            .all()
        )
        weakest_skills = [
            {"skill": str(r.skill), "avg_score": round(float(r.avg_score), 1), "attempts": int(r.attempts)}
            for r in qr_rows
        ]

    return {
        "status": "success",
        "date_range": {
            "start_date": start_d.isoformat(),
            "end_date": end_d.isoformat(),
        },
        "kpis": {
            "total_users": int(total_users),
            "active_users_30d": int(active_users_30d),
            "total_sessions": int(total_sessions),
            "completed_sessions": int(completed_sessions),
            "scored_sessions": int(scored_sessions or 0),
            "average_score": average_score,
            "total_questions": int(total_questions_active),
            "total_questions_all": int(total_questions_all),
        },
        "charts": {
            "sessions_per_day": sessions_per_day,
            "avg_score_trend": avg_score_trend,
            "sessions_by_type": sessions_by_type,
            "sessions_by_difficulty": sessions_by_difficulty,
            "top_roles": top_roles,
            "weakest_skills": weakest_skills,
        },
        "generated_at": now.isoformat(),
    }


@router.get("/dashboard")
def get_admin_dashboard(
    request: Request,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    refresh: bool = Query(False),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Real MySQL SQL-aggregated dashboard KPIs & charts with 60s server cache."""
    start_d, end_d, start_dt, end_dt = _parse_date_range(start_date, end_date)
    cache_key = (start_d.isoformat(), end_d.isoformat())
    now_mono = time.monotonic()

    cached_hit = False
    payload = None
    if not refresh:
        with _DASHBOARD_CACHE_LOCK:
            entry = _DASHBOARD_CACHE.get(cache_key)
            if entry and (now_mono - entry[0]) < DASHBOARD_CACHE_TTL_SECONDS:
                payload = dict(entry[1])
                cached_hit = True

    if payload is None:
        payload = _compute_dashboard_payload(db, start_d, end_d, start_dt, end_dt)
        with _DASHBOARD_CACHE_LOCK:
            _DASHBOARD_CACHE[cache_key] = (now_mono, dict(payload))

    payload["cache"] = {
        "hit": cached_hit,
        "ttl_seconds": int(DASHBOARD_CACHE_TTL_SECONDS),
        "cached_at": payload.get("generated_at"),
    }

    _record_audit(
        db,
        current_admin,
        "ADMIN_DASHBOARD_VIEW",
        "dashboard",
        f"{start_d.isoformat()}..{end_d.isoformat()}",
        {"cache_hit": cached_hit, "refresh": refresh},
        request.client.host if request.client else None,
    )
    db.commit()
    return payload


@router.get("/stats", response_model=AdminStatsResponse)
def get_admin_stats(
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns aggregated platform metrics for the administrator dashboard."""
    total_users = db.query(User).filter(User.deleted_at.is_(None)).count()
    total_interviews = db.query(Interview).count()
    avg_score = db.query(func.avg(Interview.overall_score)).filter(Interview.overall_score.isnot(None)).scalar() or 0.0
    total_sec = db.query(func.sum(Interview.duration_seconds)).filter(Interview.duration_seconds.isnot(None)).scalar() or 0.0
    active_questions = db.query(Question).filter(Question.is_active == 1).count()

    _record_audit(
        db,
        current_admin,
        "ADMIN_STATS_VIEW",
        "dashboard",
        None,
        None,
        request.client.host if request.client else None,
    )
    db.commit()

    return AdminStatsResponse(
        total_users=total_users,
        total_interviews=total_interviews,
        avg_system_score=round(float(avg_score), 1),
        total_practice_hours=round(float(total_sec) / 3600.0, 1),
        active_questions_count=active_questions
    )

@router.get("/users", response_model=AdminUsersListResponse)
def list_admin_users(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    limit: Optional[int] = Query(None, ge=1, le=100),
    search: Optional[str] = Query(None),
    role_filter: Optional[str] = Query("all"),
    status_filter: Optional[str] = Query("all"),
    hide_test: bool = Query(False),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns server-paginated users with search, role/status filters, and real interview metrics."""
    effective_size = limit or page_size
    query = db.query(User).options(joinedload(User.profile), selectinload(User.interviews))

    st_f = (status_filter or "all").strip().lower()
    if st_f == "deleted":
        query = query.filter(User.deleted_at.isnot(None))
    else:
        query = query.filter(User.deleted_at.is_(None))
        if st_f == "active":
            query = query.filter(User.is_active == True)
        elif st_f == "inactive":
            query = query.filter(User.is_active == False)

    rl_f = (role_filter or "all").strip().lower()
    if rl_f == "admin":
        query = query.filter(User.is_admin == True)
    elif rl_f == "candidate":
        query = query.filter(User.is_admin == False)

    if hide_test:
        query = query.filter(
            ~User.email.ilike("%@example.com"),
            ~User.email.ilike("%@test.com"),
            ~User.email.ilike("%test_user%"),
        )

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(User.email.ilike(term), User.full_name.ilike(term)))

    total_count = query.count()
    offset = (page - 1) * effective_size
    users = query.order_by(User.id.desc()).offset(offset).limit(effective_size).all()

    user_items = []
    for u in users:
        u_interviews = u.interviews or []
        scores = [i.overall_score for i in u_interviews if i.overall_score is not None]
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0
        target_role = u.profile.target_role if u.profile and u.profile.target_role else None

        user_items.append(AdminUserItem(
            id=u.id,
            email=u.email,
            full_name=u.full_name,
            is_admin=bool(getattr(u, "is_admin", False)),
            is_active=bool(getattr(u, "is_active", True)),
            deleted_at=getattr(u, "deleted_at", None),
            created_at=u.created_at,
            interview_count=len(u_interviews),
            avg_score=avg_score,
            target_role=target_role
        ))

    _record_audit(
        db,
        current_admin,
        "ADMIN_USERS_LIST",
        "user",
        None,
        {"page": page, "search": search, "role_filter": rl_f, "status_filter": st_f},
        request.client.host if request.client else None,
    )
    db.commit()

    return AdminUsersListResponse(
        users=user_items,
        total_count=total_count,
        page=page,
        page_size=effective_size
    )

@router.get("/users/{user_id}")
def get_admin_user_details(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Retrieve full profile, resume skills, session history, and average score for a candidate."""
    user = db.query(User).options(joinedload(User.profile), joinedload(User.interviews)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    interviews_summary = []
    scores = []
    completed_count = 0
    for i in sorted((user.interviews or []), key=lambda x: x.created_at or datetime.min, reverse=True):
        if i.overall_score is not None:
            scores.append(float(i.overall_score))
        if i.completed_at is not None or (i.questions_answered or 0) > 0:
            completed_count += 1
        interviews_summary.append({
            "id": i.id,
            "target_role": i.target_role,
            "experience_level": i.experience_level,
            "interview_type": getattr(i, "interview_type", None),
            "difficulty": getattr(i, "difficulty", None),
            "overall_score": i.overall_score,
            "duration_seconds": i.duration_seconds,
            "created_at": i.created_at.isoformat() if i.created_at else None,
            "completed_at": i.completed_at.isoformat() if i.completed_at else None,
            "questions_answered": i.questions_answered
        })

    avg_score = round(sum(scores) / len(scores), 1) if scores else None
    raw_skills = user.profile.skills if user.profile and user.profile.skills else ""
    resume_skills = []
    if user.profile and isinstance(user.profile.parsed_resume, dict):
        resume_skills = list(user.profile.parsed_resume.get("skills") or [])
    if not resume_skills and raw_skills:
        resume_skills = [s.strip() for s in str(raw_skills).split(",") if s.strip()]

    _record_audit(
        db,
        current_admin,
        "ADMIN_USER_DETAIL_VIEW",
        "user",
        user_id,
        {"email": user.email},
        request.client.host if request.client else None,
    )
    db.commit()

    return {
        "status": "success",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "is_admin": bool(getattr(user, "is_admin", False)),
            "is_active": bool(getattr(user, "is_active", True)),
            "deleted_at": user.deleted_at.isoformat() if getattr(user, "deleted_at", None) else None,
            "created_at": user.created_at.isoformat()
        },
        "profile": {
            "target_role": user.profile.target_role if user.profile else None,
            "experience_type": user.profile.experience_type if user.profile else None,
            "years_of_experience": user.profile.years_of_experience if user.profile else None,
            "skills": raw_skills or None,
            "resume_skills": resume_skills,
            "resume_filename": user.profile.resume_filename if user.profile else None,
            "education": user.profile.education if user.profile else None
        },
        "stats": {
            "total_sessions": len(interviews_summary),
            "completed_sessions": completed_count,
            "avg_score": avg_score,
        },
        "interviews": interviews_summary
    }

@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    req: AdminUserStatusRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Activate or deactivate a candidate/admin account and log to audit_log."""
    if user_id == current_admin.id and not req.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot deactivate their own account.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user or getattr(user, "deleted_at", None) is not None:
        raise HTTPException(status_code=404, detail=f"Active user {user_id} not found.")

    user.is_active = bool(req.is_active)
    action_name = "USER_ACTIVATE" if user.is_active else "USER_DEACTIVATE"
    _record_audit(
        db,
        current_admin,
        action_name,
        "user",
        user_id,
        {"email": user.email, "is_active": user.is_active},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(user)
    invalidate_admin_dashboard_cache()
    return {
        "status": "success",
        "user_id": user.id,
        "is_active": bool(user.is_active),
        "message": f"User {user.email} {'activated' if user.is_active else 'deactivated'}.",
    }


@router.delete("/users/{user_id}")
def delete_admin_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Soft-delete candidate account (sets deleted_at & is_active=False) and log to audit_log."""
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot delete their own account."
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user or getattr(user, "deleted_at", None) is not None:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    target_email = user.email
    user.deleted_at = datetime.utcnow()
    user.is_active = False
    _record_audit(
        db,
        current_admin,
        "USER_SOFT_DELETE",
        "user",
        user_id,
        {"email": target_email, "deleted_at": user.deleted_at.isoformat()},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_admin_dashboard_cache()
    return {"status": "success", "message": f"User {user_id} ({target_email}) soft-deleted successfully."}

@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    req: AdminRoleUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Toggle or update administrator role status."""
    if user_id == current_admin.id and not req.is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot demote their own account.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user or getattr(user, "deleted_at", None) is not None:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found.")

    user.is_admin = req.is_admin
    _record_audit(
        db,
        current_admin,
        "USER_ROLE_UPDATE",
        "user",
        user_id,
        {"email": user.email, "is_admin": bool(req.is_admin)},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(user)
    invalidate_admin_dashboard_cache()
    return {
        "status": "success",
        "message": f"Role updated for {user.email}. is_admin={user.is_admin}",
        "is_admin": user.is_admin
    }

@router.get("/interviews", response_model=AdminInterviewsListResponse)
def list_admin_interviews(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    limit: Optional[int] = Query(None, ge=1, le=100),
    search: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    role: Optional[str] = Query(None),
    interview_type: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    status_filter: Optional[str] = Query("all"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Returns paginated platform interviews with user, role, type, difficulty, status, and date filters."""
    effective_size = limit or page_size
    query = db.query(Interview).options(joinedload(Interview.user))

    if user_id is not None:
        query = query.filter(Interview.user_id == user_id)

    if role and role.strip() and role.strip().lower() != "all":
        query = query.filter(Interview.target_role.ilike(f"%{role.strip()}%"))

    if interview_type and interview_type.strip() and interview_type.strip().lower() != "all":
        query = query.filter(Interview.interview_type.ilike(f"%{interview_type.strip()}%"))

    if difficulty and difficulty.strip() and difficulty.strip().lower() != "all":
        d_term = f"%{difficulty.strip()}%"
        query = query.filter(or_(Interview.difficulty.ilike(d_term), Interview.experience_level.ilike(d_term)))

    st_f = (status_filter or "all").strip().lower()
    if st_f == "completed":
        query = query.filter(or_(Interview.completed_at.isnot(None), Interview.questions_answered > 0))
    elif st_f in ("incomplete", "in_progress"):
        query = query.filter(Interview.completed_at.is_(None), Interview.questions_answered == 0)

    if start_date and start_date.strip():
        try:
            sd = date.fromisoformat(start_date.strip())
            query = query.filter(Interview.created_at >= datetime.combine(sd, datetime.min.time()))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date format. Use YYYY-MM-DD.")

    if end_date and end_date.strip():
        try:
            ed = date.fromisoformat(end_date.strip())
            query = query.filter(Interview.created_at <= datetime.combine(ed, datetime.max.time()))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end_date format. Use YYYY-MM-DD.")

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.join(User, Interview.user_id == User.id, isouter=True).filter(or_(
            User.email.ilike(term),
            User.full_name.ilike(term),
            Interview.target_role.ilike(term)
        ))

    total_count = query.count()
    offset = (page - 1) * effective_size
    interviews = query.order_by(Interview.id.desc()).offset(offset).limit(effective_size).all()

    interview_items = []
    for inv in interviews:
        u = inv.user
        is_comp = (inv.completed_at is not None or (inv.questions_answered or 0) > 0)
        interview_items.append(AdminInterviewItem(
            id=inv.id,
            user_id=inv.user_id,
            user_name=u.full_name if u else None,
            user_email=u.email if u else None,
            target_role=inv.target_role,
            experience_level=inv.experience_level,
            interview_type=getattr(inv, "interview_type", None),
            difficulty=getattr(inv, "difficulty", None),
            status="completed" if is_comp else "incomplete",
            created_at=inv.created_at,
            completed_at=inv.completed_at,
            duration_seconds=inv.duration_seconds,
            overall_score=inv.overall_score,
            technical_score=inv.technical_score,
            communication_score=inv.communication_score,
            questions_answered=inv.questions_answered,
            questions_skipped=inv.questions_skipped
        ))

    _record_audit(
        db,
        current_admin,
        "ADMIN_INTERVIEWS_LIST",
        "interview",
        None,
        {"page": page, "role": role, "interview_type": interview_type, "difficulty": difficulty, "status": st_f},
        request.client.host if request.client else None,
    )
    db.commit()

    return AdminInterviewsListResponse(
        interviews=interview_items,
        total_count=total_count,
        page=page,
        page_size=effective_size
    )

@router.delete("/interviews/{interview_id}")
def delete_admin_interview(
    interview_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Administrator removal of specific interview session and results."""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found.")

    db.delete(interview)
    _record_audit(
        db,
        current_admin,
        "INTERVIEW_DELETE",
        "interview",
        interview_id,
        None,
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_admin_dashboard_cache()
    return {"status": "success", "message": f"Interview {interview_id} deleted successfully."}


@router.get("/interviews/{interview_id}/details")
def get_admin_interview_details(
    interview_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """Retrieve full audit details for an interview session with heuristic scores, sub-scores, and matched/missing keywords."""
    interview = db.query(Interview).options(
        joinedload(Interview.user),
        joinedload(Interview.question_results)
    ).filter(Interview.id == interview_id).first()

    if not interview:
        raise HTTPException(status_code=404, detail=f"Interview {interview_id} not found.")

    u = interview.user
    is_comp = (interview.completed_at is not None or (interview.questions_answered or 0) > 0)
    q_results = []
    for qr in (interview.question_results or []):
        matched_kws = list(qr.correct_concepts or [])
        missing_kws = list(qr.missing_concepts or [])
        rubric = qr.rubric_scores if isinstance(qr.rubric_scores, dict) else {}
        sub_scores = {
            "tfidf_similarity": rubric.get("tfidf_similarity", qr.semantic_similarity),
            "keyword_coverage": rubric.get("keyword_coverage", qr.concept_coverage),
            "length_completeness": rubric.get("length_completeness", qr.completeness),
            "relevance_score": qr.relevance_score,
            "communication_score": qr.communication_score,
        }
        q_results.append({
            "id": qr.id,
            "question_number": qr.question_number,
            "question": qr.question,
            "reference_answer": qr.reference_answer,
            "ideal_answer": qr.reference_answer,
            "transcript": qr.transcript,
            "score_type": "sentence_transformer",
            "final_score": qr.final_score,
            "sub_scores": sub_scores,
            "semantic_similarity": qr.semantic_similarity,
            "relevance_score": qr.relevance_score,
            "concept_coverage": qr.concept_coverage,
            "completeness": qr.completeness,
            "communication_score": qr.communication_score,
            "ai_feedback": qr.ai_feedback,
            "strengths": qr.strengths or [],
            "areas_for_improvement": qr.areas_for_improvement or [],
            "speech_analysis": qr.speech_analysis or {},
            "visual_analysis": qr.visual_analysis or {},
            "matched_keywords": matched_kws,
            "missing_keywords": missing_kws,
            "correct_concepts": matched_kws,
            "missing_concepts": missing_kws,
            "incorrect_claims": qr.incorrect_claims or []
        })

    _record_audit(
        db,
        current_admin,
        "ADMIN_INTERVIEW_DETAIL_VIEW",
        "interview",
        interview_id,
        {"user_id": interview.user_id},
        request.client.host if request.client else None,
    )
    db.commit()

    return {
        "status": "success",
        "score_type": "sentence_transformer",
        "interview": {
            "id": interview.id,
            "user_id": interview.user_id,
            "user_name": u.full_name if u else "Candidate",
            "user_email": u.email if u else "N/A",
            "target_role": interview.target_role,
            "experience_level": interview.experience_level,
            "interview_type": getattr(interview, "interview_type", None),
            "difficulty": getattr(interview, "difficulty", None),
            "status": "completed" if is_comp else "incomplete",
            "score_type": "sentence_transformer",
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

def _is_near_duplicate_question(db: Session, question_text: str, exclude_id: Optional[int] = None) -> bool:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    q_clean = clean_ml_text(question_text)
    if not q_clean:
        return False
    rows = db.query(Question.id, Question.question_text).all()
    texts = []
    for qid, qt in rows:
        if exclude_id is not None and qid == exclude_id:
            continue
        c = clean_ml_text(qt or "")
        if c == q_clean:
            return True
        if c:
            texts.append(c)
    if not texts:
        return False
    vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")
    mat = vec.fit_transform(texts)
    sims = cosine_similarity(vec.transform([q_clean]), mat).ravel()
    return bool(sims.size > 0 and float(sims.max()) >= 0.85)


@router.get("/questions", response_model=AdminQuestionsListResponse)
def list_admin_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    skill: Optional[str] = Query(None),
    sort: Optional[str] = Query("id_asc"),
    active_only: Optional[bool] = Query(False),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    """List and filter questions from the curated question bank with per-question stats."""
    query = db.query(Question)

    if active_only:
        query = query.filter(Question.is_active == 1)

    if category and category.strip() and category.strip().lower() != "all":
        query = query.filter(Question.category.ilike(f"%{category.strip()}%"))

    if role and role.strip() and role.strip().lower() != "all":
        query = query.filter(Question.role.ilike(f"%{role.strip()}%"))

    if difficulty and difficulty.strip() and difficulty.strip().lower() != "all":
        query = query.filter(Question.difficulty.ilike(f"%{difficulty.strip()}%"))

    if skill and skill.strip() and skill.strip().lower() != "all":
        sk_term = f"%{skill.strip()}%"
        query = query.filter(or_(Question.skill.ilike(sk_term), Question.skills.ilike(sk_term)))

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(or_(
            Question.question_text.ilike(term),
            Question.reference_answer.ilike(term),
            Question.skill.ilike(term),
            Question.skills.ilike(term),
        ))

    sort_k = (sort or "id_asc").strip().lower()
    if sort_k in {"id_desc", "newest"}:
        query = query.order_by(Question.id.desc())
    elif sort_k == "exposure_desc":
        query = query.order_by(Question.exposure_count.desc(), Question.id.asc())
    elif sort_k == "exposure_asc":
        query = query.order_by(Question.exposure_count.asc(), Question.id.asc())
    else:
        query = query.order_by(Question.id.asc())

    total_count = query.count()
    offset = (page - 1) * page_size
    questions = query.offset(offset).limit(page_size).all()

    q_ids = [q.id for q in questions]
    stats_map: Dict[int, Dict[str, Any]] = {}
    if q_ids:
        agg_rows = (
            db.query(
                UserQuestionHistory.question_id,
                func.count(UserQuestionHistory.id).label("cnt"),
                func.avg(UserQuestionHistory.score).label("avg_sc"),
            )
            .filter(UserQuestionHistory.question_id.in_(q_ids))
            .group_by(UserQuestionHistory.question_id)
            .all()
        )
        for qid, cnt, avg_sc in agg_rows:
            stats_map[int(qid)] = {
                "times_asked": int(cnt or 0),
                "avg_score": round(float(avg_sc), 2) if avg_sc is not None else None,
            }

    items: List[AdminQuestionItem] = []
    for q in questions:
        item = AdminQuestionItem.model_validate(q)
        st = stats_map.get(q.id, {})
        item.times_asked = max(int(q.exposure_count or 0), int(st.get("times_asked", 0)))
        item.avg_score = st.get("avg_score")
        items.append(item)

    return AdminQuestionsListResponse(
        questions=items,
        total_count=total_count,
        page=page,
        page_size=page_size
    )


@router.post("/questions/suggest")
def suggest_question_labels(
    req: AdminQuestionCreate,
    current_admin: User = Depends(get_current_admin_user),
):
    """Suggests category and difficulty using trained classical sklearn classifiers (with rule fallback)."""
    q_txt = (req.question_text or "").strip()
    ref_txt = (req.reference_answer or req.ideal_answer or "").strip()
    if not q_txt:
        raise HTTPException(status_code=400, detail="question_text is required for label suggestion.")

    from ml.ml_pipeline.question_selector import auto_label_question
    import joblib

    rule_meta = auto_label_question(q_txt, ref_txt)
    cat_sugg = rule_meta["category"]
    diff_sugg = rule_meta["difficulty"]
    cat_conf = None
    diff_conf = None
    source = "weak_rule"

    diff_path = os.path.join("models", "difficulty_classifier.joblib")
    try:
        q_cleaned = clean_ml_text(q_txt)
        if os.path.exists(diff_path):
            db_m = joblib.load(diff_path)
            d_idx = db_m["pipeline"].predict([q_cleaned])[0]
            d_pred = str(db_m["label_encoder"].inverse_transform([d_idx])[0]) if "label_encoder" in db_m else str(d_idx)
            diff_sugg = d_pred.capitalize()
            if hasattr(db_m["pipeline"], "predict_proba"):
                diff_conf = round(float(max(db_m["pipeline"].predict_proba([q_cleaned])[0])), 3)
            source = "ml_suggested"
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning("ML suggestion fallback to rules: %s", exc)

    return {
        "suggested_category": cat_sugg,
        "suggested_difficulty": diff_sugg,
        "suggested_role": rule_meta.get("role"),
        "suggested_skill": rule_meta.get("skill"),
        "category_confidence": cat_conf,
        "difficulty_confidence": diff_conf,
        "label_source": source,
    }


@router.get("/questions/export")
def export_admin_questions_csv(
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Exports filtered questions from MySQL as a downloadable CSV."""
    import csv
    from fastapi.responses import StreamingResponse

    q_query = db.query(Question)
    if active_only:
        q_query = q_query.filter(Question.is_active == 1)
    if category and category.lower() != "all":
        q_query = q_query.filter(Question.category.ilike(f"%{category.strip()}%"))
    if difficulty and difficulty.lower() != "all":
        q_query = q_query.filter(Question.difficulty.ilike(f"%{difficulty.strip()}%"))

    rows = q_query.order_by(Question.id.asc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "source_id", "question", "answer", "category", "interview_type", "role", "difficulty", "skill", "skills", "label_source", "exposure_count", "is_active"])
    for r in rows:
        writer.writerow([
            r.id, r.source_id, r.question_text, r.reference_answer, r.category,
            r.interview_type, r.role, r.difficulty, r.skill, r.skills,
            r.label_source, r.exposure_count, r.is_active,
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="questions_export.csv"'},
    )


@router.get("/questions/health")
def get_question_bank_health(
    max_session_size: int = Query(15, ge=5, le=30),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """
    Computes live MySQL question-bank health:
    - Counts per category x difficulty, per role, and per skill
    - Warnings where a pool < 2 * max_session_size (default 30)
    - Skills with < 20 active questions (Django, Laravel, PHP, C#, ASP.NET, MySQL, HTML, CSS, OOP, Oracle first)
    """
    active_qs = db.query(Question).filter(Question.is_active == 1).all()
    total_all = db.query(func.count(Question.id)).scalar() or 0
    threshold_pool = 2 * max_session_size

    cat_diff: Dict[str, Dict[str, int]] = {}
    role_counts: Dict[str, int] = {}
    skill_counts: Dict[str, int] = {}
    label_source_counts: Dict[str, int] = {}

    for q in active_qs:
        itype = (q.interview_type or "technical").strip().lower()
        cat_k = "Behavioral" if "behav" in itype else (q.category or "Technical").strip()
        diff_k = (q.difficulty or "Medium").strip().capitalize()
        cat_diff.setdefault(cat_k, {"Easy": 0, "Medium": 0, "Hard": 0})
        if diff_k not in cat_diff[cat_k]:
            cat_diff[cat_k][diff_k] = 0
        cat_diff[cat_k][diff_k] += 1

        r_k = (q.role or "General").strip()
        role_counts[r_k] = role_counts.get(r_k, 0) + 1

        ls_k = (q.label_source or ("weak_rule" if q.is_weak_label else "manual")).strip()
        label_source_counts[ls_k] = label_source_counts.get(ls_k, 0) + 1

        raw_sk = q.skills or q.skill or ""
        for part in str(raw_sk).split(","):
            s_clean = part.strip()
            if s_clean:
                skill_counts[s_clean] = skill_counts.get(s_clean, 0) + 1

    small_pool_warnings: List[Dict[str, Any]] = []
    for r_name, cnt in sorted(role_counts.items(), key=lambda x: x[1]):
        if cnt < threshold_pool:
            small_pool_warnings.append({"pool_type": "role", "name": r_name, "count": cnt, "min_recommended": threshold_pool})
    for c_name, d_map in sorted(cat_diff.items()):
        for d_name, cnt in d_map.items():
            if cnt < threshold_pool:
                small_pool_warnings.append({"pool_type": "category_x_difficulty", "name": f"{c_name} / {d_name}", "count": cnt, "min_recommended": threshold_pool})

    priority_skills = ["Django", "Laravel", "PHP", "C#", "ASP.NET", "MySQL", "HTML", "CSS", "OOP", "Oracle"]
    db_skills = db.query(Skill).filter(Skill.is_active == True).all()
    all_tracked_skills = {s.canonical_name for s in db_skills} | set(priority_skills) | set(skill_counts.keys())

    # Match case-insensitively against skill_counts
    sc_lower = {k.lower(): v for k, v in skill_counts.items()}
    priority_rank = {name.lower(): idx for idx, name in enumerate(priority_skills)}

    skills_below_20: List[Dict[str, Any]] = []
    for sk_name in all_tracked_skills:
        cnt = sc_lower.get(sk_name.lower(), 0)
        if cnt < 20:
            skills_below_20.append({
                "skill": sk_name,
                "count": cnt,
                "priority": sk_name.lower() in priority_rank,
                "_rank": priority_rank.get(sk_name.lower(), 999),
            })
    skills_below_20.sort(key=lambda x: (x["_rank"], x["count"], x["skill"].lower()))
    for item in skills_below_20:
        item.pop("_rank", None)

    return {
        "total_questions": int(total_all),
        "active_questions": len(active_qs),
        "max_session_size": max_session_size,
        "recommended_min_pool": threshold_pool,
        "category_x_difficulty": cat_diff,
        "by_role": dict(sorted(role_counts.items(), key=lambda x: -x[1])),
        "by_skill": dict(sorted(skill_counts.items(), key=lambda x: -x[1])[:40]),
        "label_sources": label_source_counts,
        "small_pool_warnings": small_pool_warnings,
        "skills_below_20": skills_below_20,
    }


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
    if _is_near_duplicate_question(db, req.question_text.strip()):
        raise HTTPException(
            status_code=409,
            detail="Near-duplicate question detected (TF-IDF cosine >= 0.85)."
        )

    target_role = (req.target_role or req.role or "").strip()
    req_cat = (req.category or "").strip()
    req_diff = (req.difficulty or "").strip()
    req_skill = (req.keywords or req.skill or "").strip()

    from ml.ml_pipeline.question_selector import auto_label_question
    auto_meta = auto_label_question(req.question_text.strip(), ref_ans)

    assigned_category = auto_meta["category"] if (not req_cat or req_cat.lower() == "auto") else req_cat
    assigned_diff = auto_meta["difficulty"] if (not req_diff or req_diff.lower() == "auto") else req_diff
    assigned_role = target_role or auto_meta["role"] or "Software Engineer"
    assigned_skill = req_skill or auto_meta["skill"]
    assigned_type = "behavioral" if "behavioral" in assigned_category.lower() else auto_meta["interview_type"]
    is_weak = True if (not req_diff or req_diff.lower() == "auto") else False
    lbl_src = (req.label_source or ("weak_rule" if is_weak else "manual_admin")).strip()
    is_act = 1 if req.is_active in [True, 1, "1", "true", "True"] else 0

    new_q = Question(
        source_id=f"custom_{uuid.uuid4().hex[:8]}",
        question_text=req.question_text.strip(),
        reference_answer=ref_ans,
        category=assigned_category,
        interview_type=assigned_type,
        role=assigned_role,
        difficulty=assigned_diff,
        is_weak_label=is_weak,
        label_source=lbl_src,
        skill=assigned_skill,
        skills=assigned_skill,
        source_dataset="Administrator Manual Entry",
        source_version="1.0",
        is_active=is_act
    )
    db.add(new_q)
    db.flush()
    _record_audit(db, current_admin, "QUESTION_CREATE", "question", new_q.id, {"role": assigned_role, "difficulty": assigned_diff, "is_active": is_act})
    db.commit()
    db.refresh(new_q)
    invalidate_admin_dashboard_cache()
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
        qt_clean = req.question_text.strip()
        if not qt_clean:
            raise HTTPException(status_code=400, detail="question_text cannot be empty.")
        if _is_near_duplicate_question(db, qt_clean, exclude_id=question_id):
            raise HTTPException(status_code=409, detail="Near-duplicate question detected (TF-IDF cosine >= 0.85).")
        q.question_text = qt_clean
    ref_ans = req.reference_answer or req.ideal_answer
    if ref_ans is not None:
        if not ref_ans.strip():
            raise HTTPException(status_code=400, detail="reference_answer cannot be empty.")
        q.reference_answer = ref_ans.strip()
    if req.category is not None:
        q.category = req.category.strip()
    target_role = req.target_role or req.role
    if target_role is not None:
        q.role = target_role.strip()
    if req.difficulty is not None:
        q.difficulty = req.difficulty.strip()
        q.is_weak_label = False
        q.label_source = (req.label_source or "manual_admin").strip()
    sk_val = req.keywords or req.skill
    if sk_val is not None:
        q.skill = sk_val.strip()
        q.skills = sk_val.strip()
    if req.is_active is not None:
        q.is_active = 1 if req.is_active in [True, 1, "1", "true", "True"] else 0

    _record_audit(db, current_admin, "QUESTION_UPDATE", "question", question_id)
    db.commit()
    db.refresh(q)
    invalidate_admin_dashboard_cache()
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
    _record_audit(db, current_admin, "QUESTION_TOGGLE_ACTIVE", "question", q.id, {"is_active": q.is_active})
    db.commit()
    db.refresh(q)
    invalidate_admin_dashboard_cache()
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
    _record_audit(db, current_admin, "QUESTION_DELETE", "question", question_id)
    db.commit()
    invalidate_admin_dashboard_cache()
    return {
        "status": "success",
        "message": f"Question {question_id} deleted successfully.",
        "detail": f"Question #{question_id} deleted successfully"
    }


ALLOWED_DATASET_EXTENSIONS = {".csv", ".xlsx"}
MAX_DATASET_UPLOAD_BYTES = int(os.getenv("MAX_DATASET_UPLOAD_BYTES", str(10 * 1024 * 1024)))  # 10 MB


@router.post("/datasets/import")
async def bulk_import_dataset_questions(
    request: Request,
    file: UploadFile = File(...),
    default_type: str = Form("technical"),
    dry_run: bool = Form(False),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """
    Bulk-imports question datasets into MySQL `questions` table with strict CSV/XLSX
    extension, size (10MB), magic-byte validation, synonym normalization, TF-IDF >= 0.85 dedup,
    optional `dry_run` preview, and SHA-256 idempotency via `dataset_imports`.
    """
    import hashlib
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    if not file.filename or not file.filename.strip():
        raise HTTPException(status_code=400, detail="Dataset filename must not be empty.")

    ext = os.path.splitext(file.filename.strip().lower())[1]
    if ext not in ALLOWED_DATASET_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported dataset format '{ext}'. Only .csv and .xlsx files are allowed.",
        )

    raw_bytes = await file.read()
    if len(raw_bytes) > MAX_DATASET_UPLOAD_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"Dataset file exceeds maximum size limit ({MAX_DATASET_UPLOAD_BYTES // (1024 * 1024)}MB).",
        )
    if len(raw_bytes) < 5:
        raise HTTPException(status_code=400, detail="Uploaded dataset file is empty.")

    if ext == ".xlsx":
        if not raw_bytes.startswith(b"PK\x03\x04"):
            raise HTTPException(status_code=400, detail="Invalid XLSX file signature.")
        try:
            df = pd.read_excel(io.BytesIO(raw_bytes))
        except Exception:
            raise HTTPException(status_code=400, detail="Failed to read uploaded XLSX file.")
    else:
        if b"\x00" in raw_bytes:
            raise HTTPException(status_code=400, detail="Invalid CSV file: binary NUL bytes detected.")
        try:
            df = pd.read_csv(io.BytesIO(raw_bytes))
        except Exception:
            raise HTTPException(status_code=400, detail="Failed to parse uploaded CSV file.")

    cols_map = {str(c).strip().lower(): c for c in df.columns}
    q_col = cols_map.get("question") or cols_map.get("question_text")
    a_col = cols_map.get("answer") or cols_map.get("reference_answer") or cols_map.get("ideal_answer")
    if not q_col or not a_col:
        raise HTTPException(
            status_code=422,
            detail="Dataset must contain 'question' (or 'question_text') and 'answer' (or 'reference_answer') columns.",
        )

    existing_qs = [q.question_text for q in db.query(Question.question_text).all()]
    existing_lower = {clean_ml_text(t) for t in existing_qs if t}
    tfidf_vec = None
    existing_mat = None
    if existing_qs:
        tfidf_vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")
        existing_mat = tfidf_vec.fit_transform([clean_ml_text(t) for t in existing_qs])

    rows_read = len(df)
    file_hash = hashlib.sha256(raw_bytes).hexdigest()[:16]
    imp_key = f"admin_{file_hash}"

    if not dry_run:
        prev_imp = db.query(DatasetImport).filter(DatasetImport.import_key == imp_key).first()
        if prev_imp is not None:
            return {
                "status": "unchanged",
                "import_key": imp_key,
                "rows_read": rows_read,
                "rows_imported": 0,
                "rows_skipped": rows_read,
                "dedup_threshold": 0.85,
            }

    imported = 0
    skipped = 0
    preview_rows: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        q_txt = str(row.get(q_col) or "").strip()
        a_txt = str(row.get(a_col) or "").strip()
        if len(q_txt) < 8 or len(a_txt) < 4 or q_txt.lower() == "nan" or a_txt.lower() == "nan":
            skipped += 1
            continue
        q_clean = clean_ml_text(q_txt)
        if q_clean in existing_lower:
            skipped += 1
            continue
        if tfidf_vec is not None and existing_mat is not None and existing_mat.shape[0] > 0:
            sims = cosine_similarity(tfidf_vec.transform([q_clean]), existing_mat).ravel()
            if sims.size > 0 and float(sims.max()) >= 0.85:
                skipped += 1
                continue

        raw_skill = str(row.get(cols_map.get("skill", ""), "") or "").strip()
        if raw_skill.lower() == "nan":
            raw_skill = ""
        norm_sk = normalize_skill(raw_skill) if raw_skill else "General"
        raw_role = str(row.get(cols_map.get("role", ""), "") or "").strip()
        role_val = "Software Engineer" if not raw_role or raw_role.lower() == "nan" else raw_role
        raw_diff = str(row.get(cols_map.get("difficulty", ""), "") or "").strip()
        diff_val = "Medium" if not raw_diff or raw_diff.lower() == "nan" else raw_diff.capitalize()
        raw_cat = str(row.get(cols_map.get("category", ""), "") or "").strip()
        cat_val = "Technical" if not raw_cat or raw_cat.lower() == "nan" else raw_cat
        raw_type = str(row.get(cols_map.get("interview_type", ""), "") or default_type).strip().lower()
        itype_val = "behavioral" if ("behav" in raw_type or "behav" in cat_val.lower()) else "technical"

        if dry_run:
            if len(preview_rows) < 10:
                preview_rows.append({"question": q_txt[:100], "skill": norm_sk, "role": role_val, "difficulty": diff_val, "interview_type": itype_val})
            existing_lower.add(q_clean)
            imported += 1
            continue

        db.add(
            Question(
                source_id=f"imp_{uuid.uuid4().hex[:10]}",
                question_text=q_txt,
                reference_answer=a_txt,
                skill=norm_sk,
                skills=norm_sk,
                role=role_val,
                difficulty=diff_val,
                category=cat_val,
                interview_type=itype_val,
                is_weak_label=True,
                label_source="dataset_import",
                source_dataset=f"admin_upload:{os.path.basename(file.filename)[:80]}",
                source_version="1.0",
                is_active=1,
            )
        )
        existing_lower.add(q_clean)
        imported += 1

    if dry_run:
        return {
            "status": "preview",
            "import_key": imp_key,
            "rows_read": rows_read,
            "would_import": imported,
            "would_skip": skipped,
            "preview_rows": preview_rows,
            "dedup_threshold": 0.85,
        }

    db.add(
        DatasetImport(
            import_key=imp_key,
            dataset_name=os.path.basename(file.filename)[:140],
            source_type=ext.lstrip("."),
            source_path=os.path.basename(file.filename)[:255],
            source_license="admin_upload",
            rows_read=rows_read,
            rows_imported=imported,
            rows_updated=0,
            rows_skipped=skipped,
            dedup_threshold=0.85,
            status="completed",
            uploaded_by=current_admin.id,
            summary_json={"imported": imported, "skipped": skipped, "format": ext},
        )
    )
    _record_audit(
        db,
        current_admin,
        "DATASET_BULK_IMPORT",
        "dataset_import",
        imp_key,
        {"filename": os.path.basename(file.filename), "rows_read": rows_read, "rows_imported": imported, "rows_skipped": skipped},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_admin_dashboard_cache()
    return {
        "status": "success",
        "import_key": imp_key,
        "rows_read": rows_read,
        "rows_imported": imported,
        "rows_skipped": skipped,
    }


# ==============================================================================
# ML MODELS, TRAINING RUNS, BACKGROUND RETRAIN & ROLLBACK (MYSQL-BACKED)
# ==============================================================================

_ML_RETRAIN_LOCK = threading.Lock()
_ML_RETRAIN_JOBS: Dict[str, Dict[str, Any]] = {}


def _next_model_version(current_ver: Optional[str]) -> str:
    if not current_ver:
        return "v1"
    s = str(current_ver).strip().lower()
    if s.startswith("v") and s[1:].isdigit():
        return f"v{int(s[1:]) + 1}"
    return f"{current_ver}.1"


def _copy_if_exists(src: str, dst: str) -> None:
    if os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def _load_step2_artifacts_if_needed() -> Dict[str, Any]:
    comp_path = os.path.join("ml", "evaluation", "stage4_model_comparison.json")
    cm_diff_path = os.path.join("ml", "evaluation", "confusion_matrix_difficulty.json")
    comp = json.load(open(comp_path, "r", encoding="utf-8")) if os.path.exists(comp_path) else {}
    cm_d = json.load(open(cm_diff_path, "r", encoding="utf-8")) if os.path.exists(cm_diff_path) else {}
    return {"comparison": comp, "cm_difficulty": cm_d, "cm_category": {}}


def execute_ml_retrain_job(
    job_id: str,
    admin_id: Optional[int],
    admin_email: str,
    thresholds: Optional[Dict[str, float]] = None,
    runner_fn: Optional[Callable[[], Any]] = None,
) -> Dict[str, Any]:
    """
    Executes difficulty classifier retraining safely with backup snapshot, minimum metric gating,
    MySQL ml_training_runs + audit_log persistence, and rollback preservation.
    """
    th = thresholds or {
        "min_difficulty_accuracy": 0.70,
        "min_difficulty_f1": 0.68,
    }
    backup_dir = os.path.join("models", f"_backup_{job_id}")
    archive_dir = os.path.join("models", "archive")
    tracked_files = [
        os.path.join("models", "difficulty_classifier.joblib"),
        os.path.join("models", "stage4_models_metadata.json"),
        os.path.join("ml", "evaluation", "stage4_model_comparison.json"),
        os.path.join("ml", "evaluation", "stage4_model_comparison.csv"),
        os.path.join("ml", "evaluation", "confusion_matrix_difficulty.json"),
        os.path.join("ml", "evaluation", "confusion_matrix_difficulty.png"),
    ]

    with _ML_RETRAIN_LOCK:
        _ML_RETRAIN_JOBS[job_id] = {
            "job_id": job_id,
            "status": "running",
            "activated": False,
            "started_at": datetime.utcnow().isoformat(),
            "finished_at": None,
            "error": None,
            "thresholds": th,
        }

    # Backup current artifacts cleanly before training touches disk
    for rel in tracked_files:
        _copy_if_exists(rel, os.path.join(backup_dir, rel))

    try:
        if runner_fn is not None:
            custom_out = runner_fn()
        else:
            from ml.ml_pipeline.stage4_train_classifiers import main as stage4_run
            stage4_run()
            custom_out = None

        if isinstance(custom_out, dict) and ("difficulty_summary" in custom_out or "metadata" in custom_out):
            comp_data = custom_out
            cm_diff = custom_out.get("cm_difficulty") or _load_step2_artifacts_if_needed()["cm_difficulty"]
        else:
            arts = _load_step2_artifacts_if_needed()
            comp_data = arts["comparison"]
            cm_diff = arts["cm_difficulty"]

        diff_sum = comp_data.get("difficulty_summary") or (comp_data.get("metadata") or {}).get("difficulty") or {}
        d_test = diff_sum.get("test_metrics") or {}

        d_acc = float(d_test.get("accuracy") or 0.0)
        d_f1 = float(d_test.get("f1_macro") or 0.0)

        failures: List[str] = []
        if d_acc < float(th.get("min_difficulty_accuracy", 0.70)):
            failures.append(f"difficulty test_accuracy={d_acc:.4f} < min={th['min_difficulty_accuracy']:.4f}")
        if d_f1 < float(th.get("min_difficulty_f1", 0.68)):
            failures.append(f"difficulty test_f1_macro={d_f1:.4f} < min={th['min_difficulty_f1']:.4f}")

        if failures:
            raise ValueError("Threshold check failed: " + "; ".join(failures))

        # Training succeeded and passed all thresholds: archive previous .joblib files & update MySQL
        gold_eval = comp_data.get("gold_evaluation")
        runs_list = list(comp_data.get("comparison_table") or [])
        cm_by_task = {"difficulty": cm_diff}
        new_versions: Dict[str, str] = {}

        with SessionLocal() as db:
            model_id_by_task: Dict[str, int] = {}
            winner_by_task: Dict[str, str] = {}

            for model_key, task_name, sm in [
                ("difficulty_classifier", "difficulty", diff_sum),
            ]:
                best_name = str(sm.get("best_model") or "")
                winner_by_task[task_name] = best_name
                test_m = sm.get("test_metrics") or {}
                base_m = sm.get("rule_baseline_test") or {}
                lift_m = sm.get("lift_vs_rule_baseline") or {}
                is_weak = bool(sm.get("is_weak_label", task_name == "difficulty"))
                task_runs = [r for r in runs_list if r.get("task") == task_name and r.get("model") == best_name]
                tr_row = task_runs[0] if task_runs else {}
                n_tr = int(tr_row.get("n_train") or 0)
                n_va = int(tr_row.get("n_val") or 0)
                n_te = int(tr_row.get("n_test") or 0)

                m_obj = db.query(MLModel).filter(MLModel.model_key == model_key).first()
                prev_ver = m_obj.version if m_obj else "v0"
                new_ver = _next_model_version(prev_ver) if m_obj else "v1"
                new_versions[model_key] = new_ver

                # Archive previous active joblib from backup_dir
                src_backup_joblib = os.path.join(backup_dir, "models", f"{model_key}.joblib")
                archived_prev_path = None
                if os.path.exists(src_backup_joblib):
                    os.makedirs(archive_dir, exist_ok=True)
                    archived_prev_path = os.path.join(archive_dir, f"{model_key}_{prev_ver}_{job_id}.joblib")
                    shutil.copy2(src_backup_joblib, archived_prev_path)

                disclosure = (
                    "Weak heuristic difficulty labels (is_weak_label=True); behavioral difficulty remains rule-based."
                    if task_name == "difficulty"
                    else "Technical vs Behavioral classifier; behavioral test support n=7 (GPL-3.0)."
                )
                if m_obj is None:
                    m_obj = MLModel(
                        model_key=model_key,
                        task_name=task_name,
                        model_name=best_name,
                        model_family="classical_sklearn",
                        vectorizer_spec="PureTfidfVectorizer(word 1-2, char_wb 3-5)",
                        artifact_path=str(sm.get("model_path") or f"models/{model_key}.joblib"),
                        version=new_ver,
                        previous_version=None,
                        previous_artifact_path=archived_prev_path,
                        is_active=True,
                        is_weak_label=is_weak,
                        n_train=n_tr,
                        n_val=n_va,
                        n_test=n_te,
                        test_accuracy=test_m.get("accuracy"),
                        test_f1_macro=test_m.get("f1_macro"),
                        baseline_accuracy=base_m.get("accuracy"),
                        baseline_f1_macro=base_m.get("f1_macro"),
                        lift_accuracy=lift_m.get("accuracy"),
                        lift_f1_macro=lift_m.get("f1_macro"),
                        confusion_matrix_json=cm_by_task.get(task_name),
                        gold_eval_json=gold_eval if task_name == "difficulty" else None,
                        disclosure_text=disclosure,
                    )
                    db.add(m_obj)
                    db.flush()
                else:
                    m_obj.previous_version = prev_ver
                    m_obj.previous_artifact_path = archived_prev_path or m_obj.previous_artifact_path
                    m_obj.version = new_ver
                    m_obj.model_name = best_name
                    m_obj.is_active = True
                    m_obj.is_weak_label = is_weak
                    m_obj.n_train = n_tr
                    m_obj.n_val = n_va
                    m_obj.n_test = n_te
                    m_obj.test_accuracy = test_m.get("accuracy")
                    m_obj.test_f1_macro = test_m.get("f1_macro")
                    m_obj.baseline_accuracy = base_m.get("accuracy")
                    m_obj.baseline_f1_macro = base_m.get("f1_macro")
                    m_obj.lift_accuracy = lift_m.get("accuracy")
                    m_obj.lift_f1_macro = lift_m.get("f1_macro")
                    m_obj.confusion_matrix_json = cm_by_task.get(task_name)
                    m_obj.gold_eval_json = gold_eval if task_name == "difficulty" else None
                    m_obj.disclosure_text = disclosure

                model_id_by_task[task_name] = m_obj.id

            for r in runs_list:
                t_name = str(r.get("task") or "")
                m_name = str(r.get("model") or "")
                is_sel = (m_name == winner_by_task.get(t_name))
                sm_task = diff_sum
                db.add(
                    MLTrainingRun(
                        run_key=f"{job_id}:{t_name}:{m_name}",
                        job_id=job_id,
                        ml_model_id=model_id_by_task.get(t_name) if is_sel else None,
                        task_name=t_name,
                        model_name=m_name,
                        status="completed",
                        is_selected=is_sel,
                        is_weak_label=bool(r.get("is_weak_label", t_name == "difficulty")),
                        n_train=int(r.get("n_train") or 0),
                        n_val=int(r.get("n_val") or 0),
                        n_test=int(r.get("n_test") or 0),
                        cv_5fold_f1_macro=r.get("cv_5fold_f1_macro"),
                        val_accuracy=r.get("val_accuracy"),
                        val_f1_macro=r.get("val_f1_macro"),
                        test_accuracy=float(r.get("test_accuracy") or 0.0),
                        test_precision_macro=r.get("test_precision_macro"),
                        test_recall_macro=r.get("test_recall_macro"),
                        test_f1_macro=float(r.get("test_f1_macro") or 0.0),
                        lift_acc_vs_rule=r.get("lift_acc_vs_rule"),
                        lift_f1_vs_rule=r.get("lift_f1_vs_rule"),
                        best_params_json=r.get("best_params"),
                        per_class_test_json=r.get("per_class_test"),
                        confusion_matrix_json=cm_by_task.get(t_name) if is_sel else None,
                        warnings_json=sm_task.get("warnings") or [],
                        gold_eval_json=gold_eval if t_name == "difficulty" else None,
                        fit_seconds=r.get("fit_seconds"),
                    )
                )

            db.add(
                AuditLog(
                    admin_user_id=admin_id,
                    admin_email=admin_email,
                    action="ML_RETRAIN_ACTIVATED",
                    target_type="ml_model",
                    target_id=job_id,
                    details_json={"new_versions": new_versions, "difficulty_acc": d_acc},
                )
            )
            db.commit()

        result_state = {
            "job_id": job_id,
            "status": "completed",
            "activated": True,
            "new_versions": new_versions,
            "finished_at": datetime.utcnow().isoformat(),
            "error": None,
        }
        with _ML_RETRAIN_LOCK:
            _ML_RETRAIN_JOBS[job_id] = result_state
        return result_state

    except Exception as exc:
        err_msg = str(exc)
        # Restore backup artifacts cleanly so previous active .joblib on disk is never replaced on failure
        for rel in tracked_files:
            backed = os.path.join(backup_dir, rel)
            if os.path.exists(backed):
                _copy_if_exists(backed, rel)

        with SessionLocal() as db:
            db.add(
                MLTrainingRun(
                    run_key=f"{job_id}:failed",
                    job_id=job_id,
                    ml_model_id=None,
                    task_name="retrain_job",
                    model_name="pipeline",
                    status="failed",
                    is_selected=False,
                    is_weak_label=True,
                    n_train=0,
                    n_val=0,
                    n_test=0,
                    test_accuracy=0.0,
                    test_f1_macro=0.0,
                    warnings_json=[err_msg],
                    error_message=err_msg,
                )
            )
            db.add(
                AuditLog(
                    admin_user_id=admin_id,
                    admin_email=admin_email,
                    action="ML_RETRAIN_FAILED",
                    target_type="ml_model",
                    target_id=job_id,
                    details_json={"error": err_msg, "active_model_preserved": True},
                )
            )
            db.commit()

        fail_state = {
            "job_id": job_id,
            "status": "failed",
            "activated": False,
            "finished_at": datetime.utcnow().isoformat(),
            "error": err_msg,
        }
        with _ML_RETRAIN_LOCK:
            _ML_RETRAIN_JOBS[job_id] = fail_state
        return fail_state

    finally:
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)


@router.get("/ml-models")
def get_admin_ml_models(
    request: Request,
    runs_page: int = Query(1, ge=1),
    runs_page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Returns real classical ML models from MySQL ml_models, paginated training runs, confusion matrices & disclosures."""
    models_rows = db.query(MLModel).order_by(MLModel.task_name.asc()).all()
    runs_q = db.query(MLTrainingRun)
    runs_total_count = runs_q.count()
    runs_rows = (
        runs_q.order_by(MLTrainingRun.id.desc())
        .offset((runs_page - 1) * runs_page_size)
        .limit(runs_page_size)
        .all()
    )

    models_out = []
    gold_eval_out = None
    for m in models_rows:
        g_eval = getattr(m, "gold_eval_json", None)
        if isinstance(g_eval, dict) and g_eval.get("status") == "evaluated":
            gold_eval_out = g_eval
        models_out.append({
            "id": m.id,
            "model_key": m.model_key,
            "task_name": m.task_name,
            "model_name": m.model_name,
            "model_family": m.model_family,
            "vectorizer_spec": m.vectorizer_spec,
            "artifact_path": m.artifact_path,
            "version": getattr(m, "version", "v1"),
            "previous_version": getattr(m, "previous_version", None),
            "previous_artifact_path": getattr(m, "previous_artifact_path", None),
            "can_rollback": bool(getattr(m, "previous_version", None) and getattr(m, "previous_artifact_path", None) and os.path.exists(str(getattr(m, "previous_artifact_path", "")))),
            "is_active": bool(m.is_active),
            "is_weak_label": bool(m.is_weak_label),
            "n_train": getattr(m, "n_train", 0),
            "n_val": getattr(m, "n_val", 0),
            "n_test": getattr(m, "n_test", 0),
            "test_accuracy": m.test_accuracy,
            "test_f1_macro": m.test_f1_macro,
            "baseline_accuracy": m.baseline_accuracy,
            "baseline_f1_macro": getattr(m, "baseline_f1_macro", None),
            "lift_accuracy": m.lift_accuracy,
            "lift_f1_macro": getattr(m, "lift_f1_macro", None),
            "confusion_matrix": m.confusion_matrix_json or {},
            "disclosure_text": m.disclosure_text,
            "updated_at": m.updated_at.isoformat() if m.updated_at else None,
        })

    runs_out = [
        {
            "id": r.id,
            "run_key": r.run_key,
            "job_id": getattr(r, "job_id", None),
            "task_name": r.task_name,
            "model_name": r.model_name,
            "status": getattr(r, "status", "completed"),
            "is_selected": bool(r.is_selected),
            "is_weak_label": bool(r.is_weak_label),
            "n_train": r.n_train,
            "n_val": r.n_val,
            "n_test": r.n_test,
            "cv_5fold_f1_macro": r.cv_5fold_f1_macro,
            "val_accuracy": r.val_accuracy,
            "val_f1_macro": r.val_f1_macro,
            "test_accuracy": r.test_accuracy,
            "test_f1_macro": r.test_f1_macro,
            "lift_acc_vs_rule": r.lift_acc_vs_rule,
            "lift_f1_vs_rule": r.lift_f1_vs_rule,
            "error_message": getattr(r, "error_message", None),
            "fit_seconds": r.fit_seconds,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in runs_rows
    ]

    _record_audit(
        db,
        current_admin,
        "ADMIN_ML_MODELS_VIEW",
        "ml_model",
        None,
        {"models_count": len(models_out)},
        request.client.host if request.client else None,
    )
    db.commit()

    with _ML_RETRAIN_LOCK:
        jobs_snapshot = list(_ML_RETRAIN_JOBS.values())[-5:]

    return {
        "status": "success",
        "models": models_out,
        "training_runs": runs_out,
        "runs_total_count": runs_total_count,
        "runs_page": runs_page,
        "runs_page_size": runs_page_size,
        "gold_evaluation": gold_eval_out,
        "recent_jobs": jobs_snapshot,
        "disclosures": [
            "Difficulty labels (Easy / Medium / Hard) on technical questions are weak heuristic labels (is_weak_label=True), not externally graded ground truth; behavioral difficulty remains rule-based.",
            "Answer scoring is strictly a deterministic classical 'heuristic' score (TF-IDF cosine + stemmed keyword coverage + length completeness + STAR structure rules) — no ML regressor is trained on formula scores.",
        ],
    }


@router.post("/ml-models/retrain", status_code=status.HTTP_202_ACCEPTED)
def trigger_ml_retrain(
    request: Request,
    background_tasks: BackgroundTasks,
    req: Optional[MLRetrainRequest] = Body(default=None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Queues an asynchronous background retrain job with metric-threshold gating & audit logging."""
    job_id = f"retrain_{uuid.uuid4().hex[:10]}"
    cfg = req or MLRetrainRequest()
    thresholds = {
        "min_difficulty_accuracy": float(cfg.min_difficulty_accuracy or 0.70),
        "min_difficulty_f1": float(cfg.min_difficulty_f1 or 0.68),
        "min_category_accuracy": float(cfg.min_category_accuracy or 0.85),
        "min_category_f1": float(cfg.min_category_f1 or 0.75),
    }

    with _ML_RETRAIN_LOCK:
        _ML_RETRAIN_JOBS[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "activated": False,
            "queued_at": datetime.utcnow().isoformat(),
            "thresholds": thresholds,
        }

    _record_audit(
        db,
        current_admin,
        "ML_RETRAIN_QUEUED",
        "ml_model",
        job_id,
        thresholds,
        request.client.host if request.client else None,
    )
    db.commit()

    background_tasks.add_task(
        execute_ml_retrain_job,
        job_id,
        current_admin.id,
        current_admin.email,
        thresholds,
        None,
    )
    return {"status": "queued", "job_id": job_id, "thresholds": thresholds}


@router.get("/ml-models/jobs/{job_id}")
def get_ml_retrain_job_status(
    job_id: str,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Returns live status of a retrain background job plus persisted ml_training_runs."""
    with _ML_RETRAIN_LOCK:
        mem_job = _ML_RETRAIN_JOBS.get(job_id)

    db_runs = (
        db.query(MLTrainingRun)
        .filter(MLTrainingRun.job_id == job_id)
        .order_by(MLTrainingRun.id.asc())
        .all()
    )
    if mem_job is None and not db_runs:
        raise HTTPException(status_code=404, detail=f"Training job '{job_id}' not found.")

    state = dict(mem_job) if mem_job else {
        "job_id": job_id,
        "status": db_runs[0].status if db_runs else "unknown",
        "activated": any(r.is_selected and r.status == "completed" for r in db_runs),
    }
    state["runs"] = [
        {
            "task_name": r.task_name,
            "model_name": r.model_name,
            "status": r.status,
            "is_selected": bool(r.is_selected),
            "test_accuracy": r.test_accuracy,
            "test_f1_macro": r.test_f1_macro,
            "error_message": r.error_message,
        }
        for r in db_runs
    ]
    return state


@router.post("/ml-models/{model_key}/rollback")
def rollback_ml_model_version(
    model_key: str,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Restores the previous archived .joblib artifact & version for the specified ML model."""
    m_obj = db.query(MLModel).filter(MLModel.model_key == model_key).first()
    if not m_obj:
        raise HTTPException(status_code=404, detail=f"Model '{model_key}' not found.")

    prev_ver = getattr(m_obj, "previous_version", None)
    prev_path = getattr(m_obj, "previous_artifact_path", None)
    if not prev_ver or not prev_path or not os.path.exists(prev_path):
        raise HTTPException(status_code=400, detail=f"No archived previous version available for '{model_key}'.")

    cur_ver = m_obj.version
    cur_path = m_obj.artifact_path
    archive_dir = os.path.join("models", "archive")
    os.makedirs(archive_dir, exist_ok=True)
    rolled_backup = os.path.join(archive_dir, f"{model_key}_{cur_ver}_pre_rollback_{uuid.uuid4().hex[:6]}.joblib")
    if os.path.exists(cur_path):
        shutil.copy2(cur_path, rolled_backup)

    shutil.copy2(prev_path, cur_path)
    m_obj.version = prev_ver
    m_obj.previous_version = cur_ver
    m_obj.previous_artifact_path = rolled_backup

    _record_audit(
        db,
        current_admin,
        "ML_MODEL_ROLLBACK",
        "ml_model",
        model_key,
        {"rolled_back_from": cur_ver, "restored_version": prev_ver},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(m_obj)
    return {
        "status": "success",
        "model_key": model_key,
        "restored_version": m_obj.version,
        "previous_version": m_obj.previous_version,
    }


# ==============================================================================
# ADMIN STEP 3D: SKILLS, SYNONYMS & ROLE MAPPING CRUD (MYSQL -> PARSER & SELECTOR)
# ==============================================================================

def _serialize_skill_row(sk: Skill) -> Dict[str, Any]:
    return {
        "id": sk.id,
        "canonical_name": sk.canonical_name,
        "category": sk.category or "resume_core",
        "min_target_questions": int(sk.min_target_questions or 20),
        "question_count": int(sk.question_count or 0),
        "is_active": bool(sk.is_active),
        "synonyms": [{"id": ss.id, "alias": ss.alias} for ss in sorted(sk.synonyms or [], key=lambda x: x.alias)],
        "updated_at": sk.updated_at.isoformat() if sk.updated_at else None,
    }


def _serialize_role_row(r: Role) -> Dict[str, Any]:
    return {
        "id": r.id,
        "canonical_role": r.canonical_role,
        "ui_chip_label": r.ui_chip_label,
        "dataset_roles": list(r.dataset_roles_json or []),
        "fallback_roles": list(r.fallback_roles_json or []),
        "keywords": list(r.keywords_json or []),
        "requires_both_buckets": bool(getattr(r, "requires_both_buckets", False)),
        "question_count": int(r.question_count or 0),
        "is_active": bool(r.is_active),
        "updated_at": r.updated_at.isoformat() if r.updated_at else None,
    }


@router.get("/skills-roles")
def get_admin_skills_and_roles(
    skills_page: int = Query(1, ge=1),
    skills_page_size: int = Query(100, ge=1, le=200),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Returns paginated canonical skills + synonyms and UI role mappings from MySQL (no N+1)."""
    sk_q = db.query(Skill)
    skills_total_count = sk_q.count()
    skills = (
        sk_q.options(selectinload(Skill.synonyms))
        .order_by(Skill.canonical_name.asc())
        .offset((skills_page - 1) * skills_page_size)
        .limit(skills_page_size)
        .all()
    )
    roles = db.query(Role).order_by(Role.id.asc()).all()
    return {
        "status": "success",
        "source": "mysql",
        "skills": [_serialize_skill_row(s) for s in skills],
        "skills_total_count": skills_total_count,
        "skills_page": skills_page,
        "skills_page_size": skills_page_size,
        "roles": [_serialize_role_row(r) for r in roles],
    }


@router.post("/skills", status_code=status.HTTP_201_CREATED)
def create_admin_skill(
    req: AdminSkillCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Creates a canonical skill (plus optional aliases) in MySQL and invalidates caches."""
    canon = (req.canonical_name or "").strip()
    if not canon:
        raise HTTPException(status_code=422, detail="canonical_name is required.")

    existing = db.query(Skill).filter(func.lower(Skill.canonical_name) == canon.lower()).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"Skill '{canon}' already exists.")

    sk = Skill(
        canonical_name=canon,
        category=(req.category or "resume_core").strip(),
        min_target_questions=max(1, int(req.min_target_questions or 20)),
        question_count=0,
        is_active=bool(req.is_active),
    )
    db.add(sk)
    db.flush()

    added_aliases: List[str] = []
    candidate_aliases = [canon.lower()] + [str(a).strip().lower() for a in (req.aliases or []) if str(a).strip()]
    for al in dict.fromkeys(candidate_aliases):
        dup = db.query(SkillSynonym).filter(SkillSynonym.alias == al).first()
        if dup:
            raise HTTPException(status_code=409, detail=f"Synonym alias '{al}' already belongs to another skill.")
        db.add(SkillSynonym(skill_id=sk.id, alias=al))
        added_aliases.append(al)

    _record_audit(
        db,
        current_admin,
        "SKILL_CREATE",
        "skill",
        sk.id,
        {"canonical_name": canon, "aliases": added_aliases, "is_active": sk.is_active},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(sk)
    invalidate_runtime_config_cache()
    return {"status": "success", "skill": _serialize_skill_row(sk)}


@router.put("/skills/{skill_id}")
def update_admin_skill(
    skill_id: int,
    req: AdminSkillUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Updates a skill's canonical name, category, target threshold, or active flag."""
    sk = db.query(Skill).options(joinedload(Skill.synonyms)).filter(Skill.id == skill_id).first()
    if not sk:
        raise HTTPException(status_code=404, detail=f"Skill {skill_id} not found.")

    changes: Dict[str, Any] = {}
    if req.canonical_name is not None:
        new_canon = req.canonical_name.strip()
        if not new_canon:
            raise HTTPException(status_code=422, detail="canonical_name cannot be blank.")
        dup = db.query(Skill).filter(func.lower(Skill.canonical_name) == new_canon.lower(), Skill.id != skill_id).first()
        if dup:
            raise HTTPException(status_code=409, detail=f"Skill '{new_canon}' already exists.")
        changes["canonical_name"] = new_canon
        sk.canonical_name = new_canon
    if req.category is not None:
        sk.category = req.category.strip()
        changes["category"] = sk.category
    if req.min_target_questions is not None:
        sk.min_target_questions = max(1, int(req.min_target_questions))
        changes["min_target_questions"] = sk.min_target_questions
    if req.is_active is not None:
        sk.is_active = bool(req.is_active)
        changes["is_active"] = sk.is_active

    _record_audit(
        db,
        current_admin,
        "SKILL_UPDATE",
        "skill",
        skill_id,
        changes,
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(sk)
    invalidate_runtime_config_cache()
    return {"status": "success", "skill": _serialize_skill_row(sk)}


@router.delete("/skills/{skill_id}")
def delete_admin_skill(
    skill_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Deletes a skill and its cascaded synonyms from MySQL."""
    sk = db.query(Skill).filter(Skill.id == skill_id).first()
    if not sk:
        raise HTTPException(status_code=404, detail=f"Skill {skill_id} not found.")

    canon = sk.canonical_name
    db.delete(sk)
    _record_audit(
        db,
        current_admin,
        "SKILL_DELETE",
        "skill",
        skill_id,
        {"canonical_name": canon},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_runtime_config_cache()
    return {"status": "success", "message": f"Skill '{canon}' deleted."}


@router.post("/skills/{skill_id}/synonyms", status_code=status.HTTP_201_CREATED)
def create_skill_synonym(
    skill_id: int,
    req: AdminSynonymCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Adds a synonym alias (e.g. HTML5 -> HTML) mapped to `skill_id`."""
    sk = db.query(Skill).filter(Skill.id == skill_id).first()
    if not sk:
        raise HTTPException(status_code=404, detail=f"Skill {skill_id} not found.")

    al = (req.alias or "").strip().lower()
    if not al:
        raise HTTPException(status_code=422, detail="Synonym alias is required.")

    dup = db.query(SkillSynonym).filter(SkillSynonym.alias == al).first()
    if dup:
        raise HTTPException(status_code=409, detail=f"Alias '{al}' already exists.")

    ss = SkillSynonym(skill_id=skill_id, alias=al)
    db.add(ss)
    db.flush()
    _record_audit(
        db,
        current_admin,
        "SKILL_SYNONYM_CREATE",
        "skill_synonym",
        ss.id,
        {"alias": al, "canonical_skill": sk.canonical_name, "skill_id": skill_id},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(ss)
    invalidate_runtime_config_cache()
    return {
        "status": "success",
        "synonym": {"id": ss.id, "skill_id": ss.skill_id, "alias": ss.alias, "canonical_name": sk.canonical_name},
    }


@router.put("/synonyms/{synonym_id}")
def update_skill_synonym(
    synonym_id: int,
    req: AdminSynonymUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Updates an existing synonym alias or reassigns its canonical skill."""
    ss = db.query(SkillSynonym).filter(SkillSynonym.id == synonym_id).first()
    if not ss:
        raise HTTPException(status_code=404, detail=f"Synonym {synonym_id} not found.")

    changes: Dict[str, Any] = {}
    if req.alias is not None:
        new_al = req.alias.strip().lower()
        if not new_al:
            raise HTTPException(status_code=422, detail="Alias cannot be empty.")
        dup = db.query(SkillSynonym).filter(SkillSynonym.alias == new_al, SkillSynonym.id != synonym_id).first()
        if dup:
            raise HTTPException(status_code=409, detail=f"Alias '{new_al}' already exists.")
        ss.alias = new_al
        changes["alias"] = new_al
    if req.skill_id is not None:
        sk = db.query(Skill).filter(Skill.id == req.skill_id).first()
        if not sk:
            raise HTTPException(status_code=404, detail=f"Target skill {req.skill_id} not found.")
        ss.skill_id = sk.id
        changes["skill_id"] = sk.id
        changes["canonical_skill"] = sk.canonical_name

    _record_audit(
        db,
        current_admin,
        "SKILL_SYNONYM_UPDATE",
        "skill_synonym",
        synonym_id,
        changes,
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(ss)
    invalidate_runtime_config_cache()
    return {"status": "success", "synonym": {"id": ss.id, "skill_id": ss.skill_id, "alias": ss.alias}}


@router.delete("/synonyms/{synonym_id}")
def delete_skill_synonym(
    synonym_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Removes a synonym alias from MySQL and refreshes parser/selector lookup caches."""
    ss = db.query(SkillSynonym).filter(SkillSynonym.id == synonym_id).first()
    if not ss:
        raise HTTPException(status_code=404, detail=f"Synonym {synonym_id} not found.")

    al = ss.alias
    db.delete(ss)
    _record_audit(
        db,
        current_admin,
        "SKILL_SYNONYM_DELETE",
        "skill_synonym",
        synonym_id,
        {"alias": al},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_runtime_config_cache()
    return {"status": "success", "message": f"Synonym '{al}' removed."}


@router.post("/roles", status_code=status.HTTP_201_CREATED)
def create_admin_role(
    req: AdminRoleCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Creates a canonical role & skill->role keyword mapping in MySQL."""
    canon_role = (req.canonical_role or "").strip()
    chip = (req.ui_chip_label or "").strip()
    if not canon_role or not chip:
        raise HTTPException(status_code=422, detail="canonical_role and ui_chip_label are required.")

    if db.query(Role).filter(or_(func.lower(Role.canonical_role) == canon_role.lower(), func.lower(Role.ui_chip_label) == chip.lower())).first():
        raise HTTPException(status_code=409, detail="Role name or UI chip label already exists.")

    ds_roles = [str(x).strip() for x in (req.dataset_roles or [canon_role]) if str(x).strip()]
    fb_roles = [str(x).strip() for x in (req.fallback_roles or ["Software Engineer"]) if str(x).strip()]
    kws = [str(x).strip() for x in (req.keywords or []) if str(x).strip()]

    r_obj = Role(
        canonical_role=canon_role,
        ui_chip_label=chip,
        dataset_roles_json=ds_roles,
        fallback_roles_json=fb_roles,
        keywords_json=kws,
        requires_both_buckets=bool(req.requires_both_buckets),
        question_count=0,
        is_active=bool(req.is_active),
    )
    db.add(r_obj)
    db.flush()
    _record_audit(
        db,
        current_admin,
        "ROLE_CREATE",
        "role",
        r_obj.id,
        {"canonical_role": canon_role, "keywords": kws},
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(r_obj)
    invalidate_runtime_config_cache()
    return {"status": "success", "role": _serialize_role_row(r_obj)}


@router.put("/roles/{role_id}")
def update_admin_role(
    role_id: int,
    req: AdminRoleMappingUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Updates role mapping (dataset pools, fallbacks, skill->role keywords) in MySQL."""
    r_obj = db.query(Role).filter(Role.id == role_id).first()
    if not r_obj:
        raise HTTPException(status_code=404, detail=f"Role {role_id} not found.")

    changes: Dict[str, Any] = {}
    if req.canonical_role is not None:
        nr = req.canonical_role.strip()
        if not nr:
            raise HTTPException(status_code=422, detail="canonical_role cannot be empty.")
        if db.query(Role).filter(func.lower(Role.canonical_role) == nr.lower(), Role.id != role_id).first():
            raise HTTPException(status_code=409, detail=f"Role '{nr}' already exists.")
        r_obj.canonical_role = nr
        changes["canonical_role"] = nr
    if req.ui_chip_label is not None:
        nc = req.ui_chip_label.strip()
        if not nc:
            raise HTTPException(status_code=422, detail="ui_chip_label cannot be empty.")
        if db.query(Role).filter(func.lower(Role.ui_chip_label) == nc.lower(), Role.id != role_id).first():
            raise HTTPException(status_code=409, detail=f"Chip label '{nc}' already exists.")
        r_obj.ui_chip_label = nc
        changes["ui_chip_label"] = nc
    if req.dataset_roles is not None:
        r_obj.dataset_roles_json = [str(x).strip() for x in req.dataset_roles if str(x).strip()]
        changes["dataset_roles"] = r_obj.dataset_roles_json
    if req.fallback_roles is not None:
        r_obj.fallback_roles_json = [str(x).strip() for x in req.fallback_roles if str(x).strip()]
        changes["fallback_roles"] = r_obj.fallback_roles_json
    if req.keywords is not None:
        r_obj.keywords_json = [str(x).strip() for x in req.keywords if str(x).strip()]
        changes["keywords"] = r_obj.keywords_json
    if req.requires_both_buckets is not None:
        r_obj.requires_both_buckets = bool(req.requires_both_buckets)
        changes["requires_both_buckets"] = r_obj.requires_both_buckets
    if req.is_active is not None:
        r_obj.is_active = bool(req.is_active)
        changes["is_active"] = r_obj.is_active

    _record_audit(
        db,
        current_admin,
        "ROLE_UPDATE",
        "role",
        role_id,
        changes,
        request.client.host if request.client else None,
    )
    db.commit()
    db.refresh(r_obj)
    invalidate_runtime_config_cache()
    return {"status": "success", "role": _serialize_role_row(r_obj)}


@router.delete("/roles/{role_id}")
def delete_admin_role(
    role_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Deletes a role mapping row from MySQL."""
    r_obj = db.query(Role).filter(Role.id == role_id).first()
    if not r_obj:
        raise HTTPException(status_code=404, detail=f"Role {role_id} not found.")

    rname = r_obj.canonical_role
    db.delete(r_obj)
    _record_audit(
        db,
        current_admin,
        "ROLE_DELETE",
        "role",
        role_id,
        {"canonical_role": rname},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_runtime_config_cache()
    return {"status": "success", "message": f"Role '{rname}' deleted."}


@router.post("/skills-roles/sync-from-yaml")
def reseed_skills_roles_from_yaml(
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Re-seeds MySQL skills, synonyms, and roles from config YAML seed files."""
    from database.sync_admin_mysql import sync_skills_and_synonyms, sync_roles
    sk_res = sync_skills_and_synonyms()
    rl_res = sync_roles()
    _record_audit(
        db,
        current_admin,
        "SKILLS_ROLES_SYNC_YAML",
        "config",
        "yaml_seed",
        {**sk_res, **rl_res},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_runtime_config_cache()
    return {"status": "success", **sk_res, **rl_res}


@router.get("/skills-roles/export-yaml")
def export_skills_roles_yaml(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Generates clean YAML export strings from live MySQL skills, synonyms & roles."""
    skills = db.query(Skill).options(joinedload(Skill.synonyms)).filter(Skill.is_active == True).order_by(Skill.canonical_name.asc()).all()
    roles = db.query(Role).filter(Role.is_active == True).order_by(Role.id.asc()).all()

    aliases_out: Dict[str, str] = {}
    for sk in skills:
        aliases_out[sk.canonical_name.lower()] = sk.canonical_name
        for ss in sk.synonyms:
            aliases_out[ss.alias.lower()] = sk.canonical_name

    roles_out: Dict[str, Any] = {}
    for r in roles:
        entry: Dict[str, Any] = {
            "chip_label": r.ui_chip_label,
            "dataset_roles": list(r.dataset_roles_json or []),
            "fallback_roles": list(r.fallback_roles_json or []),
            "keywords": list(r.keywords_json or []),
        }
        if getattr(r, "requires_both_buckets", False):
            entry["requires_both_buckets"] = True
        roles_out[r.canonical_role] = entry

    return {
        "status": "success",
        "skill_synonyms_yaml": yaml.safe_dump({"aliases": aliases_out}, sort_keys=False, allow_unicode=True),
        "role_mapping_yaml": yaml.safe_dump({"ui_roles": roles_out}, sort_keys=False, allow_unicode=True),
    }


# ==============================================================================
# ADMIN STEP 3D: SETTINGS (DIFFICULTY MIX & HEURISTIC SCORING WEIGHTS IN MYSQL)
# ==============================================================================

def _ensure_settings_rows(db: Session) -> Tuple[SystemSetting, SystemSetting]:
    diff_row = db.query(SystemSetting).filter(SystemSetting.setting_key == "difficulty_mix_config").first()
    wt_row = db.query(SystemSetting).filter(SystemSetting.setting_key == "scoring_weights_config").first()
    if diff_row is None or wt_row is None:
        from database.sync_admin_mysql import sync_system_settings
        sync_system_settings(overwrite=False)
        db.expire_all()
        diff_row = db.query(SystemSetting).filter(SystemSetting.setting_key == "difficulty_mix_config").first()
        wt_row = db.query(SystemSetting).filter(SystemSetting.setting_key == "scoring_weights_config").first()
    return diff_row, wt_row


def _validate_difficulty_mix_pct(diff_mix: Dict[str, Dict[str, Dict[str, float]]]) -> Dict[str, Dict[str, Dict[str, float]]]:
    if not isinstance(diff_mix, dict) or not diff_mix:
        raise HTTPException(status_code=422, detail="difficulty_mix must be a non-empty object.")
    cleaned: Dict[str, Dict[str, Dict[str, float]]] = {}
    for exp_lvl, levels in diff_mix.items():
        if not isinstance(levels, dict) or not levels:
            raise HTTPException(status_code=422, detail=f"Experience level '{exp_lvl}' must contain difficulty mix rows.")
        cleaned[exp_lvl] = {}
        for diff_lvl, cell in levels.items():
            if not isinstance(cell, dict):
                raise HTTPException(status_code=422, detail=f"Mix row '{exp_lvl}.{diff_lvl}' must be an object.")
            row_vals: Dict[str, float] = {}
            for tier in ("easy", "medium", "hard"):
                if tier not in cell:
                    raise HTTPException(status_code=422, detail=f"Mix row '{exp_lvl}.{diff_lvl}' is missing '{tier}'.")
                val = float(cell[tier])
                if val < 0.0 or val > 100.0:
                    raise HTTPException(status_code=422, detail=f"Mix value '{exp_lvl}.{diff_lvl}.{tier}' must be between 0 and 100.")
                row_vals[tier] = round(val, 2)
            row_sum = row_vals["easy"] + row_vals["medium"] + row_vals["hard"]
            if abs(row_sum - 100.0) > 1e-3:
                raise HTTPException(
                    status_code=422,
                    detail=f"Difficulty mix row '{exp_lvl}.{diff_lvl}' must sum to 100 (got {row_sum:.2f}).",
                )
            cleaned[exp_lvl][diff_lvl] = row_vals
    return cleaned


def _validate_weight_group(weights: Dict[str, float], required_keys: Tuple[str, ...], group_name: str) -> Dict[str, float]:
    if not isinstance(weights, dict):
        raise HTTPException(status_code=422, detail=f"{group_name} must be an object.")
    cleaned: Dict[str, float] = {}
    for k in required_keys:
        if k not in weights:
            raise HTTPException(status_code=422, detail=f"{group_name} is missing '{k}'.")
        v = float(weights[k])
        if v < 0.0 or v > 1.0:
            raise HTTPException(status_code=422, detail=f"{group_name}.{k} must be between 0 and 1.")
        cleaned[k] = round(v, 4)
    total = sum(cleaned.values())
    if abs(total - 1.0) > 1e-3:
        raise HTTPException(
            status_code=422,
            detail=f"{group_name} must sum to 1.0 (got {total:.4f}).",
        )
    return cleaned


@router.get("/settings")
def get_admin_settings(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Reads difficulty mix table (0-100%) and heuristic scoring weights directly from MySQL."""
    diff_row, wt_row = _ensure_settings_rows(db)
    diff_val = dict(diff_row.setting_value_json or {}) if diff_row else {}
    wt_val = dict(wt_row.setting_value_json or {}) if wt_row else {}
    hs = dict(wt_val.get("heuristic_scoring") or {})
    return {
        "status": "success",
        "source": "mysql",
        "difficulty_mix": diff_val.get("difficulty_mix") or {},
        "interview_type_ratios": diff_val.get("interview_type_ratios") or {},
        "mmr": diff_val.get("mmr") or {},
        "sampling": diff_val.get("sampling") or {},
        "adaptive_difficulty": diff_val.get("adaptive_difficulty") or {},
        "technical_weights": hs.get("technical_weights") or {},
        "behavioral_weights": hs.get("behavioral_weights") or {},
        "non_answer_thresholds": hs.get("non_answer_thresholds") or {},
        "length_bounds": hs.get("length_bounds") or {},
        "updated_at": {
            "difficulty_mix": diff_row.updated_at.isoformat() if diff_row and diff_row.updated_at else None,
            "scoring_weights": wt_row.updated_at.isoformat() if wt_row and wt_row.updated_at else None,
        },
    }


@router.put("/settings")
def update_admin_settings(
    req: AdminSettingsUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Validates and updates difficulty-mix rows (sum=100) and scoring weights (sum=1.0) in MySQL."""
    diff_row, wt_row = _ensure_settings_rows(db)
    diff_payload = json.loads(json.dumps(diff_row.setting_value_json or {}))
    wt_payload = json.loads(json.dumps(wt_row.setting_value_json or {}))
    hs = dict(wt_payload.get("heuristic_scoring") or {})
    changed_sections: List[str] = []

    if req.difficulty_mix is not None:
        diff_payload["difficulty_mix"] = _validate_difficulty_mix_pct(req.difficulty_mix)
        changed_sections.append("difficulty_mix")
    if req.interview_type_ratios is not None:
        diff_payload["interview_type_ratios"] = req.interview_type_ratios
        changed_sections.append("interview_type_ratios")
    if req.mmr is not None:
        diff_payload["mmr"] = req.mmr
        changed_sections.append("mmr")
    if req.sampling is not None:
        diff_payload["sampling"] = req.sampling
        changed_sections.append("sampling")
    if req.adaptive_difficulty is not None:
        diff_payload["adaptive_difficulty"] = req.adaptive_difficulty
        changed_sections.append("adaptive_difficulty")

    if req.technical_weights is not None:
        hs["technical_weights"] = _validate_weight_group(
            req.technical_weights,
            ("tfidf_similarity", "keyword_coverage", "length_completeness"),
            "technical_weights",
        )
        changed_sections.append("technical_weights")
    if req.behavioral_weights is not None:
        hs["behavioral_weights"] = _validate_weight_group(
            req.behavioral_weights,
            ("tfidf_similarity", "keyword_coverage", "length_completeness", "star_structure"),
            "behavioral_weights",
        )
        changed_sections.append("behavioral_weights")
    if req.non_answer_thresholds is not None:
        hs["non_answer_thresholds"] = req.non_answer_thresholds
        changed_sections.append("non_answer_thresholds")
    if req.length_bounds is not None:
        hs["length_bounds"] = req.length_bounds
        changed_sections.append("length_bounds")

    wt_payload["heuristic_scoring"] = hs

    diff_row.setting_value_json = diff_payload
    diff_row.updated_by = current_admin.id
    wt_row.setting_value_json = wt_payload
    wt_row.updated_by = current_admin.id

    _record_audit(
        db,
        current_admin,
        "SETTINGS_UPDATE",
        "system_setting",
        "difficulty_mix_config|scoring_weights_config",
        {"changed_sections": changed_sections},
        request.client.host if request.client else None,
    )
    db.commit()
    invalidate_runtime_config_cache()

    return {
        "status": "success",
        "changed_sections": changed_sections,
        "difficulty_mix": diff_payload.get("difficulty_mix") or {},
        "technical_weights": hs.get("technical_weights") or {},
        "behavioral_weights": hs.get("behavioral_weights") or {},
    }


@router.get("/settings/export-yaml")
def export_settings_yaml(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Exports live MySQL settings as YAML strings for backup/version control."""
    diff_row, wt_row = _ensure_settings_rows(db)
    diff_val = json.loads(json.dumps(diff_row.setting_value_json or {}))
    raw_mix = diff_val.get("difficulty_mix") or {}
    frac_mix = {
        exp_k: {
            diff_k: {t: round(float(v) / 100.0, 4) for t, v in (cell or {}).items()}
            for diff_k, cell in (lvls or {}).items()
        }
        for exp_k, lvls in raw_mix.items()
    }
    diff_val["difficulty_mix"] = frac_mix
    return {
        "status": "success",
        "difficulty_mix_yaml": yaml.safe_dump(diff_val, sort_keys=False, allow_unicode=True),
        "scoring_weights_yaml": yaml.safe_dump(wt_row.setting_value_json or {}, sort_keys=False, allow_unicode=True),
    }


# ==============================================================================
# ADMIN STEP 3D: READ-ONLY AUDIT LOG WITH FILTERS
# ==============================================================================

@router.get("/audit-logs")
def get_admin_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    admin: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entity: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user),
):
    """Read-only server-paginated Audit Log with filters (admin, action, entity, date range)."""
    query = db.query(AuditLog)

    if admin and admin.strip() and admin.strip().lower() != "all":
        adm_s = admin.strip()
        if adm_s.isdigit():
            query = query.filter(
                or_(AuditLog.admin_user_id == int(adm_s), AuditLog.admin_email.ilike(f"%{adm_s}%"))
            )
        else:
            query = query.filter(AuditLog.admin_email.ilike(f"%{adm_s}%"))

    if action and action.strip() and action.strip().lower() != "all":
        query = query.filter(AuditLog.action.ilike(f"%{action.strip()}%"))

    if entity and entity.strip() and entity.strip().lower() != "all":
        query = query.filter(AuditLog.target_type == entity.strip())

    if start_date and start_date.strip():
        try:
            sd = datetime.strptime(start_date.strip(), "%Y-%m-%d")
            query = query.filter(AuditLog.created_at >= sd)
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid start_date; expected YYYY-MM-DD.")

    if end_date and end_date.strip():
        try:
            ed = datetime.strptime(end_date.strip(), "%Y-%m-%d") + timedelta(days=1) - timedelta(microseconds=1)
            query = query.filter(AuditLog.created_at <= ed)
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid end_date; expected YYYY-MM-DD.")

    total_count = query.count()
    rows = (
        query.order_by(AuditLog.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    avail_actions = [r[0] for r in db.query(AuditLog.action).distinct().order_by(AuditLog.action.asc()).all() if r[0]]
    avail_entities = [r[0] for r in db.query(AuditLog.target_type).distinct().order_by(AuditLog.target_type.asc()).all() if r[0]]
    avail_admins = [r[0] for r in db.query(AuditLog.admin_email).distinct().order_by(AuditLog.admin_email.asc()).all() if r[0]]

    return {
        "status": "success",
        "items": [
            {
                "id": r.id,
                "admin_user_id": r.admin_user_id,
                "admin_email": r.admin_email,
                "action": r.action,
                "entity": r.target_type,
                "target_id": r.target_id,
                "details": r.details_json or {},
                "ip_address": r.ip_address,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "available_actions": avail_actions,
        "available_entities": avail_entities,
        "available_admins": avail_admins,
    }

