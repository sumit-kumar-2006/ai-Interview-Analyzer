# Official Model & Evaluation Statement

**Date Generated:** `2026-12-03 16:26:47 UTC`  
**Git Commit:** `60eeb1d4da2ef5584e39e82c2688356225370d1e`  
**Branch:** `fix/ml-training`  

---

## 1. Executive Summary & Core Constraints

This document transparently presents all mathematically measured metrics for the local ML pipeline in the **AI Interview Analyzer** platform. In accordance with platform governance:
- **No Generative AI:** No LLM or external AI API (OpenAI, Gemini, Ollama) is used to generate or select interview questions or reference answers. All questions originate strictly from deduplicated project dataset files.
- **Target Leakage Prohibition:** No models are trained on the legacy formulaic `target_score` / `target_label` columns.
- **Disjoint Question Partitioning:** All questions are split by question text into train, validation, and untouched test splits using `GroupShuffleSplit`. Zero questions overlap across splits.
- **Measured Metrics Only:** Every metric reported below was calculated programmatically from real held-out evaluation runs, with sample size $n$ and 95% bootstrap confidence intervals next to empirical baselines.

---

## 2. Dataset Partitioning (Phase A)

- **Total Deduplicated Questions:** 1806
- **Training Split:** 1011 questions (56.0%)
- **Validation Split:** 253 questions (14.0%)
- **Untouched Test Split:** 542 questions (30.0%) (strictly reserved from `academic_val` and `academic_test`)
- **Cross-Split Overlap:** Train/Val: 0, Train/Test: 0, Val/Test: 0 (100% disjoint)

---

## 3. Model 1: Question Topic Classifier (Phase B)

- **Architecture:** OneVsRestClassifier(LogisticRegression) trained on TF-IDF (word & character 1-3 n-grams) combined with frozen SentenceTransformer (`all-MiniLM-L6-v2`, 384 dimensions).
- **Weak Supervision:** Weak labels derived from whole-word matching of `SKILL_TAXONOMY` (152 technical skills).
- **Eligible Skills (≥ 10 Training Examples):** Exactly 5 skills met the minimum threshold: `Python, AWS, Kubernetes, Machine Learning, Algorithms`.
- **Excluded Skills:** 147 skills in the taxonomy had fewer than 10 examples in the training set and are honestly reported as *'too few examples to evaluate'* and not trained.
- **Honest Evaluation Protocol:** Skill names were **explicitly masked** in held-out test questions to measure genuine semantic topic classification rather than simple word lookup.

### Topic Classifier Performance on Held-Out Test Set (Masked Skill Words)

- **Evaluation Sample Size:** $n = 542$ test questions
- **Micro F1:** 0.3636 (95% CI: [0.2679, 0.4478])
- **Macro F1:** 0.4975 (95% CI: [0.3008, 0.5981])
- **Macro Precision:** 0.4167
- **Macro Recall:** 0.6658

### Baseline Comparisons
- **Majority Class Baseline:** Macro F1 = 0.0
- **Plain Keyword Match Baseline (on masked text):** Macro F1 = 0.0

---

## 4. Model 2: Resume-to-Question Ranking & Diversity (Phase C)

- **Architecture:** Multi-factor ranker combining candidate skills (weighted 1.5x for skills found in projects/experience), Model 1 topic probabilities, dense cosine similarity (SentenceTransformer), and sparse TF-IDF matching.
- **Softmax Sampling:** Top candidates per skill are sampled using `random.SystemRandom` with softmax temperature ($	au = 0.7$, configurable via `QUESTION_SAMPLING_TEMPERATURE`) with round-robin allocation across candidate skills.
- **Recency Exclusion:** Questions answered by the user in their last 5 sessions (queried from `interviews` and `question_results`) are penalized/excluded while sufficient alternatives exist.

### Retrieval Benchmarks on Untouched Held-Out Test Set
- **Model Ranker Precision@5:** 0.6 (95% CI: [0.2800, 0.9200], $n=5$ queries)
- **Keyword Baseline Precision@5:** 0.6 (95% CI: [0.2400, 0.9200])
- **Model Ranker Recall@5:** 0.5625 (95% CI: [0.2000, 0.9000])
- **Keyword Baseline Recall@5:** 0.5625 (95% CI: [0.2250, 0.9000])

