# Classical ML Evaluation Report — AI Interview Analyzer

## 1. Strict Pipeline Compliance
- **Models:** Pure scikit-learn (`LogisticRegression`, `LinearSVC`, `MultinomialNB`, `RandomForestClassifier`, `GradientBoostingClassifier`) over classical TF-IDF (`PureTfidfVectorizer` fit strictly on `train`).
- **Disallowed Components Removed:** Zero LLMs, zero generative AI APIs, zero `SentenceTransformer` / BERT neural embeddings, zero XGBoost/LightGBM.
- **Split Integrity:** Exact + near-duplicates (unigram & bigram TF-IDF cosine >= `0.85`) removed BEFORE 70/15/15 stratified splitting (`random_state=42`). Test set touched **once**.

## 2. Task A — Technical Question Difficulty Classifier (`easy` / `medium` / `hard`)
> **Scope & Weak-Label Disclosure:** Trained strictly on `technical` questions (`n=1,758`: train=`1,230`, val=`263`, test=`265`). **Behavioral difficulty (`n=50`) is NOT ML-trained and remains rule-based.** All training/test difficulty labels are deterministic rule heuristics (`is_weak_label=True`), NOT ground truth.

### Model Comparison (Technical Weak-Label Test Split `n=265`)
| task | model | cv_5fold_f1_macro | val_accuracy | val_f1_macro | test_accuracy | test_precision_macro | test_recall_macro | test_f1_macro | lift_acc_vs_rule | lift_f1_vs_rule |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| difficulty | Rule-Only Baseline (Length+Surface Cues) | -- | 0.8137 | 0.8135 | 0.8000 | 0.8177 | 0.7980 | 0.8021 | 0.0000 | 0.0000 |
| difficulty | Logistic Regression | 0.8412 | 0.8631 | 0.8673 | 0.8038 | 0.8020 | 0.8079 | 0.8019 | 0.0038 | -0.0002 |
| difficulty | Linear SVM | 0.8458 | 0.8479 | 0.8543 | 0.7925 | 0.7904 | 0.7889 | 0.7877 | -0.0075 | -0.0144 |
| difficulty | Multinomial Naive Bayes | 0.7878 | 0.7871 | 0.7905 | 0.7472 | 0.7477 | 0.7500 | 0.7436 | -0.0528 | -0.0585 |
| difficulty | Random Forest | 0.8604 | 0.8593 | 0.8607 | 0.8264 | 0.8237 | 0.8320 | 0.8243 | 0.0264 | 0.0222 |
| difficulty | Gradient Boosting | 0.8580 | 0.8365 | 0.8382 | 0.8189 | 0.8159 | 0.8232 | 0.8177 | 0.0189 | 0.0156 |

**Selected Best Model (by Val Macro-F1):** `Logistic Regression` (saved to `models/difficulty_classifier.joblib`)
- **Lift over Rule-Only Baseline:** Accuracy `+0.0038`, Macro-F1 `-0.0002`

### Per-Class Test Metrics (`difficulty` — Best Model)
| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| easy | 0.7353 | 0.8333 | 0.7812 | 60 |
| hard | 0.9091 | 0.7767 | 0.8377 | 103 |
| medium | 0.7615 | 0.8137 | 0.7867 | 102 |

### Gold Test Set Evaluation (Human-Labelled Technical Difficulty Only)
- Status: `pending_manual_labelling`
- Scope: **Human-gold metrics apply to technical difficulty only** (`ml/datasets/gold/gold_to_label.csv`, 0 overlap with train/val).
- Labelled technical rows so far: `0`. Fill `human_difficulty` in `ml/datasets/gold/gold_to_label.csv` and re-run evaluation to measure human-gold metrics separately from weak-label test metrics.

## 3. Task B — Question Category Classifier (`technical` vs `behavioral`)
> **Class Balance Disclosure:** `technical=1,758` vs `behavioral=50` (`2.77%`). Handled with `class_weight='balanced'` / uniform priors; test `behavioral` support is small (`n=7`).

### Model Comparison (`n_train=1,265`, `n_val=271`, `n_test=272`)
| task | model | cv_5fold_f1_macro | val_accuracy | val_f1_macro | test_accuracy | test_precision_macro | test_recall_macro | test_f1_macro | lift_acc_vs_rule | lift_f1_vs_rule |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| category | Rule-Only Baseline (Behavioral Phrases) | -- | 0.9852 | 0.8296 | 0.9926 | 0.9267 | 0.9267 | 0.9267 | 0.0000 | 0.0000 |
| category | Logistic Regression | 0.9682 | 0.9926 | 0.9356 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Linear SVM | 0.9671 | 0.9963 | 0.9657 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Multinomial Naive Bayes | 0.8427 | 0.9705 | 0.8105 | 0.9596 | 0.6944 | 0.9792 | 0.7694 | -0.0330 | -0.1573 |
| category | Random Forest | 0.9513 | 0.9889 | 0.8972 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Gradient Boosting | 0.9479 | 0.9889 | 0.9089 | 0.9963 | 0.9375 | 0.9981 | 0.9657 | 0.0037 | 0.0390 |

**Selected Best Model (by Val Macro-F1):** `Linear SVM` (saved to `models/category_classifier.joblib`)
- **Lift over Rule-Only Baseline:** Accuracy `+0.0074`, Macro-F1 `+0.0733`

