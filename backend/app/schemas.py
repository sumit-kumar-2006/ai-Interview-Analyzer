import math
from datetime import datetime
from typing import List, Optional, Any, Dict, Union
from pydantic import BaseModel, field_validator, ConfigDict, EmailStr

def sanitize_float(v: Optional[float]) -> Optional[float]:
    if v is None:
        return None
    if isinstance(v, (float, int)):
        if math.isnan(v) or math.isinf(v):
            return None
        return float(v)
    return None

# ==============================
# AUTH SCHEMAS
# ==============================

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    is_admin: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# ==============================
# PROFILE SCHEMAS
# ==============================

class UserProfileBase(BaseModel):
    name: Optional[str] = None
    education: Optional[str] = None
    college: Optional[str] = None
    experience_type: Optional[str] = "Fresher"
    years_of_experience: Optional[float] = 0.0
    target_role: Optional[str] = "Software Engineer"
    skills: Optional[str] = None
    programming_languages: Optional[str] = None
    projects: Optional[str] = None
    resume_text: Optional[str] = None
    resume_filename: Optional[str] = None
    parsed_resume: Optional[Dict[str, Any]] = None
    job_description: Optional[str] = None
    interview_difficulty: Optional[str] = "Intermediate"
    avatar_url: Optional[str] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Candidate name cannot be empty")
        return v.strip() if v else None

    @field_validator("years_of_experience")
    @classmethod
    def validate_years(cls, v: Any) -> Optional[float]:
        val = sanitize_float(v)
        if val is not None:
            if val < 0.0 or val > 50.0:
                raise ValueError("Years of experience must be between 0.0 and 50.0")
            return round(val, 1)
        return 0.0

    @field_validator("skills", "programming_languages", mode="before")
    @classmethod
    def clean_skills(cls, v: Any) -> Optional[str]:
        if isinstance(v, list):
            return ", ".join(str(s).strip() for s in v if s)
        return str(v).strip() if v is not None else None

    @field_validator("interview_difficulty")
    @classmethod
    def validate_difficulty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            norm = v.capitalize()
            if norm not in ["Beginner", "Intermediate", "Advanced"]:
                raise ValueError("Interview difficulty must be 'Beginner', 'Intermediate', or 'Advanced'")
            return norm
        return "Intermediate"

class UserProfileCreate(UserProfileBase):
    pass

class UserProfileUpdate(UserProfileBase):
    pass

