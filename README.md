# AI Interview Analyzer — Production Platform

An AI-powered technical interview evaluation platform combining faster-whisper voice transcription, SentenceTransformer semantic feature extraction, locally trained scikit-learn ML models (`topic_classifier.joblib`, `answer_scorer.joblib`), MediaPipe FaceMesh computer vision tracking, speech fluency analysis, candidate profile personalization, and MySQL/SQLite database persistence.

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
│ Whisper AI    │              │ ML & NLP Engine │             │  MediaPipe Vision │
│ Audio Speech  │              │ (Topic + Scorer │             │ FaceMesh Landmark │
│ to Text       │              │  + SentenceTr)  │             │   Pose Tracking   │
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

## Key Features

1. **User Authentication & Authorization**:
   - `bcrypt` password hashing and PyJWT bearer token management.
   - User ownership isolation (`GET /interviews` returns only logged-in user's interviews).

2. **Candidate Profile & ML-Powered Question Personalization**:
   - Stores candidate target role, experience level, years of experience, technical skills, programming languages, projects, and resume text.
   - **Model 1 (Topic Classifier)** & **Model 2 (Resume-to-Question Ranker)**: Ranks active technical questions against candidate skills (projects/experience skills weighted 1.5x) and samples using softmax temperature ($\tau = 0.7$) with round-robin skill coverage and session recency exclusion.
   - **No Generative AI:** All questions and reference answers originate verbatim from deduplicated dataset files.

3. **Multi-Modal AI Scoring Pipeline**:
   - **Speech-to-Text**: Whisper model transcribes spoken answers.
   - **Model 3 (Answer Scorer)**: Dataset-trained GradientBoostingClassifier (`ml/models/answer_scorer.joblib`) predicting probability-weighted expected grades (0–100) from non-leaked multi-criteria features (cosine similarity, concept recall, keyword recall, length ratio, question-answer similarity, and TF-IDF overlap).
   - **Speech Analysis**: Measures words per minute (WPM), filler word breakdown, pause detection, and communication fluency.
   - **Computer Vision**: MediaPipe FaceMesh processes live webcam frames for face presence, head direction (Center/Left/Right/Up/Down), and camera visual attention percentage.

4. **Stitch Design UI**:
   - Deep Obsidian Slate theme with modern typography, glassmorphism top navbar, and responsive view layouts.

---

## How to Run

### 1. Start XAMPP MySQL
Ensure XAMPP MySQL server is active on `localhost:3306` with database `ai_interview_analyzer`.

### 2. Start Backend API Server
```powershell
$env:PYTHONPATH="."
.\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Start Frontend Web Server
```powershell
python -m http.server 5500 --directory frontend
```

### 4. Open in Browser
Open `http://localhost:5500` or open `frontend/index.html` directly in your browser.

---

## Test Verification

Run the master automated verification suite:
```powershell
$env:PYTHONPATH="."
.\venv\Scripts\python.exe -u C:\Users\Sumit\.gemini\antigravity-ide\brain\d14a9669-ba8f-43e7-86fc-e777ba10b962\scratch\audit_and_test_all.py
```
# ai_interview
# ai_interview
