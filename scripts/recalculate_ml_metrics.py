"""
Direct independent recalculation of ML metrics from saved model and test set.
Validates zero data fabrication.
"""

import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

model_path = "ml/models/interview_scoring_model.pkl"
test_path = "ml/datasets/features/test_scored.csv"

print(f"Loading model: {model_path}")
model = joblib.load(model_path)
print(f"Model class: {type(model).__name__}")
if hasattr(model, "n_estimators"):
    print(f"n_estimators: {model.n_estimators}, max_depth: {model.max_depth}")

print(f"\nLoading test data: {test_path}")
df_test = pd.read_csv(test_path)
print(f"Test rows: {len(df_test)}")

features = [
    "semantic_similarity",
    "question_length",
    "answer_length",
    "concept_coverage",
    "keyword_alignment",
    "technical_depth"
]

X_test = df_test[features]
y_test = df_test["target_score"]

print("\nRunning inference on X_test...")
y_pred = model.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print(f"Recalculated Test MAE:  {mae:.4f}")
print(f"Recalculated Test RMSE: {rmse:.4f}")
print(f"Recalculated Test R2:   {r2:.4f}")

# Check feature importances
if hasattr(model, "feature_importances_"):
    print("\nEmpirical Feature Importances (Impurity-based variance reduction):")
    for feat, imp in zip(features, model.feature_importances_):
        print(f"  {feat:20s}: {imp:.4f} ({imp*100:.2f}%)")
    print(f"  Total: {sum(model.feature_importances_):.4f}")

# Target scale check
print(f"\nTarget Variable Statistics:")
print(f"  Min: {y_test.min():.2f}")
print(f"  Max: {y_test.max():.2f}")
print(f"  Mean: {y_test.mean():.2f}")
print(f"  Std: {y_test.std():.2f}")

# Prediction Statistics
print(f"\nPrediction Statistics:")
print(f"  Min: {y_pred.min():.2f}")
print(f"  Max: {y_pred.max():.2f}")
print(f"  Mean: {y_pred.mean():.2f}")
print(f"  Std: {y_pred.std():.2f}")
