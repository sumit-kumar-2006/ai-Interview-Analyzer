CHANGE OF PLAN - read this first. It replaces earlier instructions where they conflict.

1. DATASET RULE
Use ONLY technical-question datasets from Kaggle and Hugging Face. Do NOT write new questions yourself. Do NOT use AI-written questions. Do NOT keep the old internal dataset of unverified origin in the active data.
- Look in data/external/ for the datasets I downloaded. Try to download from Hugging Face / Kaggle only if the network allows. If it is blocked, tell me exactly which file is missing; do not make anything up.
- Candidates: Vineeshsuiii/Software_Engineering_interview_datasets (HF), ali-alkhars/interviews (HF), syedmharis/software-engineering-interview-questions-dataset (Kaggle), shimogerald/interview-coach-dataset (HF, MIT), juasdexter/interview_questions (HF, apache-2.0). Use only the ones that are really useful after checking.
- Before using a dataset, check: license, columns, row count, question quality, answer quality, duplicates, and whether the questions are technical. Reject a dataset if it is mostly non-technical, chat-style filler, or empty answers. Save a short report data/audit/dataset_selection.md with the reason for each accept/reject.
- Cite every used dataset in the report with its real name, link, license and access date. Each question must keep a source_dataset column.
- Remove questions that are non-technical, broken, empty-answer, or duplicates (TF-IDF cosine >= 0.85, also across different datasets). Keep an audit file data/audit/question_audit.csv with a reason for every removed question. Show me counts and 20 examples per reason.
- Role, domain and skill tags: if the source has no tags, create them with simple documented keyword rules (config file) and say in the report that they are rule-based. Use ONE role list in the UI, DB and report.
- Difficulty labels are still rule-based weak labels. Say it in simple words.

2. REMOVE UNNECESSARY THINGS
First make a full backup zip (database dump, old dataset, models, reports) and tell me the path. Then remove from the project:
- data/gold/ and every gold-label file, scripts/gold_eval.py, and all gold/Cohen's kappa text in the report.
- scripts/validate_evaluator_real.py, 'pending_manual_dataset' logs, and all Mohler / ASAP-SAS text and reference [5] (and renumber references).
- The old internal dataset files, old models, old figures and any obsolete or unused script, table or figure that is not needed by the final report.
- Unused database rows (old test records). Keep only real accounts.
Do not remove anything the app or tests need. Run all tests after removal.

3. REBUILD EVERYTHING FROM THE NEW DATASET
Rebuild clean dataset -> dedup before split -> stratified 70/15/15 split (seed 42, zero overlap) -> load into DB. Then re-run the full ML process: EDA, Matplotlib/Seaborn charts, 5 algorithms + baseline with 5-fold GridSearchCV, precision/recall/F1/ROC-AUC, confusion matrices, learning curve, ablation, McNemar test, calibration, error analysis, K-Means, DBSCAN (eps 0.5/0.7/0.9/1.1), SVD 100 and 300, MMR experiment (diversity and relevance), and a public-dataset sanity check if still needed. Regenerate ALL figures and tables, and update every number in the report from real outputs only.
Answer scorer: make MiniLM load; test on constructed pairs (perfect, paraphrase, partial, off-topic, empty, short, copied, keyword stuffing, negation); compare with TF-IDF cosine; do threshold sensitivity. Label these as tests on constructed pairs, not human-graded data. Do not use any human-graded dataset.

4. APP TESTING
Test the full user side and admin side with Playwright and API tests (register, login, resume upload, setup, device check, interview, evaluate, result, history, analytics; admin dashboard, users, interview records, question bank CRUD/export, ML models/retrain/rollback, settings, audit log, 403 for normal users, edge cases). Fix every bug, add a pytest test for each fix, keep reports/bug_log.md. Check session #357 (0 questions completed).

5. REVIEW AND FINAL REPORT
Keep all earlier requirements: simple English, sign column in TOC/LOF/LOT, every chapter on a new page, chapter-wise figure/table numbers, no empty half pages, header on one line, one role list, MiniLM score labels, no "validated/proven" claims without evidence, real references only.
Review the report like a strict professor, page by page, with scores and A/B/C fix lists. Fix all A and B items, review again, and save reports/professor_review_round1.md and round2.md. Then build the final .docx and .pdf, check every PDF page as an image, and create viva_questions.md (20 questions), README.md, and requirements.txt.
Final summary for me in simple words: datasets used and why, how many questions kept/removed, final numbers, bugs fixed, final professor score, and anything that still needs me.