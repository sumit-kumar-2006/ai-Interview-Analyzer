import os
import logging
import pymysql
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables from project root .env if present
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

USE_SQLITE = os.getenv("DB_FALLBACK_SQLITE", "").strip().lower() in ("true", "1", "yes")

DB_HOST = os.getenv("DB_HOST", "").strip()
DB_USER = os.getenv("DB_USER", "").strip()
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "").strip()
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))
DB_MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "20"))

if not USE_SQLITE:
    missing_env = [
        k for k, v in [("DB_HOST", DB_HOST), ("DB_USER", DB_USER), ("DB_NAME", DB_NAME)]
        if not v
    ]
    if missing_env:
        raise RuntimeError(
            f"Missing required MySQL environment variable(s) in .env: {', '.join(missing_env)}. "
            "Configure .env (see .env.example) before starting."
        )
    env_port = os.getenv("DB_PORT", "").strip()
    if not env_port:
        raise RuntimeError("Missing required DB_PORT in .env (see .env.example).")
    DB_PORT = int(env_port)
else:
    DB_PORT = int(os.getenv("DB_PORT", "3307") or "3307")

if USE_SQLITE:
    sqlite_path = Path(__file__).resolve().parent.parent.parent / "database" / "interview_analyzer.db"
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    SQLALCHEMY_DATABASE_URL = f"sqlite:///{sqlite_path.as_posix()}"
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False
    )
else:
    from sqlalchemy.engine import URL
    SQLALCHEMY_DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        query={"charset": "utf8mb4"},
    )
    # Create SQLAlchemy engine with robust MySQL connection pooling + utf8mb4
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"charset": "utf8mb4"},
        pool_pre_ping=True,
        pool_recycle=3600,
        pool_size=DB_POOL_SIZE,
        max_overflow=DB_MAX_OVERFLOW,
        echo=False
    )

def create_database_if_not_exists():
    """Ensure the target MySQL database exists (gracefully skips DDL for least-privilege runtime users)."""
    if str(SQLALCHEMY_DATABASE_URL).startswith("sqlite"):
        return
    try:
        # First test direct connection to target database (works for limited-privilege app users)
        test_conn = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset="utf8mb4",
            autocommit=True,
        )
        test_conn.close()
        return
    except Exception:
        pass

    admin_user = os.getenv("DB_ADMIN_USER", DB_USER).strip() or DB_USER
    admin_pwd = os.getenv("DB_ADMIN_PASSWORD", DB_PASSWORD)
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=admin_user,
            password=admin_pwd,
            charset="utf8mb4",
            autocommit=True
        )
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        connection.close()
        logger.info("Database '%s' checked/created successfully.", DB_NAME)
    except Exception as e:
        logger.warning("Database existence check notice for '%s': %s", DB_NAME, e)

