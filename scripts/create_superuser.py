"""
CLI Utility to Create or Elevate a Superuser (Administrator)
AI Interview Analyzer Platform
"""

import os
import sys
import argparse
from datetime import datetime

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database import SessionLocal
from backend.app.models import User, UserProfile
from backend.app.auth import get_password_hash


def create_or_elevate_superuser(
    email: str = "admin@interviewai.com",
    password: str = "Admin@123",
    full_name: str = "Super Administrator",
    target_role: str = "System Administrator / ML Lead"
):
    email = email.strip().lower()
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            print(f"[*] User '{email}' already exists (ID #{user.id}). Elevating to Superuser / Administrator...")
            user.is_admin = True
            user.hashed_password = get_password_hash(password)
            if full_name:
                user.full_name = full_name
            db.commit()
            db.refresh(user)
            print(f"[+] User #{user.id} updated successfully as Administrator.")
        else:
            print(f"[*] Creating new Superuser account for '{email}'...")
            user = User(
                email=email,
                hashed_password=get_password_hash(password),
                full_name=full_name,
                is_admin=True,
                created_at=datetime.utcnow()
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"[+] Superuser created with User ID #{user.id}.")

        # Ensure user profile exists
        profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
        if not profile:
            profile = UserProfile(
                user_id=user.id,
                name=user.full_name,
                target_role=target_role,
                experience_type="Experienced",
                years_of_experience=5.0,
                skills="System Architecture, Machine Learning, Python, FastAPI, MySQL, Whisper ASR, MediaPipe",
                programming_languages="Python, JavaScript, SQL, TypeScript",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(profile)
            db.commit()
            print(f"[+] User profile linked for #{user.id}.")
        else:
            profile.target_role = target_role
            db.commit()

        print("\n" + "=" * 55)
        print("          SUPERUSER CREDENTIALS VERIFIED")
        print("=" * 55)
        print(f"  User ID   : #{user.id}")
        print(f"  Email     : {user.email}")
        print(f"  Password  : {password}")
        print(f"  Full Name : {user.full_name}")
        print(f"  Role      : Administrator (is_admin = {user.is_admin})")
        print("=" * 55)
        print("[i] You can now log in at http://localhost:8000 using these credentials")
        print("    and access the full 5-tab Administrator Control Panel.\n")
        return user

    except Exception as e:
        db.rollback()
        print(f"[!] Error creating superuser: {e}", file=sys.stderr)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create or elevate a superuser in AI Interview Analyzer.")
    parser.add_argument("--email", default="admin@interviewai.com", help="Superuser email address")
    parser.add_argument("--password", default="Admin@123", help="Superuser login password")
    parser.add_argument("--name", default="Super Administrator", help="Superuser full name")
    parser.add_argument("--role", default="System Administrator / ML Lead", help="Target role title")

    args = parser.parse_args()
    create_or_elevate_superuser(
        email=args.email,
        password=args.password,
        full_name=args.name,
        target_role=args.role
    )
