# Classical ML Model Comparison Table

| task | model | cv_5fold_f1_macro | val_accuracy | val_f1_macro | test_accuracy | test_precision_macro | test_recall_macro | test_f1_macro | lift_acc_vs_rule | lift_f1_vs_rule |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| difficulty | Rule-Only Baseline (Length+Surface Cues) | -- | 0.8137 | 0.8135 | 0.8000 | 0.8177 | 0.7980 | 0.8021 | 0.0000 | 0.0000 |
| difficulty | Logistic Regression | 0.8412 | 0.8631 | 0.8673 | 0.8038 | 0.8020 | 0.8079 | 0.8019 | 0.0038 | -0.0002 |
| difficulty | Linear SVM | 0.8458 | 0.8479 | 0.8543 | 0.7925 | 0.7904 | 0.7889 | 0.7877 | -0.0075 | -0.0144 |
| difficulty | Multinomial Naive Bayes | 0.7878 | 0.7871 | 0.7905 | 0.7472 | 0.7477 | 0.7500 | 0.7436 | -0.0528 | -0.0585 |
| difficulty | Random Forest | 0.8604 | 0.8593 | 0.8607 | 0.8264 | 0.8237 | 0.8320 | 0.8243 | 0.0264 | 0.0222 |
| difficulty | Gradient Boosting | 0.8580 | 0.8365 | 0.8382 | 0.8189 | 0.8159 | 0.8232 | 0.8177 | 0.0189 | 0.0156 |
| category | Rule-Only Baseline (Behavioral Phrases) | -- | 0.9852 | 0.8296 | 0.9926 | 0.9267 | 0.9267 | 0.9267 | 0.0000 | 0.0000 |
| category | Logistic Regression | 0.9682 | 0.9926 | 0.9356 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Linear SVM | 0.9671 | 0.9963 | 0.9657 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Multinomial Naive Bayes | 0.8427 | 0.9705 | 0.8105 | 0.9596 | 0.6944 | 0.9792 | 0.7694 | -0.0330 | -0.1573 |
| category | Random Forest | 0.9513 | 0.9889 | 0.8972 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0074 | 0.0733 |
| category | Gradient Boosting | 0.9479 | 0.9889 | 0.9089 | 0.9963 | 0.9375 | 0.9981 | 0.9657 | 0.0037 | 0.0390 |