def ensure_schema_updates():
    """Ensure existing tables have required columns & Step 1-2 admin tables exist."""
    if str(SQLALCHEMY_DATABASE_URL).startswith("sqlite"):
        try:
            Base.metadata.create_all(bind=engine)
            with engine.connect() as conn:
                from sqlalchemy import text
                cols = {r[1] for r in conn.execute(text("PRAGMA table_info(questions)")).fetchall()}
                if "interview_type" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN interview_type VARCHAR(50) DEFAULT 'technical'"))
                if "is_weak_label" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN is_weak_label BOOLEAN DEFAULT 1 NOT NULL"))
                if "exposure_count" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN exposure_count INTEGER DEFAULT 0 NOT NULL"))
                if "skills" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN skills TEXT"))
                if "split" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN split VARCHAR(20)"))
                if "label_source" not in cols:
                    conn.execute(text("ALTER TABLE questions ADD COLUMN label_source VARCHAR(64) DEFAULT 'weak_rule'"))
                conn.commit()
        except Exception as e:
            logger.debug("SQLite schema init notice: %s", e)
        return
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset="utf8mb4",
            autocommit=True
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'interviews' AND COLUMN_NAME = 'user_id'",
                (DB_NAME,)
            )
            count = cursor.fetchone()[0]
            if count == 0:
                logger.info("Adding missing 'user_id' column to 'interviews' table...")
                cursor.execute(
                    "ALTER TABLE interviews ADD COLUMN user_id INT NULL, ADD INDEX idx_interviews_user_id (user_id);"
                )
                logger.info("'user_id' column added successfully.")

            # Check is_admin column on users
            cursor.execute(
                "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'users' AND COLUMN_NAME = 'is_admin'",
                (DB_NAME,)
            )
            if cursor.fetchone()[0] == 0:
                logger.info("Adding missing 'is_admin' column to 'users' table...")
                cursor.execute("ALTER TABLE users ADD COLUMN is_admin TINYINT(1) NOT NULL DEFAULT 0;")
                logger.info("'is_admin' column added successfully.")

            # Check resume & avatar columns on user_profiles
            for col_name, col_type in [("resume_filename", "VARCHAR(255) NULL"), ("parsed_resume", "JSON NULL"), ("avatar_url", "VARCHAR(500) NULL")]:
                cursor.execute(
                    "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'user_profiles' AND COLUMN_NAME = %s",
                    (DB_NAME, col_name)
                )
                if cursor.fetchone()[0] == 0:
                    logger.info("Adding missing '%s' column to 'user_profiles' table...", col_name)
                    cursor.execute(f"ALTER TABLE user_profiles ADD COLUMN {col_name} {col_type};")
                    logger.info("'%s' column added successfully.", col_name)

            # Check columns on interviews
            interview_cols = [
                ("resume_filename", "VARCHAR(255) NULL"),
                ("parsed_resume", "JSON NULL"),
                ("target_role", "VARCHAR(255) NULL"),
                ("experience_level", "VARCHAR(100) NULL"),
                ("technical_score", "FLOAT NULL"),
                ("communication_score", "FLOAT NULL")
            ]
            for col_name, col_type in interview_cols:
                cursor.execute(
                    "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'interviews' AND COLUMN_NAME = %s",
                    (DB_NAME, col_name)
                )
                if cursor.fetchone()[0] == 0:
                    logger.info("Adding missing '%s' column to 'interviews' table...", col_name)
                    cursor.execute(f"ALTER TABLE interviews ADD COLUMN {col_name} {col_type};")
                    logger.info("'%s' column added successfully.", col_name)

            # Check columns on question_results
            qr_cols = [
                ("evaluation_spec", "JSON NULL"),
                ("correct_concepts", "JSON NULL"),
                ("missing_concepts", "JSON NULL"),
                ("incorrect_claims", "JSON NULL"),
                ("rubric_scores", "JSON NULL"),
                ("attempt_count", "INT DEFAULT 1 NULL")
            ]
            for col_name, col_type in qr_cols:
                cursor.execute(
                    "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'question_results' AND COLUMN_NAME = %s",
                    (DB_NAME, col_name)
                )
                if cursor.fetchone()[0] == 0:
                    logger.info("Adding missing '%s' column to 'question_results' table...", col_name)
                    cursor.execute(f"ALTER TABLE question_results ADD COLUMN {col_name} {col_type};")
                    logger.info("'%s' column added successfully.", col_name)

            # Check questions table exists
            cursor.execute(
                "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'questions'",
                (DB_NAME,)
            )
            if cursor.fetchone()[0] == 0:
                logger.info("Creating 'questions' table...")
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS `questions` (
                    `id` INT AUTO_INCREMENT PRIMARY KEY,
                    `source_id` VARCHAR(64) NOT NULL UNIQUE,
                    `question_text` TEXT NOT NULL,
                    `reference_answer` TEXT NOT NULL,
                    `skill` VARCHAR(100) NULL,
                    `role` VARCHAR(100) NULL,
                    `difficulty` VARCHAR(50) NULL,
                    `category` VARCHAR(100) NULL,
                    `source_dataset` VARCHAR(100) NOT NULL,
                    `source_version` VARCHAR(50) NOT NULL DEFAULT '1.0',
                    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
                    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX `idx_questions_source_id` (`source_id`),
                    INDEX `idx_questions_category` (`category`),
                    INDEX `idx_questions_role` (`role`),
                    INDEX `idx_questions_difficulty` (`difficulty`),
                    INDEX `idx_questions_skill` (`skill`),
                    INDEX `idx_questions_is_active` (`is_active`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
                logger.info("'questions' table created successfully.")

            # Add ML selection metadata columns to questions if missing
            q_extra_cols = [
                ("interview_type", "VARCHAR(50) NULL DEFAULT 'technical'"),
                ("is_weak_label", "TINYINT(1) NOT NULL DEFAULT 1"),
                ("exposure_count", "INT NOT NULL DEFAULT 0"),
                ("skills", "TEXT NULL"),
                ("split", "VARCHAR(20) NULL"),
                ("label_source", "VARCHAR(64) NULL DEFAULT 'weak_rule'"),
                ("updated_at", "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
            ]
            for col_name, col_type in q_extra_cols:
                cursor.execute(
                    "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'questions' AND COLUMN_NAME = %s",
                    (DB_NAME, col_name)
                )
                if cursor.fetchone()[0] == 0:
                    logger.info("Adding missing '%s' column to 'questions' table...", col_name)
                    cursor.execute(f"ALTER TABLE questions ADD COLUMN {col_name} {col_type};")

            # Ensure indexes on questions filter columns
            q_indexes = [
                ("idx_questions_interview_type", "interview_type"),
                ("idx_questions_split", "split"),
                ("idx_questions_label_source", "label_source"),
                ("idx_questions_exposure", "exposure_count"),
            ]
            for idx_name, col_name in q_indexes:
                cursor.execute(
                    "SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'questions' AND INDEX_NAME = %s",
                    (DB_NAME, idx_name)
                )
                if cursor.fetchone()[0] == 0:
                    cursor.execute(f"CREATE INDEX `{idx_name}` ON `questions` (`{col_name}`);")

            # Check user_question_history table exists
            cursor.execute(
                "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'user_question_history'",
                (DB_NAME,)
            )
            if cursor.fetchone()[0] == 0:
                logger.info("Creating 'user_question_history' table...")
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS `user_question_history` (
                    `id` INT AUTO_INCREMENT PRIMARY KEY,
                    `user_id` INT NULL,
                    `question_id` INT NOT NULL,
                    `session_id` VARCHAR(64) NOT NULL,
                    `asked_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    `score` FLOAT NULL,
                    INDEX `idx_uqh_user_id` (`user_id`),
                    INDEX `idx_uqh_question_id` (`question_id`),
                    INDEX `idx_uqh_session_id` (`session_id`),
                    INDEX `idx_uqh_asked_at` (`asked_at`),
                    CONSTRAINT `fk_uqh_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
                    CONSTRAINT `fk_uqh_question` FOREIGN KEY (`question_id`) REFERENCES `questions`(`id`) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
                """)
                logger.info("'user_question_history' table created successfully.")

            # Apply Admin Step 1-2 schema (audit_log, dataset_imports, ml_models, ml_training_runs, skills, skill_synonyms, roles)
            try:
                from database.migrate_admin_schema import apply_admin_schema_on_cursor
                apply_admin_schema_on_cursor(cursor, DB_NAME)
            except Exception as admin_mig_err:
                logger.warning("Admin schema migration notice: %s", admin_mig_err)

        connection.close()
    except Exception as e:
        logger.debug("Schema update notice: %s", e)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative Base
Base = declarative_base()

# FastAPI Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_mysql_for_admin():
    """Enforces MySQL-only storage for all admin endpoints (rejects SQLite fallback)."""
    if engine.dialect.name != "mysql":
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin panel features require an active MySQL database connection configured via .env."
        )
    return True


def get_mysql_connection(autocommit: bool = False):
    """Returns a raw PyMySQL utf8mb4 connection using runtime .env credentials."""
    if engine.dialect.name != "mysql":
        raise RuntimeError("MySQL connection required; SQLite fallback is active.")
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset="utf8mb4",
        autocommit=autocommit,
    )


def get_mysql_admin_connection(autocommit: bool = False):
    """Returns a MySQL connection using DB_ADMIN_USER/DB_ADMIN_PASSWORD (for DDL migrations) or runtime user."""
    if engine.dialect.name != "mysql":
        raise RuntimeError("MySQL connection required; SQLite fallback is active.")
    adm_user = os.getenv("DB_ADMIN_USER", "").strip() or DB_USER
    adm_pwd = os.getenv("DB_ADMIN_PASSWORD") if "DB_ADMIN_PASSWORD" in os.environ else DB_PASSWORD
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=adm_user,
        password=adm_pwd or "",
        database=DB_NAME,
        charset="utf8mb4",
        autocommit=autocommit,
    )
