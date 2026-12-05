# AI Interview Analyzer

A full-stack **Technical Interview Practice & Evaluation Platform** built with **FastAPI**, **SQLAlchemy**, **MySQL / SQLite**, **Vanilla JavaScript**, **scikit-learn**, **Sentence Transformers (`all-MiniLM-L6-v2`)**, and **`faster-whisper`** local speech-to-text.

---

## Key Features

- **Technical-Only Hugging Face Question Bank (`2,810` Active Questions):** Built from 3 audited Hugging Face datasets (`Vineeshsuiii/Software_Engineering_interview_datasets`, `shimogerald/interview-coach-dataset` [MIT], `juasdexter/interview_questions` [Apache-2.0]) after removing `354` duplicates (`>= 0.85` TF-IDF cosine) and `6` empty-answer rows (`data/audit/question_audit.csv`).
- **Rule-Based Taxonomy (`config/taxonomy_rules.yaml`):** Maps all questions into 10 technical domains and the single official 6-role list (`Software Engineer`, `Backend Developer`, `DevOps Engineer`, `Data Scientist`, `Full Stack Developer`, `Frontend Developer`).
- **Difficulty-Balanced & Diverse Selection:** Uses `config/difficulty_mix.yaml`, Maximal Marginal Relevance (`MMR`, $\lambda = 0.7$) for topic diversity (`51.75%` redundancy reduction over Top-K), and per-user no-repeat history.
- **Semantic Answer Evaluation (`all-MiniLM-L6-v2`):** Scores candidate answers (`0–100`, `Full >= 0.85`, `Partial 0.60–0.85`, `Low < 0.60`) with **7 anti-gaming guards** and a `"Fallback: Heuristic Mode"` badge if offline.
- **Difficulty Classifier (`Logistic Regression`, `C=8.0`):** Trained inside a leakage-free `TfidfVectorizer(1,2-gram, max_features=8000)` `Pipeline` (`1,977 / 418 / 415` split, `seed=42`) on rule-based `weak_difficulty` labels (`85.30%` test accuracy, `0.7808` Macro-F1, `0.9463` ROC-AUC).
- **Local Speech-to-Text & Device Check:** Mandatory microphone/camera readiness check and local `faster-whisper` (`CPU int8`) transcription.
- **Admin Governance & Audit Logs:** Live MySQL metrics, Question Bank CRUD, Interview Records inspection, ML Model version management, and `audit_log` tracking.

---

## Prerequisites & Installation

Tested on **Python 3.11** (Windows PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -r requirements-ml.txt
```

Optional for audio decoding (`faster-whisper`):
```powershell
winget install Gyan.FFmpeg
```

Configure `.env` from `.env.example` with your MySQL credentials (`DATABASE_URL`) and JWT secret.

---

## Running the Application

Start the FastAPI backend + static frontend:
```powershell
.\venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in your browser. See [`USER_GUIDE.md`](USER_GUIDE.md) for candidate and administrator steps.

---

## Verification & Reproducibility

```powershell
# 1. Frontend JS syntax check
node --check frontend/script.js

# 2. Full automated test suite (136 tests)
.\venv\Scripts\python.exe -m pytest -q

# 3. Live DB vs reports/metrics.json consistency check
.\venv\Scripts\python.exe scripts/consistency_check.py

# 4. Final DOCX/PDF report build & automated verification
.\venv\Scripts\python.exe scripts/phase8_build_docx_report.py
.\venv\Scripts\python.exe scripts/verify_final_report.py
```

All experimental metrics are stored in [`reports/metrics.json`](reports/metrics.json). See [`viva_questions.md`](viva_questions.md) for technical Q&A and [`reports/bug_log.md`](reports/bug_log.md) for QA fixes.
# ai-Interview-Analyzer
# ai-Interview-Analyzer