class UserProfileResponse(UserProfileBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ResumeUploadResponse(BaseModel):
    status: str
    message: str
    filename: str
    char_count: int
    word_count: int
    profile_summary: str
    parsed_resume: Dict[str, Any]
    profile: UserProfileResponse


# ==============================
# INTERVIEW SCHEMAS
# ==============================

class QuestionResultBase(BaseModel):
    question_number: int
    question: str
    reference_answer: Optional[str] = None
    transcript: Optional[str] = None
    final_score: Optional[float] = None
    semantic_similarity: Optional[float] = None
    relevance_score: Optional[float] = None
    concept_coverage: Optional[float] = None
    completeness: Optional[float] = None
    communication_score: Optional[float] = None
    ai_feedback: Optional[str] = None
    strengths: Optional[List[Any]] = None
    areas_for_improvement: Optional[List[Any]] = None
    speech_analysis: Optional[Dict[str, Any]] = None
    visual_analysis: Optional[Dict[str, Any]] = None
    evaluation_spec: Optional[Dict[str, Any]] = None
    correct_concepts: Optional[List[Any]] = None
    missing_concepts: Optional[List[Any]] = None
    incorrect_claims: Optional[List[Any]] = None
    rubric_scores: Optional[Dict[str, Any]] = None
    attempt_count: Optional[int] = 1

    @field_validator(
        "final_score",
        "semantic_similarity",
        "relevance_score",
        "concept_coverage",
        "completeness",
        "communication_score",
        mode="before"
    )
    @classmethod
    def clean_floats(cls, v: Any) -> Optional[float]:
        return sanitize_float(v)

class QuestionResultCreate(QuestionResultBase):
    pass

class QuestionResultResponse(QuestionResultBase):
    id: int
    interview_id: int

    model_config = ConfigDict(from_attributes=True)

class InterviewBase(BaseModel):
    duration_seconds: Optional[float] = None
    overall_score: Optional[float] = None
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    interview_type: Optional[str] = None
    difficulty: Optional[str] = None
    questions_answered: int = 0
    questions_skipped: int = 0
    completed_at: Optional[datetime] = None
    resume_filename: Optional[str] = None
    parsed_resume: Optional[Dict[str, Any]] = None

    @field_validator("duration_seconds", "overall_score", "technical_score", "communication_score", mode="before")
    @classmethod
    def clean_floats(cls, v: Any) -> Optional[float]:
        return sanitize_float(v)

class InterviewCreate(InterviewBase):
    question_results: List[QuestionResultCreate] = []

class InterviewResponse(InterviewBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime
    question_results: List[QuestionResultResponse] = []

    model_config = ConfigDict(from_attributes=True)


# ==============================
# QUESTION BANK SCHEMAS
# ==============================

class QuestionPublic(BaseModel):
    """Public-facing question schema. Strictly omits reference_answer for candidate integrity."""
    id: int
    source_id: str
    question_text: str
    skill: Optional[str] = None
    role: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

class QuestionInternal(QuestionPublic):
    """Backend-only question schema. Includes reference_answer and source provenance."""
    reference_answer: str
    source_dataset: str
    source_version: str
    is_active: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# ==============================
# ADMIN SCHEMAS
# ==============================

class AdminStatsResponse(BaseModel):
    total_users: int
    total_interviews: int
    avg_system_score: float
    total_practice_hours: float
    active_questions_count: int

class AdminUserItem(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    is_admin: bool
    is_active: bool = True
    deleted_at: Optional[datetime] = None
    created_at: datetime
    interview_count: int
    avg_score: float
    target_role: Optional[str] = None

class AdminUsersListResponse(BaseModel):
    users: List[AdminUserItem]
    total_count: int
    page: int
    page_size: int

class AdminUserStatusRequest(BaseModel):
    is_active: bool

class AdminInterviewItem(BaseModel):
    id: int
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    interview_type: Optional[str] = None
    difficulty: Optional[str] = None
    status: str = "completed"
    created_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    overall_score: Optional[float] = None
    technical_score: Optional[float] = None
    communication_score: Optional[float] = None
    questions_answered: int
    questions_skipped: int


class MLRetrainRequest(BaseModel):
    min_difficulty_accuracy: Optional[float] = 0.70
    min_difficulty_f1: Optional[float] = 0.68
    min_category_accuracy: Optional[float] = 0.85
    min_category_f1: Optional[float] = 0.75

class AdminInterviewsListResponse(BaseModel):
    interviews: List[AdminInterviewItem]
    total_count: int
    page: int
    page_size: int

class AdminRoleUpdateRequest(BaseModel):
    is_admin: bool

class AdminQuestionCreate(BaseModel):
    question_text: str
    reference_answer: Optional[str] = None
    ideal_answer: Optional[str] = None
    category: Optional[str] = "Technical"
    role: Optional[str] = "Software Engineer"
    target_role: Optional[str] = None
    difficulty: Optional[str] = "Medium"
    skill: Optional[str] = None
    keywords: Optional[str] = None
    label_source: Optional[str] = None
    is_active: Optional[Union[int, bool]] = 1

class AdminQuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    reference_answer: Optional[str] = None
    ideal_answer: Optional[str] = None
    category: Optional[str] = None
    role: Optional[str] = None
    target_role: Optional[str] = None
    difficulty: Optional[str] = None
    skill: Optional[str] = None
    keywords: Optional[str] = None
    label_source: Optional[str] = None
    is_active: Optional[Union[int, bool]] = None

class AdminQuestionItem(BaseModel):
    id: int
    source_id: str
    question_text: str
    reference_answer: str
    skill: Optional[str] = None
    skills: Optional[str] = None
    role: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    label_source: Optional[str] = None
    exposure_count: int = 0
    times_asked: int = 0
    avg_score: Optional[float] = None
    is_active: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AdminQuestionsListResponse(BaseModel):
    questions: List[AdminQuestionItem]
    total_count: int
    page: int
    page_size: int


class AdminSkillCreate(BaseModel):
    canonical_name: str
    category: Optional[str] = "resume_core"
    min_target_questions: int = 20
    is_active: bool = True
    aliases: List[str] = []


class AdminSkillUpdate(BaseModel):
    canonical_name: Optional[str] = None
    category: Optional[str] = None
    min_target_questions: Optional[int] = None
    is_active: Optional[bool] = None


class AdminSynonymCreate(BaseModel):
    alias: str


class AdminSynonymUpdate(BaseModel):
    alias: Optional[str] = None
    skill_id: Optional[int] = None


class AdminRoleCreate(BaseModel):
    canonical_role: str
    ui_chip_label: str
    dataset_roles: List[str] = []
    fallback_roles: List[str] = ["Software Engineer"]
    keywords: List[str] = []
    requires_both_buckets: bool = False
    is_active: bool = True


class AdminRoleMappingUpdate(BaseModel):
    canonical_role: Optional[str] = None
    ui_chip_label: Optional[str] = None
    dataset_roles: Optional[List[str]] = None
    fallback_roles: Optional[List[str]] = None
    keywords: Optional[List[str]] = None
    requires_both_buckets: Optional[bool] = None
    is_active: Optional[bool] = None


class AdminSettingsUpdateRequest(BaseModel):
    difficulty_mix: Optional[Dict[str, Dict[str, Dict[str, float]]]] = None
    interview_type_ratios: Optional[Dict[str, Dict[str, Any]]] = None
    mmr: Optional[Dict[str, float]] = None
    sampling: Optional[Dict[str, float]] = None
    adaptive_difficulty: Optional[Dict[str, Any]] = None
    technical_weights: Optional[Dict[str, float]] = None
    behavioral_weights: Optional[Dict[str, float]] = None
    non_answer_thresholds: Optional[Dict[str, float]] = None
    length_bounds: Optional[Dict[str, float]] = None


