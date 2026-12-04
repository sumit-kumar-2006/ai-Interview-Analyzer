# Project Changelog

## Phase 1: Data Reconciliation & Single Source of Truth
- **Live DB Backup & Dummy Purge:** Backed up `users`, `interviews`, `ml_models`, and `roles` to `archive/db_backup_before_phase1_*.json` and purged 12 leftover `@example.com` test user accounts and their cascading interviews/results. Verified live counts: `9` real users, `7` real interviews, `1,806` total questions (`1,768` active, `38` inactive near-duplicates), `1` active ML model (`difficulty_classifier` / `Logistic Regression`), `6` official active roles, `177` `audit_logs` records.
- **Technical-Only UI Alignment:** Replaced leftover `"Mixed Interview"` fallback labels in `frontend/index.html` and `frontend/script.js` with `"Technical Interview"`.
- **No RandomForestRegressor in Production:** Confirmed `RandomForestRegressor` is not used anywhere in backend or frontend runtime code; System Health / ML Models reads exclusively from MySQL `ml_models` (`difficulty_classifier` only).
- **Single Source of Truth (`reports/metrics.json` & `scripts/consistency_check.py`):** Created `scripts/consistency_check.py` to generate `reports/metrics.json` from live DB + evaluation JSONs and verify DB == `reports/metrics.json` (`PASS`/`FAIL`).
