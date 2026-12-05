"""
Appendix B Benchmark: Runs the exact same TF-IDF(1,2-gram, max_features=8000, sublinear_tf)
+ Logistic Regression (5-fold StratifiedKFold GridSearchCV, seed=42) pipeline on a real,
verifiable public dataset: UCI SMS Spam Collection (Almeida & Hidalgo, 2011).
Saves results to reports/metrics.json under 'public_benchmark_uci_sms'.
"""

import io
import json
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "external" / "uci_sms_spam"
DATA_FILE = DATA_DIR / "SMSSpamCollection"
METRICS_JSON = ROOT / "reports" / "metrics.json"
UCI_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00228/smsspamcollection.zip"
SEED = 42


def ensure_dataset():
    if DATA_FILE.exists():
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(UCI_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        zf.extract("SMSSpamCollection", path=DATA_DIR)


def main():
    ensure_dataset()
    df = pd.read_csv(DATA_FILE, sep="\t", header=None, names=["label", "text"], encoding="utf-8")
    df["y"] = (df["label"].str.strip().str.lower() == "spam").astype(int)

    # 70 / 15 / 15 stratified split (seed=42)
    X_tr, X_tmp, y_tr, y_tmp = train_test_split(df["text"], df["y"], test_size=0.30, stratify=df["y"], random_state=SEED)
    X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.50, stratify=y_tmp, random_state=SEED)

    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, lowercase=True, strip_accents="unicode")),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED)),
    ])
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    gs = GridSearchCV(pipe, param_grid={"clf__C": [0.5, 1.0, 2.0, 4.0, 8.0]}, cv=cv, scoring="f1_macro", n_jobs=-1, refit=True)
    gs.fit(X_tr, y_tr)

    best_est = gs.best_estimator_
    va_pred = best_est.predict(X_va)
    te_pred = best_est.predict(X_te)
    te_prob = best_est.predict_proba(X_te)[:, 1]

    res = {
        "dataset_name": "UCI SMS Spam Collection (Almeida & Hidalgo, 2011)",
        "source_url": UCI_URL,
        "n_total": int(len(df)),
        "n_train": int(len(X_tr)),
        "n_val": int(len(X_va)),
        "n_test": int(len(X_te)),
        "spam_pct": round(float(df["y"].mean() * 100.0), 2),
        "best_params": gs.best_params_,
        "cv_f1_macro": round(float(gs.best_score_), 4),
        "val_accuracy": round(float(accuracy_score(y_va, va_pred)), 4),
        "val_macro_f1": round(float(f1_score(y_va, va_pred, average="macro")), 4),
        "test_accuracy": round(float(accuracy_score(y_te, te_pred)), 4),
        "test_precision_macro": round(float(precision_score(y_te, te_pred, average="macro")), 4),
        "test_recall_macro": round(float(recall_score(y_te, te_pred, average="macro")), 4),
        "test_macro_f1": round(float(f1_score(y_te, te_pred, average="macro")), 4),
        "test_roc_auc": round(float(roc_auc_score(y_te, te_prob)), 4),
    }
    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics["public_benchmark_uci_sms"] = res
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