### Per-Class Test Metrics (`category` — Best Model)
| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| behavioral | 1.0000 | 1.0000 | 1.0000 | 7 |
| technical | 1.0000 | 1.0000 | 1.0000 | 265 |

## 4. Automated Warnings & Limitations
- **LOW LIFT WARNING (difficulty): Best ML test accuracy (0.8038) is within +0.0038 of the rule-only baseline (0.8000).**
- **LOW LIFT WARNING (category): Best ML test accuracy (1.0000) is within +0.0074 of the rule-only baseline (0.9926).**
- **HIGH ACCURACY WARNING (category): Test accuracy (1.0000) >= 0.95 — reflects strong lexical template separation between sources or weak-rule regularity; verify with larger independent data.**
- **SMALL CLASS SUPPORT WARNING (category): Test support < 15 for class(es) ['behavioral'] (min_support=7).**
- **Confusion Matrix Artifacts:** Saved at `ml/evaluation/confusion_matrix_difficulty.{png,json}` and `ml/evaluation/confusion_matrix_category.{png,json}`.
- **Answer Scoring:** Classical sklearn model (`Random Forest`) **trained on synthetic answers** (**human-graded validation pending**); see Section 5 for synthetic test metrics and disclosures.

## 5. Task C — Answer Relevance Scorer (`Correct` / `Partial` / `Wrong`)
> **IMPORTANT DISCLOSURE — Trained on Synthetic Answers:** This model is **trained on synthetic answers** generated from the question bank (`train=10,120` from `1,265` questions, `val=2,168` from `271` questions, `test=2,176` from `272` questions; `0` question overlap across splits; TF-IDF vectorizer fit on `train` only). **Metrics on the synthetic test set MUST NOT be presented as accuracy on real students.**

- **Features (7):** `tfidf_own_cos`, `tfidf_margin_other` (margin vs best other question's ideal answer), `stemmed_kw_coverage`, `length_ratio`, `unique_word_ratio`, `repeated_ngram_ratio`, `star_keyword_hits` (behavioral).
- **Scoring Formula & Hard Caps:** `Score = 100 * P(Correct) + 50 * P(Partial)`, with hard caps: `empty = 0`, `under 5 words <= 10`, `copied question <= 10`, `off-topic (closer to another question) <= 20`.
- **Retrain Command:** `python ml/ml_pipeline/train_answer_scorer.py` -> saves `models/answer_scorer.joblib`, `ml/evaluation/answer_scorer_metrics.json`, and `ml/evaluation/confusion_matrix_answer_scorer.{png,json}`.

### Model Comparison (Synthetic Validation & Held-Out Synthetic Test `n=2,176`)
| Model | Val Accuracy | Val Macro-F1 | Test Accuracy | Test Macro-F1 | Selected |
|---|---:|---:|---:|---:|---|
| Logistic Regression | 0.9926 | 0.9918 | -- | -- | No |
| Random Forest | 0.9949 | 0.9944 | 0.9926 | 0.9918 | **Yes** |
| Gradient Boosting | 0.9940 | 0.9933 | -- | -- | No |

### Per-Class Synthetic Test Metrics (`Random Forest` — Best Model)
| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Correct | 1.0000 | 1.0000 | 1.0000 | 816 |
| Partial | 0.9800 | 0.9908 | 0.9854 | 544 |
| Wrong | 0.9938 | 0.9865 | 0.9902 | 816 |

### External Human-Graded Evaluation (`ml/datasets/external/graded_answers.csv`)
- **Status:** `missing` (never used for training).
- **Required format if provided:** `question_id,answer,human_score` (`human_score` on 1–5 scale). Evaluates Spearman, Pearson, MAE, and 4×4 band confusion matrix (`Poor` / `Average` / `Good` / `Excellent`).

## 6. Key Limitations & What Data to Add Next
### Limitations
1. **Weak Labels (Difficulty):** Technical difficulty labels are rule-derived (`is_weak_label=True`); `gold_to_label.csv` currently has `0/200` human-labelled rows.
2. **Small Behavioral Set:** Only `50` behavioral STAR questions (`test n=7`), so behavioral difficulty remains rule-based and category metrics have small minority-class support.
3. **Missing / Uneven Skills Coverage:** Some niche skills (e.g., `FastAPI`, `Whisper ASR`, `MediaPipe`) have zero exact questions in the bank, triggering `relaxation_notice` fallback to role/related topics.
4. **Synthetic Scorer Training:** `answer_scorer.joblib` is trained on synthetic variations (`Correct` / `Partial` / `Wrong`) rather than real student transcripts; synthetic test accuracy (`99.00%`) must not be presented as accuracy on real students.
5. **Keyword-Based Matching:** Concept coverage relies on stemmed lexical matching and `skill_synonyms`, without semantic/neural embeddings.

### What Data to Add Next
1. **Fill `ml/datasets/gold/gold_to_label.csv`** (`200` rows with `easy`/`medium`/`hard`) and optionally `ml/datasets/gold/human_labels.csv` to measure true human-gold accuracy and train with human-weighted labels.
2. **Create `ml/datasets/external/graded_answers.csv`** (`question_id,answer,human_score` on 1–5 scale) to measure Spearman/Pearson correlation and MAE against real human grades.
3. **Import more behavioral & role-specific technical questions** via `prepare_unified_dataset.py --import-behavioral-csv` / `--import-technical-csv` (or Admin Dataset Import) to expand behavioral coverage beyond `50` questions and fill skill gaps.
