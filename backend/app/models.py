from datetime import datetime
from sqlalchemy import Column, Integer, Float, Text, String, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from backend.app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_admin = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    deleted_at = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    interviews = relationship(
        "Interview",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="Interview.created_at.desc()"
    )

    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )
    name = Column(String(255), nullable=True)
    education = Column(String(255), nullable=True)
    college = Column(String(255), nullable=True)
    experience_type = Column(String(100), default="Fresher", nullable=True)
    years_of_experience = Column(Float, default=0.0, nullable=True)
    target_role = Column(String(255), default="Software Engineer", nullable=True)
    skills = Column(Text, nullable=True)
    programming_languages = Column(Text, nullable=True)
    projects = Column(Text, nullable=True)
    resume_text = Column(Text, nullable=True)
    resume_filename = Column(String(255), nullable=True)
    parsed_resume = Column(JSON, nullable=True)
    job_description = Column(Text, nullable=True)
    interview_difficulty = Column(String(50), default="Intermediate", nullable=True)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="profile")


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    resume_filename = Column(String(255), nullable=True)
    parsed_resume = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)
    questions_answered = Column(Integer, default=0, nullable=False)
    questions_skipped = Column(Integer, default=0, nullable=False)

    target_role = Column(String(255), nullable=True)
    experience_level = Column(String(100), nullable=True)
    interview_type = Column(String(50), nullable=True, index=True)
    difficulty = Column(String(50), nullable=True, index=True)
    technical_score = Column(Float, nullable=True)
    communication_score = Column(Float, nullable=True)

    user = relationship("User", back_populates="interviews")

    question_results = relationship(
        "QuestionResult",
        back_populates="interview",
        cascade="all, delete-orphan",
        order_by="QuestionResult.question_number"
    )

