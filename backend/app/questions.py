"""
================================================================================
DATABASE-ONLY INTERVIEW QUESTION ENGINE
================================================================================

Strict Rules:
- Every question served to a candidate MUST originate from the de-duplicated
  `questions` database table (`is_active == 1`, valid `question_id`).
- Never generates, rephrases, synthesizes, or pads with fake questions.
- Classical ML selection only (`ml.ml_pipeline.question_selector`).
"""

import re
import logging
from typing import List, Dict, Any, Optional, Set
from backend.app.database import SessionLocal
import backend.app.models as models
from ml.ml_pipeline.text_utils import extract_keywords_classical

logger = logging.getLogger(__name__)


class QuestionDeck(list):
    """
    Subclass of list holding question dictionaries, enriched with matched_skills,
    unmatched_skills, relaxation_notice, and notice metadata.
    """

    def __init__(
        self,
        questions: Optional[List[Dict[str, Any]]] = None,
        matched_skills: Optional[List[str]] = None,
        unmatched_skills: Optional[List[str]] = None,
        notice: Optional[str] = None,
        relaxation_notice: Optional[str] = None,
    ):
        super().__init__(questions or [])
        self.matched_skills = matched_skills or []
        self.unmatched_skills = unmatched_skills or []
        self.notice = notice
        self.relaxation_notice = relaxation_notice
        self.selection_meta: Dict[str, Any] = {}


def normalize_question_tokens(text: str) -> Set[str]:
    """Extract normalized word tokens for duplicate detection."""
    words = re.findall(r"\b[a-zA-Z]{3,}\b", (text or "").lower())
    stop = {"what", "how", "why", "difference", "between", "explain", "describe", "in", "the", "and", "your", "does"}
    return {w for w in words if w not in stop}


def is_duplicate_question(new_q_text: str, existing_questions: List[Any]) -> bool:
    """Checks if a candidate question duplicates or closely overlaps existing items."""
    new_tokens = normalize_question_tokens(new_q_text)
    if not new_tokens:
        return False
    for eq in existing_questions:
        eq_text = eq.get("question", "") if isinstance(eq, dict) else str(eq)
        eq_tokens = normalize_question_tokens(eq_text)
        if not eq_tokens:
            continue
        intersection = len(new_tokens & eq_tokens)
        min_len = min(len(new_tokens), len(eq_tokens))
        if min_len > 0 and (intersection / min_len) >= 0.70:
            return True
    return False


def record_question_history(
    db: Any,
    user_id: Optional[int],
    question_ids: List[int],
    session_id: str,
) -> None:
    """Persists served questions into `user_question_history` and increments `exposure_count`."""
    if db is None or not question_ids or not session_id:
        return
    try:
        for qid in question_ids:
            db.add(models.UserQuestionHistory(
                user_id=user_id,
                question_id=qid,
                session_id=session_id,
            ))
            q_obj = db.query(models.Question).filter(models.Question.id == qid).first()
            if q_obj is not None:
                q_obj.exposure_count = int(getattr(q_obj, "exposure_count", 0) or 0) + 1
        db.commit()
    except Exception as e:
        db.rollback()
        logger.debug("Could not persist user_question_history: %s", e)


def _format_question_deck_item(
    q: models.Question,
    matched_skills: List[str],
    default_role: Optional[str] = None,
    default_diff: Optional[str] = None,
) -> Dict[str, Any]:
    concepts = extract_keywords_classical(q.reference_answer or "", max_keywords=8)
    return {
        "id": q.id,
        "question": q.question_text,
        "question_text": q.question_text,
        "source_id": q.source_id,
        "category": q.category or "Academic Technical",
        "interview_type": getattr(q, "interview_type", None) or ("behavioral" if "behavioral" in (q.category or "").lower() else "technical"),
        "difficulty": q.difficulty or default_diff or "Medium",
        "is_weak_label": bool(getattr(q, "is_weak_label", True)),
        "exposure_count": int(getattr(q, "exposure_count", 0) or 0),
        "role": q.role or default_role or "Software Engineer",
        "skill": q.skill or (matched_skills[0] if matched_skills else None),
        "skills": getattr(q, "skills", None) or q.skill,
        "split": getattr(q, "split", None),
        "source_dataset": q.source_dataset,
        "reference_answer": q.reference_answer,
        "evaluation_spec": {
            "expected_answer": q.reference_answer,
            "required_concepts": concepts[:5] if concepts else [],
            "optional_concepts": concepts[5:8] if len(concepts) > 5 else [],
        },
    }