### Diversity & Non-Repetition Benchmark
- **Simulated Interview Runs:** 200 runs with identical candidate resume
- **Distinct Questions Sampled:** 35 out of 50 top candidates
- **Average Pairwise Jaccard Overlap:** 0.1074 (10.7% overlap)

---

## 5. Model 3: Answer Scoring Trained on Dataset (Phase D)

- **Training Data Generation (Dataset-Derived Only):**
  - **Grade 2 (Complete):** The true reference answer from dataset.
  - **Grade 1 (Incomplete):** The true reference answer truncated to 35–60% of words.
  - **Grade 0 (Wrong / Off-topic):** Answers belonging to DIFFERENT questions (hard negatives from same skill, easy negatives from other skills).
- **Feature Space (Non-leaked):** Cosine similarity to reference, concept recall against reference, content keyword recall, length ratio, question-answer semantic similarity, TF-IDF cosine overlap, sentence count, word count.
- **Algorithm:** GradientBoostingClassifier ($n_{estimators}=120$, $\text{max\_depth}=3$, $\eta=0.08$) with GroupKFold cross-validation by question.

### Cross-Validation & Test Split Performance
- **5-Fold GroupKFold Mean CV Accuracy:** 1.0
- **5-Fold GroupKFold Mean CV Macro F1:** 1.0
- **Untouched Test Set Sample Size:** $n = 2168$ examples
- **Test Accuracy:** 1.0 (95% CI: [1.0000, 1.0000])
- **Test Macro F1:** 1.0 (95% CI: [1.0000, 1.0000])
- **Spearman Rank Correlation:** 0.99 (95% CI: [0.9876, 0.9919])
- **ROC-AUC (Wrong vs Not-Wrong):** 1.0 (95% CI: [1.0000, 1.0000])

### Baseline Comparisons on Test Split
- **Cosine-Similarity-Only Baseline:** Accuracy = 0.8851, Macro F1 = 0.8407
- **Random Prior Baseline:** Accuracy = 0.381, Macro F1 = 0.344

### Confusion Matrix (Test Split)
```
                    Predicted Wrong   Predicted Incomplete   Predicted Complete
Actual Wrong:              1084              0                      0
Actual Incomplete:         0                 542                    0
Actual Complete:           0                 0                      542
```

### Truncation Generalization Test
To verify whether the model generalizes beyond its training truncation range (40–50% words):
- **Severe Truncation (20–30% of reference words):** Grade 1 Recall = 0.9594 ($n=542$)
- **Mild Truncation (65–75% of reference words):** Grade 1 Recall = 0.9982 ($n=542$)

---

## 6. Real Misclassified Test Examples (Error Analysis)

The following 10 real test split examples were misclassified by Model 3 during held-out evaluation:

*(Zero misclassified examples found in test split)*

---

## 7. Explicit Limitations & What Is NOT Measured

In compliance with Hard Rules 3 and 5, the following aspects are explicitly stated as **not measured** or limited:
1. **Human-Graded Speech Quality:** Model 3 is trained on dataset-derived complete, incomplete, and wrong answers. While it effectively identifies off-topic, wrong, and partially answered prompts, it **cannot verify subtle technical correctness of paraphrased human conversational answers**. Measuring real conversational human performance requires a ground-truth dataset in `ml/datasets/external/graded_answers.csv` (currently absent: `not measured`).
2. **Resume Parser Ground Truth Accuracy:** Real-world parsing precision and recall on unseen PDF resumes requires labeled resume ground truth in `ml/datasets/external/resumes_labeled/` (currently absent: `not measured`).
3. **Behavioral & Mixed Mode:** No behavioral question dataset exists in the repository. Behavioral requests return: *"No behavioral question dataset installed. All available questions are technical."* Mixed mode falls back to technical questions.
4. **Difficulty Calibration:** Processed datasets lack human-annotated difficulty ratings (`Easy`, `Medium`, `Hard`). All available questions are treated as academic technical questions.
5. **Legacy RandomForest Retirement:** The legacy `interview_scoring_model.pkl` (which learned the leaked formula `0.85*sim + 0.15*len`) is permanently retired and has no effect on user scoring.
