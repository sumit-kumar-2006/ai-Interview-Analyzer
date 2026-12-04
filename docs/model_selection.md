# Model Selection Rationale (`docs/model_selection.md`)

## 1. Selection Criterion
Per standard ML evaluation protocol, all candidate models were tuned via **5-fold Stratified Cross-Validation** (`GridSearchCV`, `random_state=42`, scored on **Macro-F1**) on the training split (`n = 1,247`) with `TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True)` fitted strictly inside each training fold.

The production model was selected **exclusively by Validation Macro-F1** (`n = 266`) before evaluating the held-out Test split (`n = 255`) once. Macro-F1 was chosen over accuracy because `weak_difficulty` is imbalanced (`easy = 109`, `medium = 968`, `hard = 691`), so majority-class guessing already achieves `54.12%` accuracy while scoring only `0.2341` Macro-F1.

## 2. Model Comparison Summary
| Model | Best Params | 5-Fold CV F1 (mean ± std) | Val Acc | **Val Macro-F1** | Test Acc | Test Macro-F1 | Test ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| Majority Baseline | — | — | 0.5414 | 0.2341 | 0.5412 | 0.2341 | — |
| **Logistic Regression** | `C=4.0` | **0.7401 ± 0.0351** | **0.8496** | **0.7611** | **0.8863** | **0.8203** | **0.9640** |
| Linear SVM (SVC) | `C=2.0` | 0.7220 ± 0.0220 | 0.8496 | 0.7329 | 0.8588 | 0.7639 | 0.9625 |
| Decision Tree | `max_depth=40, min_samples_leaf=1` | 0.7003 ± 0.0283 | 0.7970 | 0.6738 | 0.8392 | 0.7559 | 0.8512 |
| KNN (Cosine) | `n_neighbors=5` | 0.6537 ± 0.0345 | 0.7632 | 0.6534 | 0.7804 | 0.6323 | 0.8701 |
| Multinomial Naive Bayes | `alpha=0.1` | 0.5879 ± 0.0533 | 0.7857 | 0.6525 | 0.7882 | 0.5816 | 0.9282 |

## 3. Why Logistic Regression Was Selected
1. **Highest Validation Macro-F1 (`0.7611`) and 5-Fold CV Macro-F1 (`0.7401 ± 0.0351`):** Outperforms Linear SVM (`0.7329`), Decision Tree (`0.6738`), KNN (`0.6534`), and Multinomial Naive Bayes (`0.6525`) on unseen validation data.
2. **Calibrated Probabilities & Interpretability:** Provides native `predict_proba()` confidence scores for Admin question difficulty suggestions and clear per-class TF-IDF feature weights.
3. **Strong Held-Out Generalization & Bootstrap CI:** On the held-out test set (`n = 255`), achieves **88.63% accuracy** (`95% CI [0.8471, 0.9255]`), **0.8203 Macro-F1** (`95% CI [0.7236, 0.8938]`), and **0.9640 Macro ROC-AUC**.
4. **Honest Overfitting Note:** Training accuracy (`0.9984`) exceeds CV/Validation scores due to high-dimensional sparse TF-IDF n-grams (`8,000` features on `1,247` samples), which is mitigated by L2 regularization (`C=4.0`) and monitored via the learning curve.
