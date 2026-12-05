# AI Interview Analyzer — Regenerated ML Project Documentation & Technical Analysis Report

**System:** AI Interview Analyzer (FastAPI + MySQL 8.0 / SQLite + SentenceTransformer + Scikit-Learn / LightGBM + Faster-Whisper + MediaPipe FaceMesh)  
**Documentation Revision:** Updated Post-ML-Engine Upgrade (Verified Against Live Codebase & Artifacts)  
**Authors:** Gounder Sumit N & Khatri Kanniya — BCA (Honours), Navgujarat BCA College, Gandhinagar (Affiliated to Gujarat University)

---

## Executive Summary & Core Architecture

**AI Interview Analyzer** is an end-to-end automated technical and behavioral interview evaluation platform built without generative AI or paid LLM APIs during live interviews. Every question served in live interviews comes strictly from dataset files stored in MySQL/SQLite, and every score is computed deterministically via local ML models and transparent rubrics.

### What Changed in the Latest Project Revision
1. **Clean Unified Question Dataset (`1,839` Questions):** Merged the internal `1,806` technical QA baseline with `50` real STAR-structured behavioral Q&As sourced from `ashishps1/awesome-behavioral-interviews` (License: `GPL-3.0`), deduplicating `17` near-duplicates (`TF-IDF cosine >= 0.85`) **before** splitting (`train = 1,287`, `val = 276`, `test = 276`).
2. **Difficulty & Category Classifiers (`models/*.joblib`):** Trained and compared 5 ML families (Logistic Regression, Linear SVM, Random Forest, XGBoost, LightGBM) via 5-fold Stratified CV + SMOTE/class-weighting (`LightGBM` for weak-labeled Difficulty: Test Macro F1 = `0.8767`, Acc = `87.68%`; `Logistic Regression` for Category: Test Macro F1 = `1.0000`, Acc = `100.00%` on `n_test = 276`).
3. **Personalized ML Question Selection Engine (`ml/ml_pipeline/question_selector.py`):** Replaced static sampling with `(experience_level × difficulty)` quota allocation, `Technical`/`Behavioral`/`Mixed` (`60/40`) type filtering, cosine relevance ranking + Maximal Marginal Relevance (`lambda = 0.70`) topic diversity, `user_question_history` non-repetition + `exposure_count` prioritization, Easy → Medium → Hard pacing, and adaptive runtime difficulty progression.
4. **Non-Leaking Answer Scorer & Behavioral STAR Evaluator (`backend/app/evaluator.py`):** Uses `GradientBoostingClassifier` (`ml/models/answer_scorer.joblib`, 8 non-leaked features) + semantic similarity (`all-MiniLM-L6-v2`) + Rules A–H + NLI contradiction detection + STAR (`Situation`, `Task`, `Action`, `Result`) detection on behavioral questions.
5. **Expanded Schema & APIs (`6` Tables, `100` Tests):** Added `user_question_history` as the 6th ORM table in `backend/app/models.py`, added `POST /api/interview/generate`, `POST /api/interview/evaluate`, `GET /api/interview/result/{session_id}`, `GET /api/ml/metrics`, fixed the `#setup-role-select` dropdown with resume role auto-detection, added an **ML Metrics** dashboard view, and expanded the test suite to **100 passing pytest tests** across **14 test modules**.

---

## 1. End-to-End Application & ML System Architecture

