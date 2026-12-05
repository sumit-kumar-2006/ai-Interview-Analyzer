# Technical-Only Classical ML Evaluation Report — AI Interview Analyzer

## 1. Dataset Provenance & Scope
- **Scope:** **Technical-only** (`1,806` original questions from `ml/datasets/qa/{train,val,test}.jsonl` / `ml/ml_pipeline/prepared_dataset.csv`).
- **Provenance:** Original upstream source could not be independently verified; documented as an **internal curated dataset**.
- **Behavioral Excluded:** All `50` behavioral questions (`external_behavioral_awesome_gpl3.csv`), `hf_train.jsonl`, `hf_val.jsonl`, `curated_seed`, and raw `.mp4` clips were moved to `ml/datasets/_archive/` and logged in [MANIFEST.md](MANIFEST.md) because no verified real dataset was available for behavioral mode in this scope.
- **Database State:** MySQL `questions` holds the `1,806` original rows (`1,768` active clean rows, `38` deactivated near-duplicates with `is_active=0`).

## 2. Methodology & Leakage Prevention
- **Deduplication Before Split:** Removed `0` exact and `38` near-duplicate questions (`TF-IDF cosine >= 0.85` via connected-components clustering) **before** splitting (`clean_technical_dataset.csv`, `n = 1,768`). Fixed the `"What is overfitting in machine learning?"` duplicate (`1` active canonical row `id=1619`).
- **Stratified 70/15/15 Split (`seed = 42`):** `train = 1,247`, `val = 266`, `test = 255` (saved in `ml/ml_pipeline/split_ids.json`).
- **Train-Only Vectorizer/Scaler Fit:** `TfidfVectorizer` (word 1–2 grams) is fit strictly on `train` (and inside each 5-fold CV fold). Max cross-split cosine under train-fit TF-IDF: `train↔val = 0.8428`, `train↔test = 0.8489`, `val↔test = 0.8447` (all `< 0.85`).
- **Training & Selection:** Compared `LogisticRegression`, `LogisticRegression + SMOTE` (inside CV folds only), `LinearSVC`, `RandomForestClassifier`, `XGBoost`, and `LightGBM` using 5-fold stratified CV + `GridSearchCV` on `train` only; selected best model by `val` Macro-F1; evaluated `test` **once**.

## 3. Measured Metrics (With Caveats)

### Task A — Technical Difficulty Classifier (`easy` / `medium` / `hard`)
> **Caveat:** Difficulty labels are rule-based weak heuristics (`is_weak_label=True`, `difficulty_source="weak_heuristic"`). **This score measures how well the model learns the weak heuristic, NOT true human-labelled difficulty.**

- **Selected Best Model:** `Logistic Regression` (`C=2.0`, `models/difficulty_classifier.joblib`)
- **Majority-Class Baseline (Test `n=255`):** Accuracy `0.5412`, Macro-F1 `0.2341`
- **Test Metrics (`n=255`):** Accuracy **`0.8824`** (`+0.3412` lift), Macro-F1 **`0.8174`** (`+0.5833` lift)
- **Train vs. CV vs. Test Overfitting Gap:** Train F1 `0.9863` vs. 5-fold CV F1 `0.7398` (gap `0.2465` — **flagged for overfitting**); Test F1 `0.8174` (gap `0.1689`).
- **Per-Class Test:** `easy` P `0.8889` / R `0.5333` / F1 `0.6667` (`n=15`); `medium` P `0.8699` / R `0.9203` / F1 `0.8944` (`n=138`); `hard` P `0.9000` / R `0.8824` / F1 `0.8911` (`n=102`).

### Task B — 10-Class Technical Domain Category Classifier
- **Selected Best Model:** `Linear SVM` (`C=2.0`, `models/domain_category_classifier.joblib`)
- **Majority-Class Baseline (Test `n=255`):** Accuracy `0.2824`, Macro-F1 `0.0440`
- **Test Metrics (`n=255`):** Accuracy **`0.5922`** (`+0.3098` lift), Macro-F1 **`0.5502`** (`+0.5061` lift)
- **Train vs. CV vs. Test Overfitting Gap:** Train F1 `0.9993` vs. 5-fold CV F1 `0.5476` (gap `0.4517` — **flagged for overfitting**); Test F1 `0.5502` (gap `0.4491`).
- **Confusion Matrices & Comparison Table:** `ml/evaluation/confusion_matrix_difficulty.{png,json}`, `ml/evaluation/confusion_matrix_domain_category.{png,json}`, `ml/evaluation/stage4_model_comparison.{csv,json}`, `models/stage4_models_metadata.json`.

### Task C — Answer Relevance Scorer (`models/answer_scorer.joblib`)
> **Caveat:** **Trained on synthetic answers** (`train=10,120`, `val=2,168`, `test=2,176`, split by question); **human-graded validation pending**. Synthetic test metrics (`0.9926` accuracy, `0.9918` Macro-F1) **must not** be presented as accuracy on real students.

## 4. Limitations & Next Data Needed
1. **Weak Labels:** `ml/datasets/gold/human_labels.csv` is still pending (`human_labels_template.csv` exported with `255` held-out test rows; Cohen's kappa pending).
2. **Answer Validation:** `ml/datasets/external/graded_answers.csv` (`question_id,answer,human_score` 1–5) is pending; Spearman/Pearson/MAE on real student answers are not yet measured.
3. **Behavioral Mode:** Excluded pending a verified, compatibly licensed real behavioral Q&A dataset (`config/difficulty_mix.yaml` `enabled_interview_types: [technical]`).
4. **Overfitting in High-Dimensional Sparse TF-IDF:** Both `LogisticRegression` and `LinearSVC` show large Train–CV F1 gaps (`0.2465` and `0.4517`) on `1,247` training questions.
5. **Reproduce Every Number:**
   ```powershell
   .\venv\Scripts\python.exe ml/ml_pipeline/run_technical_pipeline.py
   ```
