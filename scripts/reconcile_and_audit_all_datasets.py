"""
Comprehensive dataset and model metrics auditor.
Inspects all CSV, JSON, and JSONL files in ml/.
Computes exact record counts, hash deduplication, overlap,
and verifies model evaluation outputs.
"""

import os
import json
import hashlib
import pandas as pd
import numpy as np

def hash_text(text):
    if not isinstance(text, str):
        text = str(text)
    return hashlib.md5(text.strip().lower().encode("utf-8")).hexdigest()

def inspect_file(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".csv":
        df = pd.read_csv(filepath)
        return len(df), list(df.columns), df
    elif ext == ".jsonl":
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [json.loads(line) for line in f if line.strip()]
        df = pd.DataFrame(lines)
        return len(lines), list(df.columns) if lines else [], df
    elif ext == ".json":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            df = pd.DataFrame(data)
            return len(data), list(df.columns) if data else [], df
        elif isinstance(data, dict):
            return len(data), list(data.keys()), data
    return 0, [], None

print("=== PROGRAMMATIC DATASET AUDIT ===")

dataset_files = [
    # Raw / QA files
    ("ml/datasets/qa/train.jsonl", "Academic Raw Train QA"),
    ("ml/datasets/qa/val.jsonl", "Academic Raw Val QA"),
    ("ml/datasets/qa/test.jsonl", "Academic Raw Test QA"),
    ("ml/datasets/qa/hf_train.jsonl", "HuggingFace Conversational Train"),
    ("ml/datasets/qa/hf_val.jsonl", "HuggingFace Conversational Val"),
    ("ml/datasets/qa/questions.json", "Extracted Questions Bank"),
    ("ml/datasets/qa/qa_pairs.json", "Extracted QA Pairs"),
    
    # Processed Text
    ("ml/datasets/processed/train_processed.csv", "Academic Processed Train"),
    ("ml/datasets/processed/val_processed.csv", "Academic Processed Val"),
    ("ml/datasets/processed/test_processed.csv", "Academic Processed Test"),
    
    # Extracted Features
    ("ml/datasets/features/train_features.csv", "Academic Features Train"),
    ("ml/datasets/features/val_features.csv", "Academic Features Val"),
    ("ml/datasets/features/test_features.csv", "Academic Features Test"),
    
    # Scored Features for Scoring Models
    ("ml/datasets/features/train_scored.csv", "Production Training Scored Corpus"),
    ("ml/datasets/features/val_scored.csv", "Validation Scored Corpus"),
    ("ml/datasets/features/test_scored.csv", "Independent Test Scored Corpus"),
    
    # Other
    ("ml/datasets/text_features.csv", "Text Features"),
]

records_summary = []

for rel_path, desc in dataset_files:
    if os.path.exists(rel_path):
        count, cols, data = inspect_file(rel_path)
        records_summary.append({
            "rel_path": rel_path,
            "desc": desc,
            "count": count,
            "cols": cols,
            "data": data
        })
        print(f"{desc} ({rel_path}): {count} records | Columns: {len(cols)}")
    else:
        print(f"MISSING: {rel_path}")

print("\n=== DETAILED ANALYSIS OF PROCESSED & SCORED FILES ===")
# Academic train, val, test
train_proc = pd.read_csv("ml/datasets/processed/train_processed.csv")
val_proc = pd.read_csv("ml/datasets/processed/val_processed.csv")
test_proc = pd.read_csv("ml/datasets/processed/test_processed.csv")

print(f"Academic train_processed: {len(train_proc)} rows")
print(f"Academic val_processed: {len(val_proc)} rows")
print(f"Academic test_processed: {len(test_proc)} rows")
print(f"Academic sum: {len(train_proc) + len(val_proc) + len(test_proc)}")

# Production train_scored, val_scored, test_scored
train_scored = pd.read_csv("ml/datasets/features/train_scored.csv")
val_scored = pd.read_csv("ml/datasets/features/val_scored.csv")
test_scored = pd.read_csv("ml/datasets/features/test_scored.csv")

print(f"\nProduction train_scored: {len(train_scored)} rows | Columns: {list(train_scored.columns)}")
print(f"val_scored: {len(val_scored)} rows | Columns: {list(val_scored.columns)}")
print(f"test_scored: {len(test_scored)} rows | Columns: {list(test_scored.columns)}")

# Check target score summary in train_scored and test_scored
for col in ["score", "target_score"]:
    if col in train_scored.columns:
        print(f"train_scored['{col}'] range: min={train_scored[col].min()}, max={train_scored[col].max()}, mean={train_scored[col].mean():.2f}")
    if col in test_scored.columns:
        print(f"test_scored['{col}'] range: min={test_scored[col].min()}, max={test_scored[col].max()}, mean={test_scored[col].mean():.2f}")

# Check overlap / contamination between train_scored and test_scored
train_hashes = set()
for _, row in train_scored.iterrows():
    # hash question + answer if present, or all text columns
    text_content = ""
    for c in ["question", "answer", "reference_answer", "candidate_answer"]:
        if c in train_scored.columns:
            text_content += str(row[c]) + "||"
    if not text_content:
        text_content = str(tuple(row.values))
    train_hashes.add(hash_text(text_content))

test_hashes = set()
for _, row in test_scored.iterrows():
    text_content = ""
    for c in ["question", "answer", "reference_answer", "candidate_answer"]:
        if c in test_scored.columns:
            text_content += str(row[c]) + "||"
    if not text_content:
        text_content = str(tuple(row.values))
    test_hashes.add(hash_text(text_content))

overlap = train_hashes.intersection(test_hashes)
print(f"Overlap between train_scored and test_scored: {len(overlap)} records")

print("\n=== MODEL METADATA & EVALUATION JSON INSPECTION ===")
if os.path.exists("ml/models/scoring_model_metrics.json"):
    with open("ml/models/scoring_model_metrics.json", "r") as f:
        metrics = json.load(f)
    print("ml/models/scoring_model_metrics.json:")
    print(json.dumps(metrics, indent=2))

if os.path.exists("ml/models/model_metadata.json"):
    with open("ml/models/model_metadata.json", "r") as f:
        meta = json.load(f)
    print("\nml/models/model_metadata.json keys:", list(meta.keys()))
    for k in ["scoring_model", "academic_models", "vif"]:
        if k in meta:
            print(f"meta['{k}']:", json.dumps(meta[k], indent=2)[:300])

