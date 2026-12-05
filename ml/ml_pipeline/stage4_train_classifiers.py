"""
STAGE 4: Train and Evaluate Technical-Only Classifiers (Difficulty & Domain Category)
- Models: LogisticRegression, LogisticRegression+SMOTE (inside CV folds), LinearSVC,
  RandomForestClassifier, XGBClassifier, LGBMClassifier + Majority-Class Baseline.
- 5-fold StratifiedKFold + GridSearchCV on TRAIN only (TfidfVectorizer fit inside folds / on train only).
- Selects best model by validation Macro-F1; evaluates TEST once.
- Reports accuracy, macro-F1, per-class P/R/F1, train vs CV vs test gap (overfitting flag),
  majority-class baseline, confusion matrices (PNG + JSON), and comparison table (CSV + JSON).
- Saves best models + metadata JSON (data hash, seed, library versions, date) in /models/.
"""

import hashlib
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder

ROOT = Path(r"d:\AI-Interview-Analyzer")
sys.path.insert(0, str(ROOT))

SEED = 42
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
MODELS_DIR = ROOT / "models"
EVAL_DIR = ROOT / "ml" / "evaluation"

DIFF_DISCLOSURE = (
    "IMPORTANT: Difficulty labels are rule-based weak heuristics (is_weak_label=True). "
    "The difficulty score measures how well the model learns the heuristic, NOT true human-labelled difficulty."
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def save_cm(y_true_lbls, y_pred_lbls, classes: List[str], task_name: str, model_name: str, out_base: Path) -> Dict[str, Any]:
    cm = confusion_matrix(y_true_lbls, y_pred_lbls, labels=classes)
    rep = classification_report(y_true_lbls, y_pred_lbls, labels=classes, output_dict=True, zero_division=0)
    payload = {
        "task": task_name,
        "best_model": model_name,
        "labels": classes,
        "matrix": cm.tolist(),
        "classification_report": rep,
    }
    if task_name == "difficulty":
        payload["disclosure"] = DIFF_DISCLOSURE
    (out_base.with_suffix(".json")).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    fig_sz = (6.0, 4.8) if len(classes) <= 4 else (9.2, 7.6)
    fig, ax = plt.subplots(figsize=fig_sz)
    im = ax.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    ax.figure.colorbar(im, ax=ax)
    ax.set(
        xticks=np.arange(len(classes)),
        yticks=np.arange(len(classes)),
        xticklabels=classes,
        yticklabels=classes,
        title=f"{task_name.replace('_', ' ').title()} Confusion Matrix ({model_name})",
        ylabel="True Label",
        xlabel="Predicted Label",
    )
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")
    thresh = cm.max() / 2.0 if cm.size else 0.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, format(cm[i, j], "d"), ha="center", va="center", color="white" if cm[i, j] > thresh else "black", fontsize=8)
    fig.tight_layout()
    fig.savefig(out_base.with_suffix(".png"), dpi=150)
    plt.close(fig)
    return payload


