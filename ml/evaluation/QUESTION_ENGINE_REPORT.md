# ML Question Selection & Answer Evaluation Engine Report

> **Governance & Honesty Statement:** No generative AI or external LLM API was used anywhere in this pipeline. Every question and reference answer comes strictly from dataset files already in this repository or vetted open-license public datasets.

---

## 1. Dataset Provenance & Cleaning

### Sources Used
1. **Internal Technical Baseline (`academic_train` / `academic_val` / `academic_test`):** `1,806` unique technical Q&A rows stored in `ml/datasets/qa/{train,val,test}.jsonl`.
   - **Provenance Disclosure:** Inspection of `source_file`, `source_dataset`, `ml/datasets/raw/`, and repository metadata could not verify an original external author or license. By explicit project decision, these `1,806` rows are treated as an **internal curated technical baseline**.
   - **Quarantine Policy:** `academic_val`, `academic_test`, and the unverified `curated_seed` (`10` rows) remain quarantined (`is_active = 0`) in live MySQL/SQLite question serving so evaluation splits never leak into live sessions.
2. **Real Behavioral Q&A Dataset (`external_behavioral_awesome_gpl3`):** `50` real STAR-structured behavioral interview questions and full answers extracted verbatim from [ashishps1/awesome-behavioral-interviews](https://github.com/ashishps1/awesome-behavioral-interviews) (**License: `GPL-3.0`**) via `tools/fetch_behavioral_dataset.py` into `ml/datasets/external/behavioral_awesome_gpl3.csv` (`1` blank template section skipped).
3. **Excluded Unverified / Non-Q&A Sources:** Deliberately excluded `shimogerald/interview-coach-dataset` (`hf_train.jsonl`/`hf_val.jsonl`, synthetic / no verified license), the `10` unverified `curated_seed` rows (`questions.json`), and the `19` MP4 monologue video clips.

### Deduplication & Leak-Free Stratified Splits (`ml/ml_pipeline/prepare_unified_dataset.py`)
- **Raw merged records:** `1,856` (`1,806` technical + `50` behavioral)
- **Pre-split near-duplicate removal (TF-IDF cosine ≥ `0.85`):** Dropped `17` near-duplicate questions (`0` exact duplicates after normalization) **before** splitting to eliminate train/val/test leakage.
- **Clean unique dataset:** **`1,839`** questions (`1,789` technical, `50` behavioral) saved to `ml/ml_pipeline/unified_dataset.csv`.
- **Weak Difficulty Labeling Disclosure (`is_weak_label=True`):** Original source data lacked human difficulty annotations. Difficulty labels (`easy`: `404`, `medium`: `726`, `hard`: `709`) were assigned by deterministic rule-based heuristics (token length, architecture/complexity keywords, system-design depth indicators) and are explicitly tagged **`is_weak_label=True`**. Classifier evaluation on difficulty therefore measures fidelity to this heuristic taxonomy, not human IRT calibration.
- **Stratified 70 / 15 / 15 Partition:**
  - `train`: **`1,287`** (`1,252` technical / `35` behavioral; `282` easy / `508` medium / `497` hard)
  - `val`: **`276`** (`269` technical / `7` behavioral; `65` easy / `108` medium / `103` hard)
  - `test`: **`276`** (`268` technical / `8` behavioral; `57` easy / `110` medium / `109` hard)
- **Max Cross-Split TF-IDF Cosine Similarity:** `train_val = 0.8436`, `train_test = 0.8478`, `val_test = 0.8452` (all strictly `< 0.85`).

---

## 2. Classifier Comparison & Evaluation (`ml/ml_pipeline/train_question_classifiers.py`)

All TF-IDF vectorizers (word 1–2 n-grams + char 3–5 n-grams) and SMOTE/class-weighting steps were fit **strictly inside 5-fold Stratified Cross-Validation** via `imblearn.pipeline.Pipeline` + `GridSearchCV` on the training split only (`n_train = 1,287`).

### A. Difficulty Classifier (`is_weak_label=True`, 3 Classes: `easy`, `medium`, `hard`)

| Model | 5-Fold CV Macro F1 | Val Macro F1 | Val Acc | Test Macro F1 | Test Acc | Status |
|---|---:|---:|---:|---:|---:|---|
| Logistic Regression | 0.8529 | 0.8420 | 83.70% | 0.8407 | 84.42% | Evaluated |
| Linear SVM | 0.8485 | 0.8348 | 82.97% | 0.8519 | 85.51% | Evaluated |
| Random Forest | 0.8673 | 0.8797 | 87.68% | 0.8676 | 86.96% | Evaluated |
| **XGBoost** | 0.9071 | **0.9212** | **91.30%** | 0.8823 | 88.04% | **Saved (`models/difficulty_classifier.joblib`)** |
| LightGBM | **0.9152** | 0.9202 | 91.30% | **0.8978** | **89.86%** | Evaluated |
| Soft Voting Ensemble | 0.9102 | 0.9171 | 90.94% | **0.8978** | **89.86%** | Evaluated |

**Held-Out Test Classification Report (XGBoost selected via Val Macro-F1, `n_test = 276`):**
- `easy` (`n = 57`): Precision `0.8814`, Recall `0.9123`, F1 `0.8966`
- `hard` (`n = 109`): Precision `0.9556`, Recall `0.7890`, F1 `0.8643`
- `medium` (`n = 110`): Precision `0.8268`, Recall `0.9545`, F1 `0.8861`
- **Confusion Matrix (`ml/evaluation/confusion_matrix_difficulty.{png,json}`):** `[[52, 0, 5], [6, 86, 17], [1, 4, 105]]` (rows/cols: `easy`, `hard`, `medium`).

### B. Category Classifier (`technical` vs `behavioral`)

| Model | 5-Fold CV Macro F1 | Val Macro F1 | Val Acc | Test Macro F1 | Test Acc | Status |
|---|---:|---:|---:|---:|---:|---|
| **Logistic Regression** | **0.9931** | **1.0000** | **100.00%** | **1.0000** | **100.00%** | **Saved (`models/category_classifier.joblib`)** |
| Linear SVM | 0.9511 | 0.9606 | 99.64% | 0.9657 | 99.64% | Evaluated |
| Random Forest | 0.9488 | 0.9148 | 99.28% | 0.9657 | 99.64% | Evaluated |
| XGBoost | 0.9476 | 0.9148 | 99.28% | 1.0000 | 100.00% | Evaluated |
| LightGBM | 0.9627 | 0.9606 | 99.64% | 1.0000 | 100.00% | Evaluated |
| Soft Voting Ensemble | 0.9627 | 0.9606 | 99.64% | 1.0000 | 100.00% | Evaluated |

**Held-Out Test Classification Report (Logistic Regression, `n_test = 276`):**
- `behavioral` (`n = 8`): Precision `1.0000`, Recall `1.0000`, F1 `1.0000` *(caveat: small `n = 8` test support reflecting distinct behavioral prompt phrasing vs technical definitions)*
- `technical` (`n = 268`): Precision `1.0000`, Recall `1.0000`, F1 `1.0000`
- **Confusion Matrix (`ml/evaluation/confusion_matrix_category.{png,json}`):** `[[8, 0], [0, 268]]`.

---

## 3. Personalized ML Question Selection Engine (`ml/ml_pipeline/question_selector.py`)

Configured in `config/question_selection_config.json`:
1. **Difficulty Distribution Matrix (`experience_level` × `difficulty`):** Allocates integer per-tier quotas (e.g., `Entry + Beginner` = `70% Easy / 30% Medium / 0% Hard`; `Senior + Hard` = `10% Easy / 30% Medium / 60% Hard`; `Lead + Hard` = `0% Easy / 30% Medium / 70% Hard`).
2. **Interview Type Filtering:** Supports `Technical` (100% technical), `Behavioral` (100% behavioral), and `Mixed` (`60%` technical / `40%` behavioral).
3. **Role + Skill Relevance + MMR Topic Diversity:** Ranks active pool candidates via SentenceTransformer cosine similarity (with lexical TF-IDF fallback when embeddings are unavailable) against candidate role, resume/declared skills, and target topic, then applies Maximal Marginal Relevance (`lambda = 0.70`) so questions span distinct topics rather than near-duplicates.
4. **Non-Repetition & Exposure Balancing:** Tracks served questions in `user_question_history` (DB-backed) and `questions.exposure_count`. Excludes previously asked questions for the user/session, boosts rarely exposed items, and falls back deterministically to **least-recently-asked** questions only when the unseen pool matching the filter is exhausted.
5. **Interview Pacing & Adaptive Progression:** Orders final decks **Easy → Medium → Hard**, and provides runtime `compute_adaptive_difficulty(recent_scores, current_tier)` stepping up when trailing scores exceed `75%` and stepping down below `40%`.
6. **Auto-Labeling for Admin Additions:** New questions inserted via `/admin/questions` run through `auto_label_question()` to populate inferred `difficulty` (`is_weak_label=True`) and `interview_type`/`category`.

---

## 4. Non-Leaking Answer Evaluation Policy (`backend/app/evaluator.py`)

- **Technical Answers:** Evaluated using frozen `SentenceTransformer` (`all-MiniLM-L6-v2`) semantic similarity, concept/keyword overlap against server-side `reference_answer`, technical depth, and contradiction detection. Does **not** train on or trust formulaic `target_score`/`target_label` columns from `train_scored.csv` (retained offline as fallback only).
- **Behavioral Answers:** Evaluated with semantic relevance/similarity plus structured **STAR Framework Analysis** (`Situation`, `Task`, `Action`, `Result`) returning covered components, missing components, `what_was_good`, `what_was_missing`, `improvement_tips`, and post-submission `ideal_answer` on `/interview/evaluate`.
- **Security Guarantee:** Question generation routes (`GET/POST /interview/questions`, `POST /interview/generate`) and `/evaluate-answer` strictly omit `reference_answer`, `expected_answer`, `evaluation_spec`, and `rubric`.