### 1.1 Candidate Workflow (Verified Against UI & API)
1. **Setup & Profile Config (`/start-interview`):** Candidate configures target role (with automatic role inference from uploaded `.pdf`/`.docx`/`.txt` resume skills via `inferRoleFromResume`), experience level, interview type (`Technical`, `Behavioral`, `Mixed`), mode (`Video`/`Audio`), difficulty, and count. Frontend calls `POST /api/interview/generate`, generating a unique `session_id` and recording selected question IDs into `user_question_history`.
2. **Pre-Flight Hardware Check (`/device-check`):** Browser verifies WebRTC microphone audio level and webcam stream readiness before live recording starts.
3. **Live Multimodal Recording (`/interview`):** Candidate speaks each answer (`MediaRecorder` WAV/WebM audio chunks) while MediaPipe FaceMesh runs purely in client-side WebAssembly/JavaScript tracking `478` 3D facial landmarks without uploading raw webcam video.
4. **ASR Speech-to-Text (`POST /api/transcribe-audio`):** `faster-whisper` (`small` or `base`, CTranslate2 `int8`) transcribes audio locally with domain-skill `initial_prompt` injection and hallucination guards (`no_speech_prob > 0.6`, `avg_logprob < -1.0`), followed by `SpeechAnalyzer` computing WPM, filler counts, pauses, fluency, conciseness, and `communication_score`.
5. **Answer Evaluation (`POST /api/interview/evaluate`):** Server retrieves canonical `reference_answer` from MySQL/SQLite by `question_id`, scores technical answers via `AnswerEvaluator` (`answer_scorer.joblib` + Rules A–H + `ContradictionDetector`) or behavioral answers via `_evaluate_behavioral` (STAR + semantic), logs the score to `user_question_history`, computes `adaptive_difficulty`, and returns structured feedback + post-submission `ideal_answer`.
6. **Final Report Dashboard & PDF Export (`/results`, `GET /api/interview/result/{session_id}`, `GET /api/interviews/{id}/pdf`):** Computes session `overall_score` (mean across session questions), `communication_score`, per-skill breakdown, and exports WeasyPrint PDF dossiers.

### 1.2 Privacy & External API Scope
- **Live Interview Flow:** Completely local/private (no calls to Gemini, OpenAI, or external cloud LLMs). SentenceTransformer (`all-MiniLM-L6-v2`) and Faster-Whisper run locally with `local_files_only=True` fallback.
- **Optional Helper Module (`backend/app/services/llm_provider.py`):** Defines optional `GeminiProvider` and `OpenAIProvider` classes triggered **only** if `GEMINI_API_KEY` or `OPENAI_API_KEY` environment variables are explicitly configured and invoked. No production FastAPI router in `backend/` imports `llm_provider`; its 4 pytest tests (`tests/test_provider_integration.py`) use mocked environment variables.

---

## 2. Database Entity-Relationship Schema (Actual `backend/app/models.py`)

Contrary to legacy diagrams showing 5 tables or nonexistent `audit_logs` / `feedback` / `user_answers` tables, the live SQLAlchemy ORM (`backend/app/models.py`) defines **exactly 6 relational tables** in MySQL 8.0 (port `3307`) / SQLite fallback:

| # | Table Name | Key Columns & Types | Relationships |
|---:|---|---|---|
| 1 | `users` | `id` (PK), `email` (Unique), `hashed_password`, `full_name`, `is_admin`, `created_at` | `1:N` → `interviews`, `1:1` → `user_profiles` |
| 2 | `user_profiles` | `id` (PK), `user_id` (Unique FK → `users.id`), `name`, `education`, `college`, `experience_type`, `years_of_experience`, `target_role`, `skills`, `programming_languages`, `projects`, `resume_text`, `resume_filename`, `parsed_resume` (JSON), `job_description`, `interview_difficulty`, `avatar_url`, `created_at`, `updated_at` | `1:1` ← `users` |
| 3 | `interviews` | `id` (PK), `user_id` (FK → `users.id`), `resume_filename`, `parsed_resume` (JSON), `created_at`, `completed_at`, `duration_seconds`, `overall_score`, `questions_answered`, `questions_skipped`, `target_role`, `experience_level`, `technical_score`, `communication_score` | `1:N` → `question_results` |
| 4 | `question_results` | `id` (PK), `interview_id` (FK → `interviews.id`), `question_number`, `question`, `reference_answer`, `transcript`, `final_score`, `semantic_similarity`, `relevance_score`, `concept_coverage`, `completeness`, `communication_score`, `ai_feedback`, `strengths` (JSON), `areas_for_improvement` (JSON), `speech_analysis` (JSON), `visual_analysis` (JSON), `evaluation_spec` (JSON), `correct_concepts` (JSON), `missing_concepts` (JSON), `incorrect_claims` (JSON), `rubric_scores` (JSON), `attempt_count` | `N:1` ← `interviews` |
| 5 | `questions` | `id` (PK), `source_id` (Unique), `question_text`, `reference_answer`, `skill`, `role`, `difficulty`, `category`, `interview_type`, `is_weak_label`, `exposure_count`, `source_dataset`, `source_version`, `is_active`, `created_at`, `updated_at` | Referenced by `user_question_history` |
| 6 | `user_question_history` | `id` (PK), `user_id` (Nullable FK → `users.id`), `question_id` (FK → `questions.id`), `session_id`, `asked_at`, `score` | Tracks non-repetition & session scores |

