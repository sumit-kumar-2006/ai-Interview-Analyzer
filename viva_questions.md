# Viva Questions and Answers — AI Interview Analyzer

1. **What problem does AI Interview Analyzer solve?**  
   Students preparing for campus placements need practice with conceptual technical questions, instant feedback, and honest scoring. Static PDFs do not grade answers, and simple keyword checks fail when a student uses different words for the right idea.

2. **Why is the system Technical-Only?**  
   Behavioral and mixed interview modes were removed from the UI and question selector so every module focuses on verified technical Q&As.

3. **Which datasets did you use, and why did you reject the others?**  
   We evaluated 5 external datasets and accepted 3 from Hugging Face: `Vineeshsuiii/Software_Engineering_interview_datasets` (`1,341` unique `Correct` Q&As), `shimogerald/interview-coach-dataset` (`1,227` MIT-licensed technical coach Q&As), and `juasdexter/interview_questions` (`602` Apache-2.0 Q&As). We rejected `ali-alkhars/interviews` because it contains chat prompts without reference answers and behavioral filler, and could not use Kaggle `syedmharis/software-engineering-interview-questions-dataset` because unauthenticated download returned HTTP 404.

4. **How many questions were removed during cleaning, and how many remained?**  
   From `3,170` raw accepted rows, we removed `354` exact/near-duplicate questions (`TF-IDF cosine >= 0.85`, including cross-dataset duplicates) and `6` empty/null-answer rows, leaving **`2,810` clean active technical questions** logged in `data/audit/question_audit.csv`. Old internal questions were retired (`is_active=0`).

5. **How were role, domain, and skill tags created?**  
   Because the Hugging Face sources lacked unified tags, we created rule-based keyword mappings in `config/taxonomy_rules.yaml` covering the single official 6-role list (`Software Engineer`, `Backend Developer`, `DevOps Engineer`, `Data Scientist`, `Full Stack Developer`, `Frontend Developer`) and 10 technical domains.

6. **How did you prevent data leakage when splitting the dataset?**  
   We deduplicated first, then used a stratified 70/15/15 split (`seed=42`) into `1,977` Train, `418` Validation, and `415` Test questions (`max cross-split cosine = 0.8490 < 0.85`). Every `TfidfVectorizer` fits strictly inside a scikit-learn `Pipeline` on training folds only.

7. **What are `weak_difficulty` labels?**  
   They are rule-based weak labels (`is_weak_label=True`) generated automatically from keyword lists, character length (`>= 44`, `>= 65`), and multi-part connectors (`and`, `vs`, `compare`), rather than human annotators.

8. **Which 5 ML algorithms did you compare, and which one won?**  
   We compared Logistic Regression, Linear SVM (SVC), Multinomial Naive Bayes, KNN (Cosine), and Decision Tree against a Majority Baseline using 5-fold `StratifiedKFold` `GridSearchCV` scored on Macro-F1. Logistic Regression (`C=8.0`) won by Validation Macro-F1 (`0.7758`) and achieved `85.30%` Test Accuracy, `0.7808` Test Macro-F1, and `0.9463` Macro ROC-AUC.

9. **What did your ablation study, McNemar test, and calibration show?**  
   TF-IDF features alone achieved `0.7782` Macro-F1 vs. `0.4931` for text length alone. McNemar's test between Logistic Regression and Linear SVM gave `p = 0.6072` (no statistically significant difference at `alpha = 0.05`). Brier calibration scores were `0.0255` (Easy), `0.1064` (Medium), and `0.0784` (Hard).

10. **Why did K-Means (`k=12`) get low NMI (`0.1182`) and ARI (`0.0367`) against domains?**  
    Because 100 SVD components retain only `25.98%` of TF-IDF variance (`48.18%` at 300 components), and TF-IDF clusters group by shared question phrasing rather than domain labels. We report this honestly rather than claiming clean cluster separation.

11. **How does MMR improve question selection?**  
    Maximal Marginal Relevance (`lambda = 0.7`) balances relevance with diversity. Across 200 simulated 10-question sessions, MMR cut average pairwise similarity by `51.75%` compared with Top-K relevance ranking while retaining `91.9%` of Top-K query relevance.

12. **How does the answer evaluator score student responses?**  
    It uses cached `all-MiniLM-L6-v2` embeddings to compute cosine similarity between the student's answer and the ideal reference answer, mapping similarity to `0–100` (`Full >= 0.85`, `Partial 0.60–0.85`, `Low < 0.60`) with 7 anti-gaming guards. If the model is offline, it falls back to TF-IDF + keyword rules and displays `"Fallback: Heuristic Mode"`.

13. **Why did you change the UI label from "Heuristic Score" to "Semantic Score (MiniLM)"?**  
    The frontend previously hardcoded `"Heuristic Score"` even when `all-MiniLM-L6-v2` was active. We updated the UI and Admin routes to show `"Semantic Score (MiniLM)"` when active and show the fallback badge only when `score_type != "sentence_transformer"`.

14. **How do the 7 anti-gaming guards work?**  
    They catch empty answers (`0`), very short answers under 5 words (`<= 10`), copied prompts (`<= 10`), off-topic answers (`<= 20`), overly long padded answers (`* 0.7`), keyword stuffing (`0`), and negated/contradictory answers (`<= 35`).

15. **What bug did you find in the contradiction guard (`BUG-01`)?**  
    Exact comparative reference answers containing antonym words (like `eagerly` and `lazily`) triggered a false contradiction penalty (`35.0` instead of `100.0`). We fixed it by skipping contradiction detection when `st_cos_sim >= 0.98` or normalized text matches exactly.

16. **How was the answer scorer tested?**  
    It was tested on `1,245` constructed test pairs (`69.64%` band accuracy at `0.85/0.60`, Pearson `r = 0.9395`, `92.21%` at `0.97/0.55`) plus 10 edge-case constructed pairs comparing MiniLM vs. TF-IDF cosine. These are tests on constructed pairs, not human-graded data.

17. **What does the UCI SMS Spam benchmark show?**  
    Running our exact `TfidfVectorizer` + `LogisticRegression` `GridSearchCV` pipeline on 5,572 public SMS messages (`3,900 / 836 / 836`) achieved `98.44%` test accuracy, `0.9661` Macro-F1, and `0.9900` ROC-AUC, verifying the pipeline on an independent public text benchmark.

18. **How is speech-to-text handled?**  
    Audio recorded in the browser is transcribed locally on the server using `faster-whisper` (`CPU int8`), with no paid cloud API required.

19. **How is Admin data integrity enforced?**  
    We purged all dummy `@example.com` test accounts, backed up the database to `archive/`, enforced the 6 official roles, logged admin actions in `audit_log`, and verified live DB counts against `reports/metrics.json` with `scripts/consistency_check.py`.

20. **How many automated tests pass, and what is Session #357?**  
    All `136` `pytest` tests, `node --check frontend/script.js`, and `scripts/consistency_check.py` pass. Session `#357` shows `0` answered questions and `0.0%` because the candidate started 5 questions and skipped all 5 (`questions_skipped=5`), which we kept intact as real DB data.
