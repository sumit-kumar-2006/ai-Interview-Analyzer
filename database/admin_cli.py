"""
================================================================================
ADMIN CLI: TEST MYSQL CONNECTION & CREATE FIRST ADMINISTRATOR
================================================================================

Commands:
  python -m database.admin_cli test-db
  python -m database.admin_cli create-admin --email admin@example.com --name "Site Admin"

Reads DB credentials strictly from .env via backend.app.database.
Never commits or uses a default admin password; prompts securely via getpass
(or accepts --password-stdin for non-interactive automation).
"""

import os
import sys
import json
import getpass
import argparse

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from sqlalchemy import text
from backend.app.database import engine, SessionLocal, DB_HOST, DB_PORT, DB_NAME, DB_POOL_SIZE, DB_MAX_OVERFLOW
from backend.app.models import User, AuditLog
from backend.app.auth import hash_password
from database.migrate_admin_schema import run_admin_schema_migration


def cmd_test_db() -> int:
    if engine.dialect.name != "mysql":
        print(f"ERROR: Connected dialect is '{engine.dialect.name}', expected 'mysql'. Check .env.", file=sys.stderr)
        return 1

    with engine.connect() as conn:
        meta = conn.execute(
            text("SELECT VERSION(), DATABASE(), @@character_set_database, @@collation_database, @@character_set_client")
        ).fetchone()
        tables = [r[0] for r in conn.execute(text("SHOW TABLES;")).fetchall()]
        counts = {}
        for t in tables:
            counts[t] = conn.execute(text(f"SELECT COUNT(*) FROM `{t}`;")).scalar()

    report = {
        "status": "ok",
        "dialect": engine.dialect.name,
        "host": DB_HOST,
        "port": DB_PORT,
        "database": meta[1],
        "mysql_version": meta[0],
        "charset_database": meta[2],
        "collation_database": meta[3],
        "charset_client": meta[4],
        "pool": {
            "class": type(engine.pool).__name__,
            "pool_size": DB_POOL_SIZE,
            "max_overflow": DB_MAX_OVERFLOW,
        },
        "tables": counts,
    }
    print(json.dumps(report, indent=2))
    return 0


def cmd_create_admin(email: str, full_name: str, password_stdin: bool = False) -> int:
    if engine.dialect.name != "mysql":
        print("ERROR: Admin creation requires MySQL configured in .env.", file=sys.stderr)
        return 1

    email_clean = (email or "").strip().lower()
    if not email_clean or "@" not in email_clean:
        print("ERROR: Valid --email is required.", file=sys.stderr)
        return 1

    if password_stdin:
        pwd = sys.stdin.readline().rstrip("\r\n")
    else:
        pwd = getpass.getpass("Enter password for administrator (min 8 chars): ")
        confirm = getpass.getpass("Confirm password: ")
        if pwd != confirm:
            print("ERROR: Passwords do not match.", file=sys.stderr)
            return 1

    if len(pwd) < 8:
        print("ERROR: Password must be at least 8 characters long.", file=sys.stderr)
        return 1

    # Ensure audit_log & schema exist before inserting
    run_admin_schema_migration()

    with SessionLocal() as db:
        user = db.query(User).filter(User.email == email_clean).first()
        hashed = hash_password(pwd)
        if user:
            user.hashed_password = hashed
            if full_name:
                user.full_name = full_name.strip()
            user.is_admin = True
            action = "CLI_PROMOTE_ADMIN"
        else:
            user = User(
                email=email_clean,
                hashed_password=hashed,
                full_name=(full_name or "Administrator").strip(),
                is_admin=True,
            )
            db.add(user)
            action = "CLI_CREATE_ADMIN"

        db.flush()
        db.add(
            AuditLog(
                admin_user_id=user.id,
                admin_email=user.email,
                action=action,
                target_type="user",
                target_id=str(user.id),
                details_json={"email": user.email, "source": "admin_cli"},
            )
        )
        db.commit()
        db.refresh(user)
        print(
            json.dumps(
                {
                    "status": "success",
                    "action": action,
                    "user_id": user.id,
                    "email": user.email,
                    "full_name": user.full_name,
                    "is_admin": bool(user.is_admin),
                },
                indent=2,
            )
        )
    return 0


def main():
    parser = argparse.ArgumentParser(description="Admin MySQL management CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("test-db", help="Test MySQL connection, utf8mb4 charset, pool, and table counts.")

    ca = sub.add_parser("create-admin", help="Create or promote an admin user (prompts for password).")
    ca.add_argument("--email", required=True, help="Administrator email address")
    ca.add_argument("--name", default="Administrator", help="Full name")
    ca.add_argument("--password-stdin", action="store_true", help="Read password from stdin instead of getpass prompt")

    args = parser.parse_args()
    if args.command == "test-db":
        sys.exit(cmd_test_db())
    elif args.command == "create-admin":
        sys.exit(cmd_create_admin(args.email, args.name, args.password_stdin))


if __name__ == "__main__":
    main()