> **Audit Note:** There is **no** separate `audit_logs` / `system_audit_logs` table; `/api/admin/interviews/{id}` inspects stored `Interview` and `QuestionResult` records directly.

---

## 3. Part A — Syllabus Classification, Leakage Ablation & Unsupervised Clustering

### 3.1 Dataset Partition & Verified Class Balance (`ml/datasets/processed/*.csv`)
Total academic classification dataset = **`1,806`** records (split via `train_processed.csv`, `val_processed.csv`, `test_processed.csv`). Provisional target label rule: `Proficient (1)` if `semantic_similarity >= 0.70` and `word_count >= 20`, else `Needs Improvement (0)`.

| Split | File | Total (`n`) | Needs Improvement (`0`) | Proficient (`1`) | Share (`0` / `1`) |
|---|---|---:|---:|---:|---|
| Train | `train_processed.csv` | `1,264` | `1,085` | `179` | **`85.84%` / `14.16%`** |
| Validation | `val_processed.csv` | `270` | `232` | `38` | **`85.93%` / `14.07%`** |
| Test | `test_processed.csv` | `272` | `231` | `41` | **`84.93%` / `15.07%`** |

### 3.2 NLP Preprocessing & Feature Extraction Truth
- **Academic Pipeline (`ml/prepare_academic_dataset.py`):** Applies `clean_text()` (whitespace/tab/newline collapsing) and extracts 5 features: `semantic_similarity` (computed from precomputed `all-MiniLM-L6-v2` embeddings on **un-cleaned/raw text**, *not* stopword-stripped text), `lexical_overlap` (Jaccard overlap on word tokens without stopword removal), `word_count`, `unique_word_ratio`, `avg_word_length`. Fit `StandardScaler` on Train (`1,264`) only.
- **Stopwords (`ml/rubric_utils.py`, `nlp/answer_analyzer.py`):** Custom Python `STOP_WORDS` set (does **not** use spaCy) removes common functional words—including **`"no"`, `"nor"`, `"not"`, `"don't"`, `"cannot"`**—during *keyword/concept token extraction only* (`extract_concepts`, `extract_key_concepts`). Crucially, **embeddings (`SentenceTransformer`) and `ContradictionDetector` negation checks always run on raw, un-stripped text**, so negation semantics are preserved before embedding/NLI comparison.

### 3.3 Experiment A (Full 5 Features) vs. Experiment B (3 Ablated Features, `n_test = 272`)
Measured directly from `ml/evaluation/test_results.csv` and `ml/evaluation/classification_reports.txt`:

#### Experiment A — Full 5 Features (`semantic_similarity`, `lexical_overlap`, `word_count`, `unique_word_ratio`, `avg_word_length`)
| Model | Test Acc | Macro F1 | ROC-AUC | PR-AUC | Class `0` P / R / F1 (`n=231`) | Class `1` P / R / F1 (`n=41`) | Confusion Matrix `[[TN, FP], [FN, TP]]` |
|---|---:|---:|---:|---:|---|---|---|
| Baseline (Dummy) | `0.8493` | `0.4592` | `0.5000` | `0.1507` | `0.8493 / 1.0000 / 0.9185` | `0.0000 / 0.0000 / 0.0000` | `[[231, 0], [41, 0]]` |
| **KNN (`k=9, uniform, manhattan`)** | `0.9596` | `0.9202` | `0.9906` | `0.9341` | `0.9741 / 0.9784 / 0.9762` | `0.8750 / 0.8537 / 0.8642` | `[[226, 5], [6, 35]]` |
| **SVM (`rbf, C=10.0`)** | `0.9706` | `0.9374` | `0.9984` | `0.9907` | `0.9665 / 1.0000 / 0.9830` | **`1.0000 / 0.8049 / 0.8919`** | **`[[231, 0], [8, 33]]`** |
| **Decision Tree (`max_depth=3`)** | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `1.0000 / 1.0000 / 1.0000` | `1.0000 / 1.0000 / 1.0000` | `[[231, 0], [0, 41]]` |