class QuestionResult(Base):
    __tablename__ = "question_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    interview_id = Column(
        Integer,
        ForeignKey("interviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    question_number = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    reference_answer = Column(Text, nullable=True)
    transcript = Column(Text, nullable=True)
    final_score = Column(Float, nullable=True)
    semantic_similarity = Column(Float, nullable=True)
    relevance_score = Column(Float, nullable=True)
    concept_coverage = Column(Float, nullable=True)
    completeness = Column(Float, nullable=True)
    communication_score = Column(Float, nullable=True)
    ai_feedback = Column(Text, nullable=True)
    
    # MySQL JSON columns
    strengths = Column(JSON, nullable=True)
    areas_for_improvement = Column(JSON, nullable=True)
    speech_analysis = Column(JSON, nullable=True)
    visual_analysis = Column(JSON, nullable=True)
    evaluation_spec = Column(JSON, nullable=True)
    correct_concepts = Column(JSON, nullable=True)
    missing_concepts = Column(JSON, nullable=True)
    incorrect_claims = Column(JSON, nullable=True)
    rubric_scores = Column(JSON, nullable=True)
    attempt_count = Column(Integer, default=1, nullable=True)

    interview = relationship("Interview", back_populates="question_results")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    source_id = Column(String(64), unique=True, index=True, nullable=False)
    question_text = Column(Text, nullable=False)
    reference_answer = Column(Text, nullable=False)
    skill = Column(String(100), nullable=True, index=True)
    skills = Column(Text, nullable=True)
    role = Column(String(100), nullable=True, index=True)
    difficulty = Column(String(50), nullable=True, index=True)
    category = Column(String(100), nullable=True, index=True)
    interview_type = Column(String(50), default="technical", nullable=True, index=True)
    is_weak_label = Column(Boolean, default=True, nullable=False)
    difficulty_source = Column(String(64), default="weak_heuristic", nullable=True)
    label_source = Column(String(64), default="weak_rule", nullable=True, index=True)
    exposure_count = Column(Integer, default=0, nullable=False, index=True)
    source_dataset = Column(String(100), nullable=False)
    source_version = Column(String(50), default="1.0", nullable=False)
    split = Column(String(20), nullable=True, index=True)
    is_active = Column(Integer, default=1, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class UserQuestionHistory(Base):
    __tablename__ = "user_question_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    asked_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    score = Column(Float, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    admin_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    admin_email = Column(String(255), nullable=False, index=True)
    action = Column(String(100), nullable=False, index=True)
    target_type = Column(String(64), nullable=False, index=True)
    target_id = Column(String(64), nullable=True)
    details_json = Column(JSON, nullable=True)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class DatasetImport(Base):
    __tablename__ = "dataset_imports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    import_key = Column(String(128), unique=True, index=True, nullable=False)
    dataset_name = Column(String(150), nullable=False, index=True)
    source_type = Column(String(50), nullable=False, index=True)
    source_path = Column(String(500), nullable=True)
    source_license = Column(String(120), nullable=True)
    rows_read = Column(Integer, default=0, nullable=False)
    rows_imported = Column(Integer, default=0, nullable=False)
    rows_updated = Column(Integer, default=0, nullable=False)
    rows_skipped = Column(Integer, default=0, nullable=False)
    dedup_threshold = Column(Float, nullable=True)
    status = Column(String(32), default="completed", nullable=False, index=True)
    summary_json = Column(JSON, nullable=True)
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class MLModel(Base):
    __tablename__ = "ml_models"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    model_key = Column(String(128), unique=True, index=True, nullable=False)
    task_name = Column(String(64), nullable=False, index=True)
    model_name = Column(String(128), nullable=False)
    model_family = Column(String(128), default="classical_sklearn", nullable=False)
    vectorizer_spec = Column(String(255), nullable=False)
    artifact_path = Column(String(255), nullable=False)
    version = Column(String(32), default="v1", nullable=False)
    previous_version = Column(String(32), nullable=True)
    previous_artifact_path = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_weak_label = Column(Boolean, default=True, nullable=False)
    n_train = Column(Integer, default=0, nullable=False)
    n_val = Column(Integer, default=0, nullable=False)
    n_test = Column(Integer, default=0, nullable=False)
    test_accuracy = Column(Float, nullable=True)
    test_f1_macro = Column(Float, nullable=True)
    baseline_accuracy = Column(Float, nullable=True)
    baseline_f1_macro = Column(Float, nullable=True)
    lift_accuracy = Column(Float, nullable=True)
    lift_f1_macro = Column(Float, nullable=True)
    confusion_matrix_json = Column(JSON, nullable=True)
    gold_eval_json = Column(JSON, nullable=True)
    disclosure_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class MLTrainingRun(Base):
    __tablename__ = "ml_training_runs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    run_key = Column(String(128), unique=True, index=True, nullable=False)
    job_id = Column(String(64), nullable=True, index=True)
    ml_model_id = Column(Integer, ForeignKey("ml_models.id", ondelete="SET NULL"), nullable=True, index=True)
    task_name = Column(String(64), nullable=False, index=True)
    model_name = Column(String(128), nullable=False, index=True)
    status = Column(String(32), default="completed", nullable=False, index=True)
    is_selected = Column(Boolean, default=False, nullable=False, index=True)
    is_weak_label = Column(Boolean, default=True, nullable=False)
    n_train = Column(Integer, default=0, nullable=False)
    n_val = Column(Integer, default=0, nullable=False)
    n_test = Column(Integer, default=0, nullable=False)
    cv_5fold_f1_macro = Column(Float, nullable=True)
    val_accuracy = Column(Float, nullable=True)
    val_f1_macro = Column(Float, nullable=True)
    test_accuracy = Column(Float, nullable=False)
    test_precision_macro = Column(Float, nullable=True)
    test_recall_macro = Column(Float, nullable=True)
    test_f1_macro = Column(Float, nullable=False)
    lift_acc_vs_rule = Column(Float, nullable=True)
    lift_f1_vs_rule = Column(Float, nullable=True)
    best_params_json = Column(Text, nullable=True)
    per_class_test_json = Column(JSON, nullable=True)
    confusion_matrix_json = Column(JSON, nullable=True)
    warnings_json = Column(JSON, nullable=True)
    gold_eval_json = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    fit_seconds = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    canonical_name = Column(String(100), unique=True, index=True, nullable=False)
    category = Column(String(100), nullable=True, index=True)
    min_target_questions = Column(Integer, default=20, nullable=False)
    question_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    synonyms = relationship("SkillSynonym", back_populates="skill", cascade="all, delete-orphan")


class SkillSynonym(Base):
    __tablename__ = "skill_synonyms"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    alias = Column(String(120), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    skill = relationship("Skill", back_populates="synonyms")


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    canonical_role = Column(String(120), unique=True, index=True, nullable=False)
    ui_chip_label = Column(String(80), unique=True, nullable=False)
    dataset_roles_json = Column(JSON, nullable=False)
    fallback_roles_json = Column(JSON, nullable=False)
    keywords_json = Column(JSON, nullable=False)
    requires_both_buckets = Column(Boolean, default=False, nullable=False)
    question_count = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    setting_key = Column(String(100), unique=True, index=True, nullable=False)
    setting_value_json = Column(JSON, nullable=False)
    description = Column(String(255), nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)



