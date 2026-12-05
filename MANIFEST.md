# Dataset & Model Archive Manifest

Generated at: `2026-12-04T14:00:51.805650Z` (Stage 1: Backup, Revert, Archive)

## 1. Backups Created & Verified
- **MySQL Schema + Data:** `d:\AI-Interview-Analyzer\backups\stage1_20261204\mysql_backup.sql` (15,972 bytes) and `d:\AI-Interview-Analyzer\backups\stage1_20261204\mysql_backup.json` (2,105,540 bytes)
- **SQLite:** None present in workspace (0 `.db`/`.sqlite` files).
- **Models Folder:** `d:\AI-Interview-Analyzer\backups\stage1_20261204\models` (10 files SHA-256 verified).

## 2. Files Moved to `ml/datasets/_archive/` (Nothing Deleted)
| Original Path | Archived Path | Reason |
|---|---|---|
| `ml/datasets/qa/hf_train.jsonl` | `ml/datasets/_archive/qa/hf_train.jsonl` | Non-original HF/shimogerald synthetic dataset (no license) |
| `ml/datasets/qa/hf_val.jsonl` | `ml/datasets/_archive/qa/hf_val.jsonl` | Non-original HF/shimogerald synthetic dataset (no license) |
| `ml/datasets/qa/qa_pairs.json` | `ml/datasets/_archive/qa/qa_pairs.json` | Legacy small QA JSON artifact (not part of 1,806 JSONL) |
| `ml/datasets/qa/questions.json` | `ml/datasets/_archive/qa/questions.json` | Legacy small questions JSON artifact (not part of 1,806 JSONL) |
| `MySQL questions (60 non-1806 rows)` | `ml/datasets/_archive/db_non_original_questions.json` | Non-original rows (`curated_seed`, `external_behavioral_awesome_gpl3`, extra row) archived before scoping `questions` to the 1,806 original rows |

## 3. Database `questions` Table Counts (Before vs After)
- **Before:** `1866` rows ({'academic_train': 1264, 'academic_val': 270, 'academic_test': 273, 'curated_seed': 9, 'external_behavioral_awesome_gpl3': 50})
- **After:** `1806` rows ({'academic_train': 1264, 'academic_val': 270, 'academic_test': 272})