> **Diagnostic Correction:** SVM achieved `1.0000` *Precision* on `Proficient (1)` (`FP = 0`: no weak answers falsely passed), **not** "zero false rejections". Its recall on `Proficient (1)` was `0.8049` (`33/41`), meaning **8 proficient answers were rejected (`FN = 8`)**.

#### Experiment B — Feature Ablation (`lexical_overlap`, `unique_word_ratio`, `avg_word_length` Only)
| Model | Val Macro F1 | Test Acc | Test Macro F1 | ROC-AUC | PR-AUC | Class `1` P / R / F1 |
|---|---:|---:|---:|---:|---:|---|
| Baseline (Dummy) | `0.4622` | `0.8493` | `0.4592` | `0.5000` | `0.1507` | `0.0000 / 0.0000 / 0.0000` |
| **KNN Classifier** | `0.6855` | `0.8309` | **`0.5422`** | `0.6603` | `0.2310` | `0.3333 / 0.1220 / 0.1786` |
| **SVM Classifier** | `0.6069` | `0.6471` | **`0.5582`** | `0.6989` | `0.2790` | `0.2477 / 0.6585 / 0.3600` |
| **Decision Tree** | `0.7602` | `0.8603` | **`0.6959`** | `0.7330` | `0.4420` | `0.5484 / 0.4146 / 0.4722` |

### 3.4 Unsupervised K-Means Clustering (`K = 3`, `ml/clustering/kmeans_analysis.py`)
Fit strictly on `1,264` scaled training records (`academic_scaler.pkl`), predicting on Val (`270`) and Test (`272`). Silhouette Score = **`0.2311`** (`0.231076`), Inertia = `3831.5595`:
- **Cluster 0 (`323`, `25.55%`):** Detailed/Elaborate (`word_count` mean = `20.03`, `semantic_similarity` mean = **`0.7175`**, `avg_word_length` = `5.53`).
- **Cluster 1 (`325`, `25.71%`):** Weak/Divergent (`word_count` mean = `15.35`, `semantic_similarity` mean = **`0.4483`**, `lexical_overlap` = `0.0391`).
- **Cluster 2 (`616`, `48.73%`):** Concise Technical (`word_count` mean = `17.20`, `semantic_similarity` mean = **`0.7170`**, `avg_word_length` = **`6.83`**, `unique_word_ratio` = `0.9702`).
  *(Note: `0.7175` vs `0.7170` round to `0.718` vs `0.717` at 3 decimals.)*

---

## 4. Question Engine Classifiers & Selection Pipeline (New Architecture)

### 4.1 Unified Dataset Deduplication & Split (`ml/ml_pipeline/prepare_unified_dataset.py`)
- Merged `1,806` technical + `50` GPL-3.0 behavioral Q&As (`1,856` raw) → dropped `17` near-duplicates (`TF-IDF cosine >= 0.85`) **before** splitting → **`1,839`** unique records (`1,789` technical, `50` behavioral).
- Stratified 70/15/15 split: `train = 1,287`, `val = 276`, `test = 276`. Max cross-split TF-IDF cosine: `train_val = 0.8436`, `train_test = 0.8478`, `val_test = 0.8452` (`< 0.85`).
- Difficulty labels (`easy`: `404`, `medium`: `726`, `hard`: `709`) are deterministic rule-based heuristics tagged **`is_weak_label=True`**.

### 4.2 Six-Model Hybrid Classifier Comparison (`ml/ml_pipeline/train_question_classifiers.py`)
`QuestionHybridVectorizer` (`TF-IDF word+char` + structural cues + frozen `all-MiniLM-L6-v2` embeddings) and SMOTE/class-weighting were fit strictly inside 5-fold Stratified CV on `train = 1,287`:

