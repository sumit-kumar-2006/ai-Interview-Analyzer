import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app.models import User, Question, Interview, QuestionResult, AuditLog
from backend.app.auth import create_access_token, get_password_hash
import uuid

client = TestClient(app)

@pytest.fixture
def admin_and_cand():
    db = SessionLocal()
    # Create Admin
    admin_user = User(
        email=f"admin_v2_{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=get_password_hash("pass123"),
        full_name="Admin Test V2",
        is_admin=True
    )
    db.add(admin_user)

    # Create Candidate
    cand_user = User(
        email=f"cand_v2_{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=get_password_hash("pass123"),
        full_name="Candidate Test V2",
        is_admin=False
    )
    db.add(cand_user)
    db.commit()
    db.refresh(admin_user)
    db.refresh(cand_user)

    admin_token = create_access_token({"sub": str(admin_user.id)})
    cand_token = create_access_token({"sub": str(cand_user.id)})

    user_ids = [admin_user.id, cand_user.id]
    yield {
        "admin_user": admin_user,
        "admin_token": admin_token,
        "cand_user": cand_user,
        "cand_token": cand_token,
        "db": db
    }

    # Teardown on fresh session
    db.close()
    with SessionLocal() as clean_db:
        clean_db.query(AuditLog).filter(AuditLog.admin_user_id.in_(user_ids)).delete(synchronize_session=False)
        clean_db.query(User).filter(User.id.in_(user_ids)).delete(synchronize_session=False)
        clean_db.commit()


def test_admin_question_crud_and_toggle(admin_and_cand):
    """Test full Question Bank lifecycle: Create, List, Edit, Toggle, Delete."""
    admin_token = admin_and_cand["admin_token"]
    db = admin_and_cand["db"]

    # 1. Create a question
    payload = {
        "question_text": f"Explain ephemeral socket multiplexing flow {uuid.uuid4().hex[:8]} between TCP and UDP?",
        "ideal_answer": "TCP is a connection-oriented reliable protocol, UDP is connectionless and low-latency.",
        "category": "Technical",
        "target_role": "Backend Developer",
        "difficulty": "Easy",
        "skill": "Networking",
        "is_active": True
    }
    res = client.post("/admin/questions", json=payload, headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 201
    created_q = res.json()
    q_id = created_q["id"]
    assert created_q["question_text"] == payload["question_text"]
    assert created_q["is_active"] == 1

    try:
        # 2. List & search questions
        res = client.get(f"/admin/questions?search=TCP&role=Backend+Developer", headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200
        list_data = res.json()
        assert list_data["total_count"] >= 1
        assert any(q["id"] == q_id for q in list_data["questions"])

        # 3. Edit question
        edit_payload = {
            "question_text": "What is the difference between TCP and UDP in socket programming?",
            "ideal_answer": "TCP guarantees in-order packet delivery via 3-way handshake; UDP streams without handshake.",
            "category": "Technical",
            "target_role": "Backend Developer",
            "difficulty": "Medium",
            "skill": "Sockets",
            "is_active": True
        }
        res = client.put(f"/admin/questions/{q_id}", json=edit_payload, headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200
        updated_q = res.json()
        assert "socket programming" in updated_q["question_text"]
        assert updated_q["difficulty"] == "Medium"

        # 4. Toggle active status
        res = client.put(f"/admin/questions/{q_id}/toggle-active", headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200
        assert res.json()["is_active"] == 0

        # Toggle back
        res = client.put(f"/admin/questions/{q_id}/toggle-active", headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200
        assert res.json()["is_active"] == 1

    finally:
        # 5. Delete question
        res = client.delete(f"/admin/questions/{q_id}", headers={"Authorization": f"Bearer {admin_token}"})
        assert res.status_code == 200
        assert res.json()["detail"] == f"Question #{q_id} deleted successfully"
