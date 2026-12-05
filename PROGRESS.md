# Project Rebuild Progress (`TASK.md`)

**Last Updated:** 2026-12-05 10:38 IST

## 1. DONE (with proof)
- **Batch (A) — Datasets, Audit, Cleanup & DB Rebuild (COMPLETE):**
  - Full backup zip: `archive/full_backup_before_dataset_change_20261205_101329.zip` (`56.99 MB`).
  - External dataset selection (`data/audit/dataset_selection.md`): accepted `Vineeshsuiii/Software_Engineering_interview_datasets` (`Correct` rows), `shimogerald/interview-coach-dataset` (MIT), `juasdexter/interview_questions` (Apache-2.0); rejected `ali-alkhars/interviews` (chat prompts without answers + behavioral filler); documented Kaggle `syedmharis` unreachable without API auth (HTTP 404).
  - Rule-based taxonomy config: `config/taxonomy_rules.yaml` (6 official roles, 10 domains, skills).
  - Cleaned dataset & audit: `scripts/build_external_dataset.py` processed `3,170` raw rows -> removed `354` duplicates (`>= 0.85` TF-IDF cosine) and `6` empty/null answers -> logged in `data/audit/question_audit.csv` -> saved `ml/ml_pipeline/clean_technical_dataset.csv` (`2,810` clean questions, `1,977 / 418 / 415` split, `seed=42`, max cross-split cosine `0.8490 < 0.85`).
  - MySQL rebuild: `2,810` active external questions loaded (`1,806` old internal questions retired with `is_active=0`); `9` real users (`0` `@example.com`), `8` real interviews.
  - Gold/Mohler/obsolete files removed: `data/gold/`, `ml/datasets/gold/`, `data/new_questions_for_review.csv`, `scripts/gold_eval.py`, `scripts/sample_gold_set.py`, `scripts/validate_evaluator_real.py`, `scripts/stage1_audit_dataset.py`, `ml/ml_pipeline/validate_human_gold_labels.py`.
- **Batch (B) — Full ML Rebuild, Scorer Tests, Figures & Tables (COMPLETE):**
  - `compute_dataset_stats.py`: updated `reports/data_dictionary.csv` and `reports/metrics.json`.
  - `phase4_train_and_compare.py`: trained 5 models + Majority Baseline; selected Logistic Regression (`C=8.0`) by Val Macro-F1 (`0.7758`), achieving `85.30%` Test Acc, `0.7808` Test Macro-F1, `0.9463` ROC-AUC. Saved `reports/model_comparison.csv` & `models/difficulty_classifier.joblib`.
  - `phase5_clustering_and_mmr.py`: K-Means `k=12`, DBSCAN `eps=0.5..1.1`, SVD 100 (`25.98%`) & 300 (`48.18%`), MMR `51.75%` redundancy reduction.
  - `stage2_ml_deep_checks.py` & `ml/ml_pipeline/evaluate_st_scorer.py`: ablation, McNemar (`p=0.6072`), Brier calibration, 15 errors, 10 constructed scorer pairs, threshold sensitivity (`1,245` test pairs, labeled constructed pairs).
  - `benchmark_uci_sms_spam.py`: `98.44%` test accuracy on UCI SMS Spam Collection.
  - `phase8_generate_eda_and_arch_figures.py`: regenerated all 19 figures in `reports/figures/`.
  - Synced `models/stage4_models_metadata.json`, MySQL `ml_models` & `ml_training_runs` (`6` runs), and `reports/metrics.json` (`scripts/consistency_check.py --write` -> `PASS`).

- **Batch (C) — App Testing & Screenshots (COMPLETE):**
  - `node --check frontend/script.js`: `PASS`.
  - `pytest -q`: **136 passed, 0 failed** (screenshot saved to `reports/screenshots/fig_10_1_pytest.png`), covering user & admin APIs, RBAC `403`, edge cases, and ML pipeline.
  - Fixed `BUG-06` (`Easy`/`Medium`/`Hard` Title-Case normalization in `scripts/build_external_dataset.py` & MySQL `questions`) and updated `reports/bug_log.md`.
  - Verified Session `#357` in MySQL (`overall_score=0.0`, `questions_answered=0`, `questions_skipped=5`, `duration_seconds=50.0`).
  - Purged temporary test accounts (`18` `@example.com`) and `1` test question (`academic_train_test_001`) left by tests; `scripts/consistency_check.py` -> `PASS` (`2,810` active questions, `9` users, `8` interviews).
  - Re-captured all 7 `1440x900` Playwright screenshots (`reports/screenshots/fig_8_2.png` .. `fig_8_8.png` + `manifest.json`) and verified `fig_8_5.png` (`2,810` active) & `fig_8_8.png` (`1977 / 418 / 415`, `85.30% / 78.08%`).

- **Batch (D) — Report Rebuild, Professor Review x2, Final Deliverables (COMPLETE):**
  - Updated `scripts/phase8_build_docx_report.py` & `scripts/verify_final_report.py` for the `2,810` Hugging Face dataset: removed all gold-label, Cohen's kappa, Mohler/ASAP-SAS, and old internal dataset references; renumbered citations `[1]–[23]` (adding `[21]–[23]` for the 3 Hugging Face datasets with links, licenses, and access date `2026-12-05`); documented rule-based taxonomy (`config/taxonomy_rules.yaml`) and `weak_difficulty` in simple English.
  - Built `reports/AI_Interview_Analyzer_Final_Report.docx` and `reports/AI_Interview_Analyzer_Final_Report.pdf` (`43` pages, `27` figures, `18` tables).
  - Completed Professor Review Round 1 (`reports/professor_review_round1.md`, `7.8/10`), fixed blank Page 6 (`A1`), `Table 2.3` ID wrapping (`B1`), `Table 2.2` single-row split (`B2`), and added blank-page guard (`C1`).
  - Completed Professor Review Round 2 (`reports/professor_review_round2.md`, `9.5/10`, `0` Priority A/B items remaining) and verified `scripts/verify_final_report.py` -> `PASS`.
  - Updated `viva_questions.md` (20 questions), `README.md`, and verified `requirements.txt` & `requirements-ml.txt`.

## 2. HALF-DONE (what is missing)
- None.

## 3. NOT STARTED
- None. All batches (A), (B), (C), and (D) are complete.
  - Update `scripts/phase8_build_docx_report.py` & `scripts/verify_final_report.py` (remove all gold/Cohen's kappa/Mohler/ASAP-SAS/ref `[5]` text and renumber references, cite the 3 used HF datasets with link/license/access date, document rule-based taxonomy & `weak_difficulty`).
  - Rebuild `.docx` & `.pdf`, run Professor Review Round 1 (`reports/professor_review_round1.md`), fix all A/B items, run Round 2 (`reports/professor_review_round2.md`), inspect every PDF page image, and update `viva_questions.md`, `README.md`, and `requirements.txt`.