#### Difficulty Classifier (`is_weak_label=True`, `n_test = 276`)
| Model | 5-Fold CV F1 | Val Macro F1 | Val Acc | Test Macro F1 | Test Acc | Artifact |
|---|---:|---:|---:|---:|---:|---|
| Logistic Regression | `0.8529` | `0.8420` | `83.70%` | `0.8407` | `84.42%` | Evaluated |
| Linear SVM | `0.8485` | `0.8348` | `82.97%` | `0.8519` | `85.51%` | Evaluated |
| Random Forest | `0.8673` | `0.8797` | `87.68%` | `0.8676` | `86.96%` | Evaluated |
| **XGBoost (Selected)** | `0.9071` | **`0.9212`** | **`91.30%`** | `0.8823` | `88.04%` | `models/difficulty_classifier.joblib` |
| LightGBM | **`0.9152`** | `0.9202` | `91.30%` | **`0.8978`** | **`89.86%`** | Evaluated |
| Soft Voting Ensemble | `0.9102` | `0.9171` | `90.94%` | **`0.8978`** | **`89.86%`** | Evaluated |

#### Category Classifier (`technical` vs `behavioral`, `n_test = 276`, `n_behavioral = 8`)
| Model | 5-Fold CV F1 | Val Macro F1 | Val Acc | Test Macro F1 | Test Acc | Artifact |
|---|---:|---:|---:|---:|---:|---|
| **Logistic Regression (Selected)** | **`0.9931`** | **`1.0000`** | **`100.00%`** | **`1.0000`** | **`100.00%`** | `models/category_classifier.joblib` |
| Linear SVM | `0.9511` | `0.9606` | `99.64%` | `0.9657` | `99.64%` | Evaluated |
| Random Forest | `0.9488` | `0.9148` | `99.28%` | `0.9657` | `99.64%` | Evaluated |
| XGBoost | `0.9476` | `0.9148` | `99.28%` | `1.0000` | `100.00%` | Evaluated |
| LightGBM | `0.9627` | `0.9606` | `99.64%` | `1.0000` | `100.00%` | Evaluated |
| Soft Voting Ensemble | `0.9627` | `0.9606` | `99.64%` | `1.0000` | `100.00%` | Evaluated |

---

## 5. Answer Scoring Architecture: Legacy RF Formula vs. Live `AnswerEvaluator`

### 5.1 Legacy Multi-Criteria Rubric (`ml/rubric_utils.py`) & Random Forest (`ml/models/interview_scoring_model.pkl`)
- Exact scoring formula in `compute_rubric_target_score`:
  - **Non-answer guard:** Returns `0.0` if `answer_length < 10` (characters) **or** `semantic_similarity <= 0.15`.
  - **Weighted sum:** `composite = (0.60 * sem_score) + (0.20 * cov_score) + (0.10 * depth_score) + (0.10 * align_score)`, where `sem_score = clip(semantic_similarity, 0, 1) * 100`. *(Note: `ml/create_target_scores.py` prints an outdated `30/25/25/20` header, while `rubric_utils.py` actually computes `60/20/10/10`.)*
  - **Expert Answer Boost:** If `semantic_similarity >= 0.80`, `composite = max(composite, (sem_score * 0.85) + (depth_score * 0.15))`.
  - **Clipping:** Final value clipped to `[0.0, 100.0]` and rounded to 2 decimals.
  - **`answer_length` & `question_length`:** `question_length` is **not** used in the target formula at all (only present as an RF input feature, importance `0.0002`); `answer_length` (character count) is only used in the `< 10` char gate.
- **Honesty on `interview_scoring_model.pkl` & 160 Hard Negatives:**
  - `interview_scoring_model.pkl` (`350` trees, Test `R² = 0.9985`, `MAE = 0.4798`) reconstructs this deterministic formula. In `train_scored.csv`, the `160` hard-negative rows are 10 short refusal/unrelated/code templates (`"I don't know..."`, `"SELECT * FROM users..."`) whose stored `target_score` ranges from `min = 0.0`, `mean = 1.23`, `max = 5.40` (**not** strictly zero).
  - Empirically testing circular, opposite, and buzzword-list inputs proves neither `rubric_utils` nor `interview_scoring_model.pkl` scores them zero:
    - **Circular (`n=3`):** RF `mean = 80.94` (`min = 73.06, max = 90.05`); live `AnswerEvaluator` `mean = 20.32` (`7.69–36.61`).
    - **Opposite (`n=3`):** RF `mean = 88.52` (`min = 85.98, max = 90.21`); live `AnswerEvaluator` `mean = 5.00` (all `5.00`).
    - **Buzzword List (`n=3`):** RF `mean = 46.05` (`min = 38.85, max = 55.17`); live `AnswerEvaluator` `mean = 27.42` (`25.00–30.00`).

