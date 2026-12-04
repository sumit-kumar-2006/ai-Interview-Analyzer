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

## Phase 4: Multi-Model Syllabus Training, Tuning & Selection
- **5-Algorithm + Baseline Comparison (`scripts/phase4_train_and_compare.py`):** Trained and tuned Logistic Regression, Linear SVM (SVC), Multinomial Naive Bayes, KNN (Cosine), and Decision Tree via 5-fold StratifiedKFold `GridSearchCV` (scored on `f1_macro`, `seed=42`) alongside Majority Baseline on the exact `1,247 / 266 / 255` splits.
- **Validation-Based Model Selection (`docs/model_selection.md`):** Selected `Logistic Regression (C=4.0, class_weight='balanced')` strictly by validation Macro-F1 (`0.7611`) and updated `models/difficulty_classifier.joblib`. Test metrics (`n=255`): accuracy `0.8863` (95% CI `[0.8471, 0.9255]`), macro-F1 `0.8203` (95% CI `[0.7236, 0.8938]`), macro ROC-AUC `0.9640`.
- **300-DPI Figures & CSV:** Saved `reports/model_comparison.csv` and 6 figures in `reports/figures/` (`model_comparison.png`, `confusion_matrices_all_models.png`, `roc_curves_difficulty.png`, `hyperparameter_heatmap.png`, `feature_importance_lr.png`, `learning_curve_best_model.png`), and updated `reports/metrics.json`.

## Phase 5: Advanced Clustering (K-Means & DBSCAN) & MMR Diversity Proof
- **TF-IDF + TruncatedSVD (`scripts/phase5_clustering_and_mmr.py`):** Reduced all 1,768 questions to 100 SVD components (`21.01%` cumulative explained variance; 2D SVD `1.20%` and `1.00%`).
- **K-Means (`k=2..12`) & DBSCAN Comparison:** Selected `k=11` by peak silhouette (`0.0924`). Evaluated `ARI=0.0369` and `NMI=0.1007` against `domain_category` (honestly noting weak cluster-to-domain alignment due to shared phrasing templates). Ran DBSCAN across `eps ∈ {0.5, 0.7, 0.9, 1.1}` × `min_samples ∈ {3, 5, 10}`.
- **MMR Diversity Experiment (200 sessions × 10 questions):** Demonstrated MMR (`lambda=0.70`) reduces average pairwise cosine similarity by **`54.84%`** compared to pure Top-K relevance ranking (`0.0164` vs `0.0364`). Saved 4 300-DPI figures to `reports/figures/` and all metrics to `reports/metrics.json`.

## Phase 6: Evaluator Real-Data Validation & Edge-Case Documentation
- **Real Human-Graded Validator (`scripts/validate_evaluator_real.py`):** Added loader/evaluator for Mohler et al. 2011 / ASAP-SAS datasets (`data/external/mohler_2011.csv`); reports exact manual download instructions when absent (`status = pending_manual_dataset` in `reports/metrics.json`).
- **Sanity-Check Threshold Investigation (`ml/ml_pipeline/evaluate_st_scorer.py`):** Relabeled synthetic pair evaluation explicitly as `"sanity check (synthetic pairs)"`, added per-band confusion matrices and precision/recall (`reports/figures/st_sanity_check_confusion_matrix.png`), and showed why `0.85/0.60` yields `0.3412` Partial recall on synthetic clauses while `0.97/0.55` only fits verbatim `cosine=1.0` pairs. Kept `0.85/0.60` in `config/scoring_weights.yaml` pending real human-graded validation.
- **Edge-Case & Contradiction Documentation (`docs/evaluator.md`):** Documented all 6 edge-case guards, including Tier 1 (`TECHNICAL_POLARITY_PAIRS` + `NEGATION_WORDS`) and Tier 2 (`cross-encoder/nli-distilroberta-base`) contradiction detection.

## Phase 7: Clean Post-Cleanup Playwright Screenshots (1440x900)
- **Playwright Capture (`scripts/capture_phase7_screenshots.py`):** Captured 7 fresh headless Chrome screenshots (`fig_8_2.png` through `fig_8_8.png`) plus `reports/screenshots/manifest.json` after Phase 1 cleanup and Phase 4 DB sync.
- **Privacy & UI Hygiene:** Used clean audio-mode camera placeholder, waited for toast notifications to auto-dismiss, suppressed permission banners, masked all visible personal emails (`user@masked.local` / `admin@masked.local`), and verified zero `@example.com` or `RandomForestRegressor` entries in Admin views.

## Phase 8: Examiner-Proof Word (.docx) & PDF Report
- **Remaining 300-DPI Figures (`scripts/phase8_generate_eda_and_arch_figures.py`):** Generated `eda_domain_role_counts.png`, `eda_distributions.png`, `eda_correlation_heatmap.png`, `arch_system.png`, `er_schema_cardinality.png` (with 1:1 / 1:N cardinality including `audit_logs`), and `dfd_level1.png`.
- **Word Report (`scripts/phase8_build_docx_report.py` -> `reports/AI_Interview_Analyzer_Final_Report.docx`):** Built 35-page A4 report starting at Abstract (Left `1.5"`, others `1.0"`, Times New Roman throughout, 2-column header/footer, Roman front matter + Arabic main body, auto Word `TOC` / `List of Figures` / `List of Tables` fields, IEEE Bibliography `[1]`–`[11]`, Honest Limitations, and Appendix Code Listings).
- **Word COM Field Update & PDF Page Verification:** Updated all Word fields via Microsoft Word COM, exported `reports/AI_Interview_Analyzer_Final_Report.pdf` (35 pages; 38 pages once 3 preliminary pages are pasted), rendered all 35 pages to PNG in `reports/page_previews/`, and verified `scripts/consistency_check.py` passes (`PASS`).
