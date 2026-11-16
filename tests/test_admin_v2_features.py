import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app.models import User, Question, Interview, QuestionResult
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

    yield {
        "admin_user": admin_user,
        "admin_token": admin_token,
        "cand_user": cand_user,
        "cand_token": cand_token,
        "db": db
    }

    # Teardown
    try:
        user_ids = [admin_user.id, cand_user.id]
        db.query(User).filter(User.id.in_(user_ids)).delete(synchronize_session=False)
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def test_admin_system_health(admin_and_cand):
    """Test AI System Telemetry & Health endpoint."""
    admin_token = admin_and_cand["admin_token"]
    cand_token = admin_and_cand["cand_token"]

    # Candidate forbidden
    res = client.get("/admin/system-health", headers={"Authorization": f"Bearer {cand_token}"})
    assert res.status_code == 403

    # Admin authorized
    res = client.get("/admin/system-health", headers={"Authorization": f"Bearer {admin_token}"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "operational"
    assert "models" in data
    assert "sentence_transformer" in data["models"]
    assert "random_forest_regressor" in data["models"]
    assert "faster_whisper" in data["models"]
    assert "database" in data


def test_admin_question_crud_and_toggle(admin_and_cand):
    """Test full Question Bank lifecycle: Create, List, Edit, Toggle, Delete."""
    admin_token = admin_and_cand["admin_token"]
    db = admin_and_cand["db"]

    # 1. Create a question
    payload = {
        "question_text": "What is the difference between TCP and UDP protocols?",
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


def test_admin_demo_quick_promote_unauthenticated_rejected(monkeypatch):
    """Negative security test: Proves unauthenticated callers (no token) are rejected with 401 Unauthorized regardless of demo flag."""
    # 1. With demo flag disabled
    monkeypatch.delenv("ENABLE_DEMO_ROLE_SWITCH", raising=False)
    res = client.post("/admin/demo/quick-promote-me")
    assert res.status_code == 401

    # 2. With demo flag enabled
    monkeypatch.setenv("ENABLE_DEMO_ROLE_SWITCH", "true")
    res = client.post("/admin/demo/quick-promote-me")
    assert res.status_code == 401


def test_admin_demo_quick_promote_rejected_by_default(admin_and_cand, monkeypatch):
    """Negative security test: Proves normal candidate CANNOT self-promote in production (rejected with 403 Forbidden)."""
    monkeypatch.delenv("ENABLE_DEMO_ROLE_SWITCH", raising=False)
    cand_token = admin_and_cand["cand_token"]
    cand_user = admin_and_cand["cand_user"]

    # Candidate is not admin
    assert cand_user.is_admin is False

    # Attempt self-promotion without demo flag -> Must be rejected with 403 Forbidden
    res = client.post("/admin/demo/quick-promote-me", headers={"Authorization": f"Bearer {cand_token}"})
    assert res.status_code == 403
    assert "Public self-promotion is disabled in production" in res.json()["detail"]

    # Verify database state remained unchanged
    db = admin_and_cand["db"]
    db.refresh(cand_user)
    assert cand_user.is_admin is False


def test_admin_demo_quick_promote_when_enabled(admin_and_cand, monkeypatch):
    """Authorized academic demo test: When ENABLE_DEMO_ROLE_SWITCH is explicitly set, toggling succeeds."""
    monkeypatch.setenv("ENABLE_DEMO_ROLE_SWITCH", "true")
    cand_token = admin_and_cand["cand_token"]
    cand_user = admin_and_cand["cand_user"]

    # Initially candidate is not admin
    assert cand_user.is_admin is False

    # Promote to admin
    res = client.post("/admin/demo/quick-promote-me", headers={"Authorization": f"Bearer {cand_token}"})
    assert res.status_code == 200
    data = res.json()
    assert data["is_admin"] is True

    # Demote back to candidate
    res = client.post("/admin/demo/quick-promote-me", headers={"Authorization": f"Bearer {cand_token}"})
    assert res.status_code == 200
    data = res.json()
    assert data["is_admin"] is False