### 5.2 Live Scoring Path (`AnswerEvaluator`, `answer_scorer.joblib`, Rules A–G & Multimodal Decoupling)
In live `AnswerEvaluator.evaluate()`:
1. **No RF in Live Final Score:** Line `757` sets `"rf_predicted_score": None`; live scoring uses **`ml/models/answer_scorer.joblib`** (`RandomForest` selected among 6 models via 5-fold GroupKFold CV + Val `n=1,012`; 8 non-leaked features; `train = 4,044` / `test = 2,168`, Test Acc = `1.0000`, Macro F1 = `1.0000`, Spearman = `0.9900`, severe `20-30%` truncation recall = `0.9594`) combined with `concept_score`: `0.60 * ml_score + 0.40 * concept_score`.
2. **Rules A–G & NLI Contradiction Penalties Post-Processing:**
   - **Rule A:** Boosts valid paraphrases/synonyms to `>= 85.0` when concept coverage is high and `detected_incorrect_claims` is empty.
   - **Rule B:** Preserves proportional partial credit via `max(concept_score, ...)`.
   - **Rule C & NLI (`ContradictionDetector`):** Detects technical polarity flips (e.g., `eager`/`lazy`, `mutable`/`immutable`), negation capability flips, and optional `cross-encoder/nli-distilroberta-base`, subtracting **`35.0` points per detected claim** with a `5.0` floor (`max(5.0, base_score - 35.0 * n)`).
   - **Rule D:** Unrelated answers (`rel_sim < 30`, `sem_sim < 30`, zero matched concepts) capped at `min(10.0, rel_sim * 0.25)`.
   - **Rule E:** Empty answers and `<= 8`-word `"I don't know"` phrases return **`0.0`**.
   - **Rule F:** `+20.0` per matched acceptable alternative approach.
   - **Rule G:** Complexity (`O(1)`, `O(n)`) and SQL (`JOIN`/`UNION`) deterministic boosts (`+5.0` / `+8.0`).
3. **Behavioral Answers (`_evaluate_behavioral`):** `(0.35 * semantic_sim) + (0.45 * star_score) + (0.20 * clarity_score)` across STAR components.
4. **Decoupled `communication_score` & `overall_score`:**
   - `communication_score` (`backend/app/speech_analyzer.py`) = `0.5 * fluency_score + 0.5 * conciseness_score` (from Whisper WPM, fillers, pauses).
   - `overall_score` (`frontend/script.js` `calculateOverallScore()`) = arithmetic mean of technical question scores across the session (`sum(final_score) / total_questions`). Speech/webcam metrics never alter `overall_score`.

---

## 6. Automated Verification & Execution Results
- **Current Full Suite (`pytest -q`, post-ML-engine upgrade):** **`100 / 100` passed** across **14 test modules** (`test_admin_and_analytics.py`: 7, `test_admin_v2_features.py`: 5, `test_evaluator_rules.py`: 10, `test_interview_api.py`: 4, `test_live_api.py`: 1, `test_ml_pipeline.py`: 7, `test_ml_question_engine_v2.py`: 6, `test_no_answer_detection.py`: 1, `test_provider_integration.py`: 4, `test_question_bank_migration.py`: 10, `test_resume_and_questions.py`: 7, `test_secure_question_engine.py`: 14, `test_transcription_and_reports.py`: 12, `test_voice_interview_system.py`: 12).
- **Timing Clarification (Why Warm Run `68.58s` < Module Sum `84.02s`):** When running each module individually (`84.02s` sum), session/module-scoped fixtures (FastAPI app import, SQLAlchemy DB initialization, `SentenceTransformer` `all-MiniLM-L6-v2`, `CrossEncoder`, and `Faster-Whisper` model loads) repeat across modules; in a single warm suite run (`68.58s`), shared singletons/models load once per process and stay cached in memory.
