# User Guide — AI Interview Analyzer

## 1. Quick Start
1. Activate the Python environment and start the FastAPI server:
   ```powershell
   .\venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
   ```
2. Open `http://127.0.0.1:8000` in Chrome or Edge.
3. Sign in with your candidate or administrator account (or register a new account).

## 2. Candidate Workflow (Technical Practice)
1. **Profile & Resume (Optional):** Upload a PDF/DOCX resume or select your target **Role** (6 official technical roles) and **Skills**.
2. **Interview Setup:** Choose your **Experience Level** (`Entry`, `Mid`, `Senior`), **Difficulty** (`Easy`, `Medium`, `Hard`), and **Question Count** (`5`, `10`, or `15`).
3. **Hardware Readiness Check:** Test your microphone (and optional camera, or select audio-only mode) before starting.
4. **Live Practice & Semantic Evaluation:**
   - Read each question and record your spoken answer (transcribed locally via `faster-whisper`) or type your answer.
   - Click **Submit Answer** to see your **Semantic Score (MiniLM)** (`0–100`), band (`Full`, `Partial`, `Low`), strengths, missing concepts, and improvement tips.
5. **Session Report:** Review your overall session score, per-question breakdown, and past interview history.

## 3. Administrator Workflow
1. Sign in with an Admin account and click **Admin Panel**.
2. **Overview & Analytics:** View live MySQL counts (total users, active sessions, average semantic score, and active questions).
3. **Question Bank & Bank Health:** Filter, inspect, add, or deactivate (`is_active=0`) technical questions.
4. **Interview Records:** Inspect completed or skipped sessions and answer-level scores.
5. **ML Models & Audit Log:** View the active difficulty classifier (`Logistic Regression`), training run history, and recorded admin audit logs.
