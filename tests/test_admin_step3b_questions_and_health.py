import io
import uuid
import pytest
from fastapi.testclient import TestClient

from backend.app.auth import create_access_token, hash_password
from backend.app.database import SessionLocal
from backend.app.main import app
from backend.app.models import AuditLog, DatasetImport, Question, User

client = TestClient(app)


@pytest.fixture
def step3b_admin_headers():
    db = SessionLocal()
    email = f"step3b_admin_{uuid.uuid4().hex[:8]}@example.com"
    u = User(email=email, hashed_password=hash_password("Step3bAdmin#123"), is_admin=True, is_active=True)
    db.add(u)
    db.commit()
    db.refresh(u)
    uid = u.id
    db.close()

    token = create_access_token({"sub": str(uid), "email": email})
    yield {"Authorization": f"Bearer {token}", "X-Admin-Id": str(uid)}

    with SessionLocal() as cleanup:
        cleanup.query(AuditLog).filter(AuditLog.admin_user_id == uid).delete(synchronize_session=False)
        cleanup.query(User).filter(User.id == uid).delete(synchronize_session=False)
        cleanup.commit()


def test_admin_questions_add_edit_suggest_duplicate_and_export(step3b_admin_headers):
    headers = {"Authorization": step3b_admin_headers["Authorization"]}
    created_q_id = None
    unique_token = uuid.uuid4().hex[:10]
    q_text = f"Explain how quantum entanglement teleportation protocol {unique_token} works in distributed ledgers?"
    ref_text = f"Quantum entanglement protocol {unique_token} pairs qubits across nodes using Bell state measurement and classical channels."

    try:
        # 1. Suggest category & difficulty via trained classifiers
        sugg = client.post(
            "/api/admin/questions/suggest",
            json={"question_text": q_text, "reference_answer": ref_text},
            headers=headers,
        )
        assert sugg.status_code == 200, sugg.text
        s_data = sugg.json()
        assert isinstance(s_data["suggested_category"], str) and len(s_data["suggested_category"]) > 0
        assert s_data["suggested_difficulty"] in {"Easy", "Medium", "Hard"}

        # 2. Add question
        add_res = client.post(
            "/api/admin/questions",
            json={
                "question_text": q_text,
                "reference_answer": ref_text,
                "category": s_data["suggested_category"],
                "difficulty": "Hard",
                "role": "Backend Developer",
                "keywords": "Quantum, Distributed Systems",
                "label_source": "ml_suggested_admin_confirmed",
            },
            headers=headers,
        )
        assert add_res.status_code == 201, add_res.text
        q_item = add_res.json()
        created_q_id = q_item["id"]
        assert q_item["label_source"] == "ml_suggested_admin_confirmed"

        # 3. Near-duplicate rejection (TF-IDF >= 0.85)
        dup_res = client.post(
            "/api/admin/questions",
            json={
                "question_text": q_text,
                "reference_answer": ref_text,
                "category": "Technical",
                "difficulty": "Hard",
            },
            headers=headers,
        )
        assert dup_res.status_code == 409

        # 4. Edit question + toggle active
        upd_res = client.put(
            f"/api/admin/questions/{created_q_id}",
            json={"difficulty": "Medium", "keywords": "Quantum, Networking"},
            headers=headers,
        )
        assert upd_res.status_code == 200, upd_res.text
        assert upd_res.json()["difficulty"] == "Medium"

        # 5. List with skill filter & sort + per-question stats
        lst_res = client.get(
            "/api/admin/questions",
            params={"skill": "Quantum", "sort": "id_desc", "search": unique_token},
            headers=headers,
        )
        assert lst_res.status_code == 200
        assert lst_res.json()["total_count"] >= 1
        assert "times_asked" in lst_res.json()["questions"][0]

        # 6. Export CSV
        exp_res = client.get("/api/admin/questions/export", params={"active_only": True}, headers=headers)
        assert exp_res.status_code == 200
        assert "question,answer,category" in exp_res.text.splitlines()[0]
    finally:
        if created_q_id:
            with SessionLocal() as cleanup:
                cleanup.query(Question).filter(Question.id == created_q_id).delete(synchronize_session=False)
                cleanup.commit()


def test_admin_bulk_import_preview_and_idempotency(step3b_admin_headers):
    headers = {"Authorization": step3b_admin_headers["Authorization"]}
    tok = uuid.uuid4().hex[:10]
    csv_body = (
        "question,answer,skill,role,difficulty,category\n"
        f"\"Explain idiosyncratic protocol {tok} for streaming consensus?\",\"It uses deterministic state machines and bounded retries for {tok}.\",Python,Backend Developer,Medium,Technical\n"
    ).encode("utf-8")

    imp_key = None
    try:
        # 1. Dry-run preview
        prev = client.post(
            "/api/admin/datasets/import",
            data={"default_type": "technical", "dry_run": "true"},
            files={"file": (f"imp_{tok}.csv", io.BytesIO(csv_body), "text/csv")},
            headers=headers,
        )
        assert prev.status_code == 200, prev.text
        assert prev.json()["status"] == "preview"
        assert prev.json()["would_import"] == 1

        # 2. Actual import
        imp1 = client.post(
            "/api/admin/datasets/import",
            data={"default_type": "technical", "dry_run": "false"},
            files={"file": (f"imp_{tok}.csv", io.BytesIO(csv_body), "text/csv")},
            headers=headers,
        )
        assert imp1.status_code == 200, imp1.text
        d1 = imp1.json()
        imp_key = d1["import_key"]
        assert d1["rows_imported"] == 1

        # 3. Re-import same CSV -> idempotent (0 imported)
        imp2 = client.post(
            "/api/admin/datasets/import",
            data={"default_type": "technical", "dry_run": "false"},
            files={"file": (f"imp_{tok}.csv", io.BytesIO(csv_body), "text/csv")},
            headers=headers,
        )
        assert imp2.status_code == 200, imp2.text
        d2 = imp2.json()
        assert d2["rows_imported"] == 0
        assert d2["status"] == "unchanged"
    finally:
        with SessionLocal() as cleanup:
            cleanup.query(Question).filter(Question.question_text.ilike(f"%{tok}%")).delete(synchronize_session=False)
            if imp_key:
                cleanup.query(DatasetImport).filter(DatasetImport.import_key == imp_key).delete(synchronize_session=False)
            cleanup.commit()


def test_admin_question_bank_health(step3b_admin_headers):
    headers = {"Authorization": step3b_admin_headers["Authorization"]}
    res = client.get("/api/admin/questions/health", headers=headers)
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["active_questions"] > 0
    assert data["recommended_min_pool"] == 30
    assert isinstance(data["category_x_difficulty"], dict)
    assert isinstance(data["small_pool_warnings"], list)
    assert isinstance(data["skills_below_20"], list)
    # Priority skills appear first among <20 skills
    below_priority = [x["skill"] for x in data["skills_below_20"] if x.get("priority")]
    if below_priority:
        assert data["skills_below_20"][0]["priority"] is True
