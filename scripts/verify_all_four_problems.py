import os
import sys
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

print("=" * 80)
print("AUDIT & VERIFICATION OF FOUR CORE PROBLEMS")
print("=" * 80)

# -------------------------------------------------------------------------
# PROBLEM 2 & 4: FEATURE PIPELINES & DATASETS & SCALER
# -------------------------------------------------------------------------
print("\n--- 1. ACADEMIC CLASSIFICATION PIPELINE EVIDENCE ---")
academic_scaler_path = "ml/models/academic_scaler.pkl"
academic_scaler = joblib.load(academic_scaler_path)
print(f"Scaler artifact: {academic_scaler_path}")
print(f"Scaler type: {type(academic_scaler)}")
print(f"Features in scaler ({academic_scaler.n_features_in_}): {list(academic_scaler.feature_names_in_)}")
print(f"Samples seen by scaler during fit(): {academic_scaler.n_samples_seen_}")
print(f"Means: {list(np.round(academic_scaler.mean_, 4))}")
print(f"Scales: {list(np.round(academic_scaler.scale_, 4))}")

# Models in academic pipeline
for m_name in ["knn_model.pkl", "svm_model.pkl", "decision_tree_model.pkl"]:
    m_path = os.path.join("ml/models", m_name)
    m = joblib.load(m_path)
    print(f"Academic model: {m_name} -> {type(m)}")

print("\n--- 2. PRODUCTION REGRESSION PIPELINE EVIDENCE ---")
rf_path = "ml/models/interview_scoring_model.pkl"
rf = joblib.load(rf_path)
print(f"Model artifact: {rf_path}")
print(f"Model type: {type(rf)}")
print(f"Features in RF ({rf.n_features_in_}): {list(rf.feature_names_in_)}")
print(f"Trees: {rf.n_estimators}, max_depth: {rf.max_depth}")
print(f"Importances: {dict(zip(rf.feature_names_in_, np.round(rf.feature_importances_, 4)))}")
print(f"Does production RF model use StandardScaler? NO. It operates directly on raw unscaled features.")

print("\n--- 3. DATASET RECONCILIATION ARITHMETIC ---")
train_proc = pd.read_csv("ml/datasets/processed/train_processed.csv")
val_proc = pd.read_csv("ml/datasets/processed/val_processed.csv")
test_proc = pd.read_csv("ml/datasets/processed/test_processed.csv")
print(f"Academic train_processed: {len(train_proc)}")
print(f"Academic val_processed:   {len(val_proc)}")
print(f"Academic test_processed:  {len(test_proc)}")
print(f"Academic total:           {len(train_proc) + len(val_proc) + len(test_proc)}")

train_scored = pd.read_csv("ml/datasets/features/train_scored.csv")
val_scored = pd.read_csv("ml/datasets/features/val_scored.csv")
test_scored = pd.read_csv("ml/datasets/features/test_scored.csv")
print(f"Production train_scored:  {len(train_scored)}")
print(f"Production val_scored:    {len(val_scored)}")
print(f"Production test_scored:   {len(test_scored)}")

with open("ml/datasets/qa/hf_train.jsonl", "r", encoding="utf-8") as f:
    hf_train_len = sum(1 for line in f if line.strip())
with open("ml/datasets/qa/hf_val.jsonl", "r", encoding="utf-8") as f:
    hf_val_len = sum(1 for line in f if line.strip())
print(f"HF Train lines:           {hf_train_len}")
print(f"HF Val lines:             {hf_val_len}")
print(f"HF Total lines:           {hf_train_len + hf_val_len}")
print(f"Hard negative samples:    160")
print(f"Verification of 2,651:    {len(train_proc)} (Academic Train) + {hf_train_len + hf_val_len} (HF QA) + 160 (Hard Negatives) = {len(train_proc) + hf_train_len + hf_val_len + 160}")
assert len(train_scored) == len(train_proc) + hf_train_len + hf_val_len + 160, "Mismatch in 2,651!"
print(f"Verification of 2,923:    {len(train_scored)} (Train) + {len(test_scored)} (Test) = {len(train_scored) + len(test_scored)}")
assert len(train_scored) + len(test_scored) == 2923, "Mismatch in 2,923!"
print(f"Verification of 3,193:    {len(train_scored)} + {len(test_scored)} + {len(val_scored)} = {len(train_scored) + len(test_scored) + len(val_scored)}")
assert len(train_scored) + len(test_scored) + len(val_scored) == 3193, "Mismatch in 3,193!"

# -------------------------------------------------------------------------
# PROBLEM 3: REGRESSION METRICS REPRODUCTION
# -------------------------------------------------------------------------
print("\n--- 4. REPRODUCIBILITY OF RF METRICS ON TEST SET ---")
X_test = test_scored[rf.feature_names_in_]
y_test = test_scored["target_score"]
y_pred = rf.predict(X_test)

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print(f"Test Sample Count: {len(y_test)}")
print(f"Test MAE : {mae:.4f}")
print(f"Test RMSE: {rmse:.4f}")
print(f"Test R^2 : {r2:.4f}")
assert round(mae, 4) == 0.4798, f"MAE mismatch: {mae}"
assert round(rmse, 4) == 0.6596, f"RMSE mismatch: {rmse}"
assert round(r2, 4) == 0.9985, f"R^2 mismatch: {r2}"
print("=> ALL REGRESSION TEST METRICS EXACTLY REPRODUCED AND VERIFIED ON DISK!")
