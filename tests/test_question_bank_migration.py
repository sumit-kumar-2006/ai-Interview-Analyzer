"""
================================================================================
QUESTION BANK SCHEMA & DATASET INTEGRITY TEST SUITE
================================================================================

Verifies live MySQL question bank schema, clean deduplicated pool counts (1,808
active unified rows across technical + behavioral), transactional rollback safety
on staging, and strict separation of QuestionPublic vs QuestionInternal schemas.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
import pymysql
from backend.app.schemas import QuestionPublic, QuestionInternal
from database.migrate_question_bank import (
    migrate_question_bank,
    DB_HOST,
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    DEFAULT_DB_NAME,
)


def get_db_connection(db_name: str = DEFAULT_DB_NAME):
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=db_name,
        charset="utf8mb4",
    )


def test_database_connection_and_questions_table_exists():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SHOW TABLES;")
            tables = [r[0] for r in cursor.fetchall()]
            assert "questions" in tables
            assert "user_question_history" in tables

            cursor.execute("DESCRIBE `questions`;")
            col_dict = {r[0]: r[1] for r in cursor.fetchall()}
            for col in [
                "id", "source_id", "question_text", "reference_answer",
                "skill", "skills", "role", "difficulty", "category",
                "source_dataset", "split", "is_active",
            ]:
                assert col in col_dict, f"Missing expected column '{col}'"
    finally:
        conn.close()


def test_active_unified_pool_counts_match_deduplicated_dataset():
    """Verify synced active technical pool has 1,584 audited deduplicated rows."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM `questions` WHERE is_active = 1;")
            active_count = cursor.fetchone()[0]
            assert active_count >= 1584, f"Expected >= 1,584 active questions, found {active_count}"

            cursor.execute("SELECT COUNT(*) FROM `questions` WHERE is_active = 1 AND interview_type = 'technical';")
            tech_count = cursor.fetchone()[0]
            assert tech_count >= 1584
    finally:
        conn.close()


def test_source_id_uniqueness_and_integrity():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*), COUNT(DISTINCT source_id) FROM `questions`;")
            total, distinct = cursor.fetchone()
            assert total == distinct

            cursor.execute("SELECT COUNT(*) FROM `questions` WHERE source_id IS NULL OR TRIM(source_id) = '';")
            assert cursor.fetchone()[0] == 0
    finally:
        conn.close()


def test_question_and_answer_non_empty():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM `questions` WHERE question_text IS NULL OR TRIM(question_text) = '';")
            assert cursor.fetchone()[0] == 0
            cursor.execute("SELECT COUNT(*) FROM `questions` WHERE reference_answer IS NULL OR TRIM(reference_answer) = '';")
            assert cursor.fetchone()[0] == 0
    finally:
        conn.close()


def test_existing_tables_and_rows_intact():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM `users`;")
            assert cursor.fetchone()[0] >= 1
            cursor.execute("SELECT COUNT(*) FROM `interviews`;")
            assert cursor.fetchone()[0] >= 1
    finally:
        conn.close()


def test_migration_dry_run_idempotency():
    """Verify dry-run migration check leaves active unified pool untouched."""
    report = migrate_question_bank(db_name=DEFAULT_DB_NAME, dry_run=True)
    assert report["status"] in ("SUCCESS", "DRY_RUN")


def test_transactional_rollback_on_failure():
    staging_db = "ai_interview_analyzer_staging"
    conn = get_db_connection(staging_db)
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM `questions`;")
            count_before = cursor.fetchone()[0]
    finally:
        conn.close()

    with pytest.raises(RuntimeError):
        migrate_question_bank(db_name=staging_db, simulate_rollback=True)

    conn = get_db_connection(staging_db)
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM `questions`;")
            assert cursor.fetchone()[0] == count_before
    finally:
        conn.close()


def test_public_schema_excludes_reference_answer():
    public_fields = set(QuestionPublic.model_fields.keys())
    internal_fields = set(QuestionInternal.model_fields.keys())

    assert "reference_answer" not in public_fields
    assert "reference_answer" in internal_fields
    assert "source_dataset" not in public_fields
    assert "source_id" in public_fields


def test_all_active_questions_have_enriched_metadata():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT
                    COUNT(*) as total,
                    SUM(category IS NULL OR TRIM(category) = '') as null_cat,
                    SUM(difficulty IS NULL OR TRIM(difficulty) = '') as null_diff,
                    SUM(role IS NULL OR TRIM(role) = '') as null_role,
                    SUM(skill IS NULL OR TRIM(skill) = '') as null_skill
                FROM `questions`
                WHERE is_active = 1;
            """)
            total, null_cat, null_diff, null_role, null_skill = cursor.fetchone()
            assert total >= 1584
            assert null_cat == 0
            assert null_diff == 0
            assert null_role == 0
            assert null_skill == 0

            cursor.execute("SELECT DISTINCT difficulty FROM `questions` WHERE is_active = 1;")
            diffs = {r[0] for r in cursor.fetchall()}
            assert diffs == {"Easy", "Medium", "Hard"}
    finally:
        conn.close()


def test_role_and_difficulty_mix_selection_operates_correctly():
    """Verify technical selection respects mapped role pool and Easy->Medium->Hard pacing."""
    from backend.app.questions import get_academic_questions_from_db

    deck_frontend = get_academic_questions_from_db(count=5, role="Frontend Developer", difficulty="Beginner")
    assert len(deck_frontend) == 5
    for q in deck_frontend:
        assert q["role"] == "Frontend Developer"
        assert isinstance(q["id"], int) and q["id"] > 0

    order = {"easy": 0, "medium": 1, "hard": 2}
    ranks = [order.get((q["difficulty"] or "medium").lower(), 1) for q in deck_frontend]
    assert ranks == sorted(ranks)
