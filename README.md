# AI Interview Analyzer — Production Platform

An enterprise-grade, reproducible technical interview evaluation platform combining faster-whisper speech recognition, SentenceTransformer feature extraction, locally trained scikit-learn ML models (`topic_classifier.joblib`, `answer_scorer.joblib`), MediaPipe FaceMesh vision telemetry, speech fluency analysis, candidate personalization, and MySQL/SQLite dual-engine persistence.

Strictly adheres to **zero generative AI / LLM usage**: every question and reference answer originates verbatim from verified dataset files, and scoring is governed by trained statistical models and transparent domain rubrics.

For full empirical evaluation metrics, sample sizes ($n$), 95% bootstrap confidence intervals, and limitations, refer to the [Model & Evaluation Statement](ml/evaluation/MODEL_STATEMENT.md).

---

## Architecture Overview

```
                          ┌───────────────────────────┐
                          │   Frontend (Vanilla JS)   │
                          │   Stitch Design System    │
                          └─────────────┬─────────────┘
                                        │
                                        ▼
                          ┌───────────────────────────┐
                          │   FastAPI Backend Server  │
                          │  (Auth, Profile, Scoring) │
                          └─────────────┬─────────────┘
                                        │
       ┌────────────────────────────────┼────────────────────────────────┐
       │                                │                                │
       ▼                                ▼                                ▼
┌───────────────┐              ┌─────────────────┐             ┌───────────────────┐
│  Whisper ASR  │              │ ML & NLP Engine │             │  MediaPipe Vision │
│ Audio Speech  │              │ (Topic + Scorer │             │ FaceMesh Landmark │
│ to Text (CT2) │              │  + SentenceTr)  │             │   Pose Tracking   │
└───────────────┘              └─────────────────┘             └───────────────────┘
                                        │
                                        ▼
                          ┌───────────────────────────┐
                          │    MySQL / SQLite DB      │
                          │  (users, user_profiles,   │
                          │  interviews, results)     │
                          └───────────────────────────┘
```

---

## Prerequisites & Installation

### 1. Python Environment
- Requires **Python 3.10+** (tested on Python 3.11).
```powershell
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install core dependencies
pip install -r requirements.txt
pip install -r requirements-ml.txt
```

### 2. Audio Processing (ffmpeg)
Whisper relies on `ffmpeg` to decode audio containers (WebM, OGG, WAV).
- **Windows (winget):**
  ```powershell
  winget install Gyan.FFmpeg
  ```
- **macOS (Homebrew):**
  ```bash
  brew install ffmpeg
  ```
- **Linux (Debian/Ubuntu):**
  ```bash
  sudo apt update && sudo apt install ffmpeg
  ```
Ensure `ffmpeg` is accessible in your system `PATH` (`ffmpeg -version`).

### 3. PDF Generator Runtime (GTK3 for WeasyPrint)
WeasyPrint requires Cairo, Pango, and GDK-Pixbuf to render PDF reports.
- **Windows:** Install [GTK3 for Windows](https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases) or ensure the GTK3 `bin` folder is added to `PATH`.
- **macOS:** `brew install pango gdk-pixbuf cairo libffi`
- **Linux:** `sudo apt install libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0`

---

## Whisper STT Configuration

Speech-to-text uses `faster-whisper` (CTranslate2 backend) loaded once at module initialization as a singleton. Configure via environment variables in `.env`:

| Variable | Default | Description | Recommended Machine Specs |
|---|---|---|---|
| `WHISPER_MODEL` | `small` | Faster-Whisper model size (~460 MB download). Set to `base` (~140 MB download) on low-RAM machines. | `small`: ≥ 2 GB free RAM<br>`base`: ≥ 1 GB free RAM |
| `WHISPER_LANGUAGE` | `en` | Transcription language code. | `en` for English interviews |

### Deterministic Decoding & Hallucination Guard
- **Deterministic:** Decodes with `temperature=0.0`, `condition_on_previous_text=False`, and `fp16=False` (quantized to `int8` on CPU).
- **Technical Vocabulary Injection:** The frontend passes candidate resume skills and question skills to the backend; Whisper injects them via `initial_prompt="Technical interview answer. Terms: ..."` to avoid misspelling acronyms (e.g. FastAPI, Kubernetes, PostgreSQL, Kafka).
- **Hallucination Guard:** Drops segments with `no_speech_prob > 0.6` and `avg_logprob < -1.0`. Silent recordings return `{"status": "no_speech", "speech_detected": false}` with prompt: *"No speech detected — please check your mic and try again."*
- **Candidate Editing:** The editable transcript review card allows candidates to fix misrecognitions prior to scoring.

---

## Dataset & ML Pipeline

### 1. Skill Coverage Audit
Evaluate skills in `backend/app/services/resume_parser.py` against active dataset questions:
```powershell
python tools/coverage_report.py
```
Outputs `coverage_report.csv` and categorized tables.

### 2. External Dataset Import
Add CSV or JSON question files to `ml/datasets/external/` with `question` and `answer` columns, then run:
```powershell
# Dry-run validation
python database/import_external_dataset.py --dry-run

# Execute idempotent ingestion
python database/import_external_dataset.py
```