def _load_user_history(db: Any, user_id: Optional[int]) -> tuple:
    history_map: Dict[int, Any] = {}
    recent_texts: Set[str] = set()
    if not user_id or db is None:
        return history_map, recent_texts
    try:
        hist_rows = db.query(models.UserQuestionHistory).filter(
            models.UserQuestionHistory.user_id == user_id
        ).all()
        for h in hist_rows:
            prev = history_map.get(h.question_id)
            if prev is None or (h.asked_at and h.asked_at > prev):
                history_map[h.question_id] = h.asked_at

        recent_interview_ids = [
            r[0] for r in db.query(models.Interview.id)
            .filter(models.Interview.user_id == user_id)
            .order_by(models.Interview.created_at.desc())
            .limit(5)
            .all()
        ]
        if recent_interview_ids:
            recent_texts = {
                q[0] for q in db.query(models.QuestionResult.question)
                .filter(models.QuestionResult.interview_id.in_(recent_interview_ids))
                .all()
                if q[0]
            }
    except Exception as e:
        logger.debug("History query notice: %s", e)
    return history_map, recent_texts


def generate_personalized_questions(
    profile_data: Optional[Dict[str, Any]] = None,
    num_questions: int = 5,
    difficulty: Optional[str] = None,
    role: Optional[str] = None,
    experience_level: Optional[str] = None,
    interview_type: Optional[str] = None,
    db: Optional[Any] = None,
    user_id: Optional[int] = None,
    session_id: Optional[str] = None,
    record_history: bool = False,
    exclude_ids: Optional[Set[int]] = None,
    mode: Optional[str] = None,
) -> QuestionDeck:
    """
    Selects questions strictly from active database dataset rows using the
    classical ML Question Selection Engine. Never generates or pads questions.
    """
    if not profile_data:
        profile_data = {}

    target_role = role or profile_data.get("target_role") or "Software Engineer"
    target_diff = difficulty or profile_data.get("interview_difficulty") or "Medium"
    target_type = interview_type or profile_data.get("interview_type") or "Mixed"
    target_exp = experience_level or profile_data.get("experience_level") or profile_data.get("experience_type") or "Mid Level"

    close_db = False
    if db is None:
        db = SessionLocal()
        close_db = True

    try:
        from ml.ml_pipeline.question_selector import select_interview_questions

        active_candidates = db.query(models.Question).filter(models.Question.is_active == 1).all()
        if not active_candidates:
            return QuestionDeck([], [], [], notice="No active questions found in database.")

        history_map, recent_texts = _load_user_history(db, user_id)

        sel = select_interview_questions(
            all_active_questions=active_candidates,
            role=target_role,
            skills=profile_data.get("skills"),
            profile_data=profile_data,
            experience_level=target_exp,
            interview_type=target_type,
            difficulty=target_diff,
            count=num_questions,
            user_history_last_asked=history_map,
            recent_question_texts=recent_texts,
            session_seed=session_id,
            exclude_ids=exclude_ids,
            mode=mode,
        )

        selected_objs = sel["questions"]
        if record_history and selected_objs and session_id:
            record_question_history(db, user_id, [q.id for q in selected_objs], session_id)

        result_deck = [
            _format_question_deck_item(q, sel["matched_skills"], default_role=target_role, default_diff=target_diff)
            for q in selected_objs
        ]
        relaxation_notice = sel.get("relaxation_notice")
        notice = relaxation_notice

        deck = QuestionDeck(
            result_deck,
            matched_skills=sel["matched_skills"],
            unmatched_skills=sel["unmatched_skills"],
            notice=notice,
            relaxation_notice=relaxation_notice,
        )
        deck.selection_meta = {
            "difficulty_mix_target": sel["difficulty_mix_target"],
            "type_mix_target": sel["type_mix_target"],
            "config_used": sel.get("config_used", {}),
            "exhausted_fallback_used": sel.get("exhausted_fallback_used", False),
            "relaxation_notice": relaxation_notice,
        }
        return deck
    finally:
        if close_db:
            db.close()


def get_academic_questions_from_db(
    db: Optional[Any] = None,
    count: int = 5,
    role: Optional[str] = None,
    difficulty: Optional[str] = None,
    interview_type: Optional[str] = None,
    skills: Optional[Any] = None,
    profile_data: Optional[Dict[str, Any]] = None,
    user_id: Optional[int] = None,
) -> QuestionDeck:
    prof = dict(profile_data or {})
    if skills is not None:
        prof["skills"] = skills
    return generate_personalized_questions(
        profile_data=prof,
        num_questions=count,
        difficulty=difficulty,
        role=role,
        interview_type=interview_type or "Technical",
        db=db,
        user_id=user_id,
    )


def get_interview_questions(db: Optional[Any] = None) -> List[Dict[str, Any]]:
    """Returns verified active dataset questions from database."""
    return get_academic_questions_from_db(db=db, count=5)
