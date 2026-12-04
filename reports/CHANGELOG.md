# Project Changelog

## Phase 1: Data Reconciliation & Single Source of Truth
- **Live DB Backup & Dummy Purge:** Backed up `users`, `interviews`, `ml_models`, and `roles` to `archive/db_backup_before_phase1_*.json` and purged 12 leftover `@example.com` test user accounts and their cascading interviews/results. Verified live counts: `9` real users, `7` real interviews, `1,806` total questions (`1,768` active, `38` inactive near-duplicates), `1` active ML model (`difficulty_classifier` / `Logistic Regression`), `6` official active roles, `177` `audit_logs` records.
- **Technical-Only UI Alignment:** Replaced leftover `"Mixed Interview"` fallback labels in `frontend/index.html` and `frontend/script.js` with `"Technical Interview"`.
- **No RandomForestRegressor in Production:** Confirmed `RandomForestRegressor` is not used anywhere in backend or frontend runtime code; System Health / ML Models reads exclusively from MySQL `ml_models` (`difficulty_classifier` only).
- **Single Source of Truth (`reports/metrics.json` & `scripts/consistency_check.py`):** Created `scripts/consistency_check.py` to generate `reports/metrics.json` from live DB + evaluation JSONs and verify DB == `reports/metrics.json` (`PASS`/`FAIL`).

## Phase 2: Dataset Honesty & Documentation
- **Difficulty Heuristic Documentation (`docs/difficulty_heuristic.md`):** Documented `explain_weak_difficulty()` / `assign_weak_difficulty()`, `HARD_KEYWORDS`, `MEDIUM_KEYWORDS`, `BASIC_WHAT_IS_CONCEPTS`, length thresholds (`>= 44`, `>= 65`), and known surface-form limitations (`is_weak_label=True`).
- **Complete 13-Column Data Dictionary (`reports/data_dictionary.csv`):** Generated `name, dtype, description, example, missing_pct` for all 13 columns of `ml/ml_pipeline/clean_technical_dataset.csv` via `scripts/compute_dataset_stats.py`.
- **Dataset Statistics in `reports/metrics.json`:** Computed and saved class counts, all 10 domain counts, 6 role counts, split counts, average lengths, missing values, duplicate/overlap checks, length skewness, IQR outliers, and templated-question provenance counts (`492 / 1,768` = `27.83%`).

## Phase 3: Human-Labeled Gold Set Scaffolding
- **Stratified 150-Question Gold Sample (`scripts/sample_gold_set.py` -> `data/gold/gold_to_label.csv`):** Sampled 150 questions stratified by `domain_category` and `weak_difficulty` (`seed=42`), leaving `labeler1` and `labeler2` empty.
- **Gold Evaluation Script (`scripts/gold_eval.py`):** Computes inter-annotator Cohen's kappa, resolves disagreements (`labeler1` or `third_label`), evaluates heuristic vs gold and `difficulty_classifier.joblib` vs gold (accuracy, macro-F1, confusion matrices, 95% bootstrap CI), and saves to `reports/metrics.json` and `reports/figures/gold_confusion_matrices.png` (300 DPI).