### 3. ML Pipeline Execution
Run the end-to-end ML training and evaluation suite (Phases A–F):
```powershell
python -m ml.ml_pipeline.run_all
```
This script:
1. Validates disjoint question splits (`train` $n=1,011$, `val` $n=253$, `test` $n=542$).
2. Trains **Model 1 (Topic Classifier)**: Multi-label SGDClassifier on technical questions.
3. Evaluates **Model 2 (Question Ranker)**: BM25 + cosine similarity with softmax temperature $\tau=0.7$.
4. Trains **Model 3 (Answer Scorer)**: GradientBoostingClassifier on 8 non-leaked features, evaluating against test set ($n=2,168$ pairs, Accuracy 0.9968, Macro F1 0.9968, Spearman 0.9934).
5. Auto-generates `ml/evaluation/MODEL_STATEMENT.md`.

---

## API Endpoints Reference

All endpoints are available under the `/api` prefix (with legacy root aliases supported).

| Category | Method | Endpoint | Description | Auth Required |
|---|---|---|---|:---:|
| **Health** | `GET` | `/api/health` | Health check endpoint | No |
| **Auth** | `POST` | `/api/auth/register` | Register new user account | No |
| **Auth** | `POST` | `/api/auth/login` | Login and obtain JWT access token | No |
| **Auth** | `GET` | `/api/auth/me` | Fetch authenticated user info | Yes |
| **Profile** | `GET` | `/api/profile` | Retrieve candidate profile | Yes |
| **Profile** | `POST` | `/api/profile` | Update profile attributes and skills | Yes |
| **Profile** | `POST` | `/api/profile/resume` | Upload and parse candidate resume | Yes |
| **Questions** | `GET` | `/api/interview/questions` | Query active questions (omits reference answers) | Optional |
| **Questions** | `POST` | `/api/interview/questions` | Personalized questions via candidate skills (omits reference answers) | Optional |
| **Speech** | `POST` | `/api/transcribe-audio` | Decoupled audio transcription with hallucination guard | No |
| **Scoring** | `POST` | `/api/evaluate-answer` | Evaluates submitted answer via Model 3 & ground-truth rubric | No |
| **Report** | `POST` | `/api/interview/reference-answers` | Batch fetch reference answers solely for completed report (max 20) | No |
| **Interviews**| `POST` | `/api/interviews` | Save completed interview session | Yes |
| **Interviews**| `GET` | `/api/interviews` | List authenticated candidate's interviews | Yes |
| **Interviews**| `GET` | `/api/interviews/{id}` | Structured executive assessment report | Yes |
| **Interviews**| `GET` | `/api/interviews/{id}/pdf` | Download WeasyPrint PDF report | Yes |
| **Admin** | `GET` | `/api/admin/system/health` | Inspect ML models, DB latency, and system status | Yes (Admin) |
| **Admin** | `GET` | `/api/admin/users` | List candidates and metrics | Yes (Admin) |
| **Admin** | `GET` | `/api/admin/interviews` | Audit platform interview records | Yes (Admin) |
| **Admin** | `GET` | `/api/admin/questions` | Inspect question bank and source datasets | Yes (Admin) |

---

## Running the Application

### 1. Database
The system connects to MySQL by default (`DB_HOST=127.0.0.1`, `DB_PORT=3306`, `DB_NAME=ai_interview_analyzer`). If MySQL is not running, set `DB_FALLBACK_SQLITE=true` to automatically use local SQLite (`database/interview_analyzer.db`).

### 2. Start Backend API
```powershell
$env:PYTHONPATH="."
.\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Start Frontend Client
```powershell
python -m http.server 5500 --directory frontend
```
Navigate to `http://localhost:5500` in your web browser.

### 4. Running Test Suite
Execute the full test suite (90 tests across all modules):
```powershell
.\venv\Scripts\python.exe -m pytest -q
```

---

## Honest Limitations

1. **No Generative AI or LLMs:** Questions, reference answers, and feedback do not come from ChatGPT, Gemini, Claude, or Ollama. All questions originate verbatim from vetted dataset files.
2. **Behavioral Mode Limitation:** The dataset contains technical questions only. Behavioral questions are not synthesized; the platform serves technical questions with an explicit notice.
3. **Spoken Correctness in Spontaneous Speech (`not measured`):** Model 3 was evaluated on complete, truncated, and off-topic pairs. Verifying nuances of natural human spoken grammar requires an empirical ground truth dataset in `ml/datasets/external/graded_answers.csv`.
4. **Resume Parser Evaluation (`not measured`):** The regex/taxonomy parser handles standard resume formats, but precision/recall against labeled human resumes remains unmeasured until `ml/datasets/external/resumes_labeled/` is provided.
5. **Difficulty Ratings:** Processed CSV datasets do not provide calibrated difficulty ratings; questions are matched primarily on technical skill alignment rather than difficulty tiers.

See [ml/evaluation/MODEL_STATEMENT.md](ml/evaluation/MODEL_STATEMENT.md) for complete evaluation metrics, error analyses, and reproducibility parameters.