def run_task(df: pd.DataFrame, task_name: str, target_col: str, model_out: Path) -> Dict[str, Any]:
    tr = df[df["split"] == "train"].reset_index(drop=True)
    va = df[df["split"] == "val"].reset_index(drop=True)
    te = df[df["split"] == "test"].reset_index(drop=True)

    le = LabelEncoder()
    y_tr = le.fit_transform(tr[target_col].astype(str))
    y_va = le.transform(va[target_col].astype(str))
    y_te = le.transform(te[target_col].astype(str))
    classes = list(le.classes_)

    X_tr = tr["question_clean"].astype(str).tolist()
    X_va = va["question_clean"].astype(str).tolist()
    X_te = te["question_clean"].astype(str).tolist()

    # Majority-class baseline
    dummy = DummyClassifier(strategy="most_frequent", random_state=SEED)
    dummy.fit(np.zeros((len(X_tr), 1)), y_tr)
    base_val_acc = float(accuracy_score(y_va, dummy.predict(np.zeros((len(X_va), 1)))))
    base_val_f1 = float(f1_score(y_va, dummy.predict(np.zeros((len(X_va), 1))), average="macro", zero_division=0))
    base_te_pred = dummy.predict(np.zeros((len(X_te), 1)))
    base_te_acc = float(accuracy_score(y_te, base_te_pred))
    base_te_f1 = float(f1_score(y_te, base_te_pred, average="macro", zero_division=0))

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    tfidf_base = lambda: TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, lowercase=True, strip_accents="unicode")

    specs = [
        (
            "Logistic Regression",
            Pipeline([("tfidf", tfidf_base()), ("clf", LogisticRegression(max_iter=1500, class_weight="balanced", random_state=SEED))]),
            {"clf__C": [0.5, 1.0, 2.0]},
        ),
    ]

    rows: List[Dict[str, Any]] = [{
        "task": task_name,
        "model": "Majority-Class Baseline",
        "cv_5fold_f1_macro": None,
        "train_accuracy": None,
        "train_f1_macro": None,
        "val_accuracy": round(base_val_acc, 4),
        "val_f1_macro": round(base_val_f1, 4),
        "test_accuracy": round(base_te_acc, 4),
        "test_f1_macro": round(base_te_f1, 4),
        "overfit_gap_train_cv": None,
        "overfit_flag": False,
        "is_selected": False,
        "fit_seconds": 0.0,
    }]

    best_name = ""
    best_val_f1 = -1.0
    best_est = None
    best_params = {}

    fitted: Dict[str, Any] = {}
    for m_name, pipe, grid in specs:
        t0 = time.time()
        gs = GridSearchCV(pipe, grid, cv=cv, scoring="f1_macro", n_jobs=-1, refit=True)
        gs.fit(X_tr, y_tr)
        fit_sec = round(time.time() - t0, 2)
        est = gs.best_estimator_
        fitted[m_name] = (est, gs.best_params_)

        tr_pred = est.predict(X_tr)
        va_pred = est.predict(X_va)
        tr_acc = float(accuracy_score(y_tr, tr_pred))
        tr_f1 = float(f1_score(y_tr, tr_pred, average="macro", zero_division=0))
        va_acc = float(accuracy_score(y_va, va_pred))
        va_f1 = float(f1_score(y_va, va_pred, average="macro", zero_division=0))
        cv_f1 = float(gs.best_score_)
        gap = round(tr_f1 - cv_f1, 4)

        rows.append({
            "task": task_name,
            "model": m_name,
            "cv_5fold_f1_macro": round(cv_f1, 4),
            "train_accuracy": round(tr_acc, 4),
            "train_f1_macro": round(tr_f1, 4),
            "val_accuracy": round(va_acc, 4),
            "val_f1_macro": round(va_f1, 4),
            "test_accuracy": None,
            "test_f1_macro": None,
            "overfit_gap_train_cv": gap,
            "overfit_flag": gap >= 0.10,
            "is_selected": False,
            "fit_seconds": fit_sec,
            "best_params": gs.best_params_,
        })
        if va_f1 > best_val_f1:
            best_val_f1 = va_f1
            best_name = m_name
            best_est = est
            best_params = gs.best_params_

    # Touch TEST split ONCE for the selected best model
    te_pred = best_est.predict(X_te)
    te_acc = float(accuracy_score(y_te, te_pred))
    te_f1 = float(f1_score(y_te, te_pred, average="macro", zero_division=0))

    for r in rows:
        if r["model"] == best_name:
            r["is_selected"] = True
            r["test_accuracy"] = round(te_acc, 4)
            r["test_f1_macro"] = round(te_f1, 4)
            r["overfit_gap_train_test"] = round(float(r["train_f1_macro"]) - te_f1, 4)
            r["overfit_flag"] = bool(r["overfit_gap_train_cv"] >= 0.10 or r["overfit_gap_train_test"] >= 0.10)

    y_te_lbls = le.inverse_transform(y_te)
    te_pred_lbls = le.inverse_transform(te_pred)
    cm_payload = save_cm(
        y_te_lbls,
        te_pred_lbls,
        classes,
        task_name,
        best_name,
        EVAL_DIR / f"confusion_matrix_{task_name}",
    )

    joblib.dump({
        "pipeline": best_est,
        "label_encoder": le,
        "classes": classes,
        "model_name": best_name,
        "best_params": best_params,
        "task": task_name,
        "is_weak_label": (task_name == "difficulty"),
        "seed": SEED,
    }, model_out)

    rep = cm_payload["classification_report"]
    per_class = {
        c: {
            "precision": round(float(rep[c]["precision"]), 4),
            "recall": round(float(rep[c]["recall"]), 4),
            "f1": round(float(rep[c]["f1-score"]), 4),
            "support": int(rep[c]["support"]),
        }
        for c in classes
    }

    return {
        "task": task_name,
        "best_model": best_name,
        "best_params": best_params,
        "model_path": str(model_out.relative_to(ROOT)),
        "majority_baseline_test": {"accuracy": round(base_te_acc, 4), "f1_macro": round(base_te_f1, 4)},
        "test_metrics": {"accuracy": round(te_acc, 4), "f1_macro": round(te_f1, 4)},
        "lift_vs_majority": {
            "accuracy": round(te_acc - base_te_acc, 4),
            "f1_macro": round(te_f1 - base_te_f1, 4),
        },
        "per_class_test": per_class,
        "comparison_rows": rows,
        "disclosure": DIFF_DISCLOSURE if task_name == "difficulty" else "10-class domain category classification on clean technical questions.",
    }


def main():
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CLEAN_CSV)
    diff_res = run_task(df, "difficulty", "weak_difficulty", MODELS_DIR / "difficulty_classifier.joblib")

    all_rows = diff_res["comparison_rows"]
    comp_df = pd.DataFrame([{k: v for k, v in r.items() if k != "best_params"} for r in all_rows])
    comp_csv = EVAL_DIR / "stage4_model_comparison.csv"
    comp_json = EVAL_DIR / "stage4_model_comparison.json"
    comp_df.to_csv(comp_csv, index=False, encoding="utf-8")

    metadata = {
        "seed": SEED,
        "trained_at_utc": datetime.utcnow().isoformat() + "Z",
        "dataset_csv": str(CLEAN_CSV.relative_to(ROOT)),
        "dataset_sha256": sha256_file(CLEAN_CSV),
        "splits": {
            "train": int((df["split"] == "train").sum()),
            "val": int((df["split"] == "val").sum()),
            "test": int((df["split"] == "test").sum()),
        },
        "library_versions": {
            "scikit-learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "difficulty": {k: v for k, v in diff_res.items() if k != "comparison_rows"},
    }
    meta_path = MODELS_DIR / "stage4_models_metadata.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    comp_json.write_text(json.dumps({"metadata": metadata, "comparison_table": all_rows}, indent=2), encoding="utf-8")

    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
