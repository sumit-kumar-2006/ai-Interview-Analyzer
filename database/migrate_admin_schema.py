"""
================================================================================
ADMIN STEP 1-2: IDEMPOTENT MYSQL SCHEMA MIGRATION (utf8mb4 + INDEXES + FKs)
================================================================================

Adds only the missing tables & columns requested:
- Extra columns on `questions`: label_source, exposure_count, updated_at + indexes
- New tables:
    1. audit_log
    2. dataset_imports
    3. ml_models
    4. ml_training_runs
    5. skills
    6. skill_synonyms
    7. roles
Uses .env credentials exclusively via backend.app.database and parameterized queries.
"""

import os
import sys
import json
from typing import Dict, Any, List

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.database import DB_NAME, get_mysql_admin_connection


ADMIN_TABLES_DDL: List[tuple[str, str]] = [
    (
        "audit_log",
        """
        CREATE TABLE IF NOT EXISTS `audit_log` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `admin_user_id` INT NULL,
            `admin_email` VARCHAR(255) NOT NULL,
            `action` VARCHAR(100) NOT NULL,
            `target_type` VARCHAR(64) NOT NULL,
            `target_id` VARCHAR(64) NULL,
            `details_json` LONGTEXT NULL,
            `ip_address` VARCHAR(64) NULL,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX `idx_audit_admin_user` (`admin_user_id`),
            INDEX `idx_audit_admin_email` (`admin_email`),
            INDEX `idx_audit_action` (`action`),
            INDEX `idx_audit_target_type` (`target_type`),
            INDEX `idx_audit_created_at` (`created_at`),
            CONSTRAINT `fk_audit_admin_user` FOREIGN KEY (`admin_user_id`) REFERENCES `users`(`id`) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "dataset_imports",
        """
        CREATE TABLE IF NOT EXISTS `dataset_imports` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `import_key` VARCHAR(128) NOT NULL UNIQUE,
            `dataset_name` VARCHAR(150) NOT NULL,
            `source_type` VARCHAR(50) NOT NULL,
            `source_path` VARCHAR(500) NULL,
            `source_license` VARCHAR(120) NULL,
            `rows_read` INT NOT NULL DEFAULT 0,
            `rows_imported` INT NOT NULL DEFAULT 0,
            `rows_updated` INT NOT NULL DEFAULT 0,
            `rows_skipped` INT NOT NULL DEFAULT 0,
            `dedup_threshold` FLOAT NULL,
            `status` VARCHAR(32) NOT NULL DEFAULT 'completed',
            `summary_json` LONGTEXT NULL,
            `uploaded_by` INT NULL,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX `idx_di_name` (`dataset_name`),
            INDEX `idx_di_source_type` (`source_type`),
            INDEX `idx_di_status` (`status`),
            INDEX `idx_di_uploaded_by` (`uploaded_by`),
            INDEX `idx_di_created_at` (`created_at`),
            CONSTRAINT `fk_di_uploaded_by` FOREIGN KEY (`uploaded_by`) REFERENCES `users`(`id`) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "ml_models",
        """
        CREATE TABLE IF NOT EXISTS `ml_models` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `model_key` VARCHAR(128) NOT NULL UNIQUE,
            `task_name` VARCHAR(64) NOT NULL,
            `model_name` VARCHAR(128) NOT NULL,
            `model_family` VARCHAR(128) NOT NULL DEFAULT 'classical_sklearn',
            `vectorizer_spec` VARCHAR(255) NOT NULL,
            `artifact_path` VARCHAR(255) NOT NULL,
            `is_active` TINYINT(1) NOT NULL DEFAULT 1,
            `is_weak_label` TINYINT(1) NOT NULL DEFAULT 1,
            `test_accuracy` FLOAT NULL,
            `test_f1_macro` FLOAT NULL,
            `baseline_accuracy` FLOAT NULL,
            `lift_accuracy` FLOAT NULL,
            `confusion_matrix_json` LONGTEXT NULL,
            `disclosure_text` TEXT NULL,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX `idx_mlm_task` (`task_name`),
            INDEX `idx_mlm_active` (`is_active`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "ml_training_runs",
        """
        CREATE TABLE IF NOT EXISTS `ml_training_runs` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `run_key` VARCHAR(128) NOT NULL UNIQUE,
            `ml_model_id` INT NULL,
            `task_name` VARCHAR(64) NOT NULL,
            `model_name` VARCHAR(128) NOT NULL,
            `is_selected` TINYINT(1) NOT NULL DEFAULT 0,
            `is_weak_label` TINYINT(1) NOT NULL DEFAULT 1,
            `n_train` INT NOT NULL DEFAULT 0,
            `n_val` INT NOT NULL DEFAULT 0,
            `n_test` INT NOT NULL DEFAULT 0,
            `cv_5fold_f1_macro` FLOAT NULL,
            `val_accuracy` FLOAT NULL,
            `val_f1_macro` FLOAT NULL,
            `test_accuracy` FLOAT NOT NULL,
            `test_precision_macro` FLOAT NULL,
            `test_recall_macro` FLOAT NULL,
            `test_f1_macro` FLOAT NOT NULL,
            `lift_acc_vs_rule` FLOAT NULL,
            `lift_f1_vs_rule` FLOAT NULL,
            `best_params_json` TEXT NULL,
            `per_class_test_json` LONGTEXT NULL,
            `confusion_matrix_json` LONGTEXT NULL,
            `warnings_json` LONGTEXT NULL,
            `gold_eval_json` LONGTEXT NULL,
            `fit_seconds` FLOAT NULL,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX `idx_mlr_model_id` (`ml_model_id`),
            INDEX `idx_mlr_task` (`task_name`),
            INDEX `idx_mlr_model_name` (`model_name`),
            INDEX `idx_mlr_selected` (`is_selected`),
            INDEX `idx_mlr_created_at` (`created_at`),
            CONSTRAINT `fk_mlr_model` FOREIGN KEY (`ml_model_id`) REFERENCES `ml_models`(`id`) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "skills",
        """
        CREATE TABLE IF NOT EXISTS `skills` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `canonical_name` VARCHAR(100) NOT NULL UNIQUE,
            `category` VARCHAR(100) NULL,
            `min_target_questions` INT NOT NULL DEFAULT 20,
            `question_count` INT NOT NULL DEFAULT 0,
            `is_active` TINYINT(1) NOT NULL DEFAULT 1,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX `idx_skills_category` (`category`),
            INDEX `idx_skills_active` (`is_active`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "skill_synonyms",
        """
        CREATE TABLE IF NOT EXISTS `skill_synonyms` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `skill_id` INT NOT NULL,
            `alias` VARCHAR(120) NOT NULL UNIQUE,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            INDEX `idx_ss_skill_id` (`skill_id`),
            CONSTRAINT `fk_ss_skill` FOREIGN KEY (`skill_id`) REFERENCES `skills`(`id`) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "roles",
        """
        CREATE TABLE IF NOT EXISTS `roles` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `canonical_role` VARCHAR(120) NOT NULL UNIQUE,
            `ui_chip_label` VARCHAR(80) NOT NULL UNIQUE,
            `dataset_roles_json` LONGTEXT NOT NULL,
            `fallback_roles_json` LONGTEXT NOT NULL,
            `keywords_json` LONGTEXT NOT NULL,
            `requires_both_buckets` TINYINT(1) NOT NULL DEFAULT 0,
            `question_count` INT NOT NULL DEFAULT 0,
            `is_active` TINYINT(1) NOT NULL DEFAULT 1,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX `idx_roles_active` (`is_active`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
    (
        "system_settings",
        """
        CREATE TABLE IF NOT EXISTS `system_settings` (
            `id` INT AUTO_INCREMENT PRIMARY KEY,
            `setting_key` VARCHAR(100) NOT NULL UNIQUE,
            `setting_value_json` LONGTEXT NOT NULL,
            `description` VARCHAR(255) NULL,
            `updated_by` INT NULL,
            `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            INDEX `idx_sysset_updated_by` (`updated_by`),
            CONSTRAINT `fk_sysset_user` FOREIGN KEY (`updated_by`) REFERENCES `users`(`id`) ON DELETE SET NULL
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
        """,
    ),
]


def apply_admin_schema_on_cursor(cursor, db_name: str = DB_NAME) -> Dict[str, Any]:
    """Applies idempotent admin Step 1-2 schema extensions & tables on an open PyMySQL cursor."""
    added_cols: List[str] = []
    added_indexes: List[str] = []
    created_tables: List[str] = []

    q_cols = [
        ("label_source", "VARCHAR(64) NULL DEFAULT 'weak_rule'"),
        ("exposure_count", "INT NOT NULL DEFAULT 0"),
        ("updated_at", "DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
    ]
    for col_name, col_def in q_cols:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'questions' AND COLUMN_NAME = %s",
            (db_name, col_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"ALTER TABLE `questions` ADD COLUMN `{col_name}` {col_def};")
            added_cols.append(f"questions.{col_name}")

    q_indexes = [
        ("idx_questions_interview_type", "interview_type"),
        ("idx_questions_split", "split"),
        ("idx_questions_label_source", "label_source"),
        ("idx_questions_exposure", "exposure_count"),
        ("idx_questions_category", "category"),
        ("idx_questions_role", "role"),
        ("idx_questions_difficulty", "difficulty"),
        ("idx_questions_skill", "skill"),
        ("idx_questions_is_active", "is_active"),
    ]
    for idx_name, col_name in q_indexes:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'questions' AND INDEX_NAME = %s",
            (db_name, idx_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"CREATE INDEX `{idx_name}` ON `questions` (`{col_name}`);")
            added_indexes.append(f"questions.{idx_name}")

    user_cols = [
        ("is_active", "TINYINT(1) NOT NULL DEFAULT 1"),
        ("deleted_at", "DATETIME NULL"),
    ]
    for col_name, col_def in user_cols:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'users' AND COLUMN_NAME = %s",
            (db_name, col_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"ALTER TABLE `users` ADD COLUMN `{col_name}` {col_def};")
            added_cols.append(f"users.{col_name}")

    for idx_name, col_name in [("idx_users_is_active", "is_active"), ("idx_users_deleted_at", "deleted_at")]:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'users' AND INDEX_NAME = %s",
            (db_name, idx_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"CREATE INDEX `{idx_name}` ON `users` (`{col_name}`);")
            added_indexes.append(f"users.{idx_name}")

    inv_cols = [
        ("interview_type", "VARCHAR(50) NULL"),
        ("difficulty", "VARCHAR(50) NULL"),
    ]
    for col_name, col_def in inv_cols:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'interviews' AND COLUMN_NAME = %s",
            (db_name, col_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"ALTER TABLE `interviews` ADD COLUMN `{col_name}` {col_def};")
            added_cols.append(f"interviews.{col_name}")

    for idx_name, col_name in [("idx_interviews_type", "interview_type"), ("idx_interviews_diff", "difficulty")]:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'interviews' AND INDEX_NAME = %s",
            (db_name, idx_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"CREATE INDEX `{idx_name}` ON `interviews` (`{col_name}`);")
            added_indexes.append(f"interviews.{idx_name}")

    for table_name, ddl in ADMIN_TABLES_DDL:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s",
            (db_name, table_name),
        )
        existed = cursor.fetchone()[0] > 0
        cursor.execute(ddl)
        if not existed:
            created_tables.append(table_name)

    mlm_cols = [
        ("version", "VARCHAR(32) NOT NULL DEFAULT 'v1'"),
        ("previous_version", "VARCHAR(32) NULL"),
        ("previous_artifact_path", "VARCHAR(255) NULL"),
        ("n_train", "INT NOT NULL DEFAULT 0"),
        ("n_val", "INT NOT NULL DEFAULT 0"),
        ("n_test", "INT NOT NULL DEFAULT 0"),
        ("baseline_f1_macro", "FLOAT NULL"),
        ("lift_f1_macro", "FLOAT NULL"),
        ("gold_eval_json", "LONGTEXT NULL"),
    ]
    for col_name, col_def in mlm_cols:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'ml_models' AND COLUMN_NAME = %s",
            (db_name, col_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"ALTER TABLE `ml_models` ADD COLUMN `{col_name}` {col_def};")
            added_cols.append(f"ml_models.{col_name}")

    mlr_cols = [
        ("job_id", "VARCHAR(64) NULL"),
        ("status", "VARCHAR(32) NOT NULL DEFAULT 'completed'"),
        ("error_message", "TEXT NULL"),
    ]
    for col_name, col_def in mlr_cols:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'ml_training_runs' AND COLUMN_NAME = %s",
            (db_name, col_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"ALTER TABLE `ml_training_runs` ADD COLUMN `{col_name}` {col_def};")
            added_cols.append(f"ml_training_runs.{col_name}")

    for idx_name, col_name in [("idx_mlr_job_id", "job_id"), ("idx_mlr_status", "status")]:
        cursor.execute(
            "SELECT COUNT(*) FROM INFORMATION_SCHEMA.STATISTICS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'ml_training_runs' AND INDEX_NAME = %s",
            (db_name, idx_name),
        )
        if cursor.fetchone()[0] == 0:
            cursor.execute(f"CREATE INDEX `{idx_name}` ON `ml_training_runs` (`{col_name}`);")
            added_indexes.append(f"ml_training_runs.{idx_name}")

    cursor.execute(
        "SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'roles' AND COLUMN_NAME = 'requires_both_buckets'",
        (db_name,),
    )
    if cursor.fetchone()[0] == 0:
        cursor.execute("ALTER TABLE `roles` ADD COLUMN `requires_both_buckets` TINYINT(1) NOT NULL DEFAULT 0;")
        added_cols.append("roles.requires_both_buckets")

    return {
        "database": db_name,
        "charset": "utf8mb4",
        "added_question_columns": added_cols,
        "added_question_indexes": added_indexes,
        "created_tables": created_tables,
    }


def run_admin_schema_migration() -> Dict[str, Any]:
    conn = get_mysql_admin_connection(autocommit=True)
    try:
        with conn.cursor() as cursor:
            report = apply_admin_schema_on_cursor(cursor, DB_NAME)
        return report
    finally:
        conn.close()


if __name__ == "__main__":
    print(json.dumps(run_admin_schema_migration(), indent=2))
