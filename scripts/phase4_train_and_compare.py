"""
Phase 4: Model Building, Tuning, Comparison & Single-Source-of-Truth Artifacts.
Uses the exact clean split (train=1247 / val=266 / test=255) from clean_technical_dataset.csv
and TfidfVectorizer(ngram_range=(1,2), max_features=8000, sublinear_tf=True) inside sklearn Pipelines.

Models (5 ML algorithms + Majority Baseline):
  1. Majority Baseline (DummyClassifier)
  2. Logistic Regression (class_weight='balanced', C in [0.5, 1, 2, 4, 8])
  3. Linear SVM (LinearSVC class_weight='balanced', C in [0.25, 0.5, 1, 2, 4])
  4. Multinomial Naive Bayes (alpha in [0.1, 0.25, 0.5, 1.0, 2.0])
  5. KNN (metric='cosine', n_neighbors in [3, 5, 9, 15, 25])
  6. Decision Tree (class_weight='balanced', max_depth x min_samples_leaf)

Selects best model by validation macro-F1 (never test), evaluates on test ONCE,
computes 1000-resample 95% bootstrap CI for best model, updates models/difficulty_classifier.joblib,
and saves CSV + 300-DPI seaborn/matplotlib figures + reports/metrics.json.
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, List

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
    auc,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, learning_curve
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, label_binarize
from sklearn.svm import LinearSVC
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
FIG_DIR = ROOT / "reports" / "figures"
COMP_CSV = ROOT / "reports" / "model_comparison.csv"
METRICS_JSON = ROOT / "reports" / "metrics.json"
MODEL_OUT = ROOT / "models" / "difficulty_classifier.joblib"

SEED = 42
CLASS_ORDER = ["easy", "medium", "hard"]
DISPLAY_ORDER = ["Easy", "Medium", "Hard"]


def make_tfidf() -> TfidfVectorizer:
    return TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=8000,
        sublinear_tf=True,
        lowercase=True,
        strip_accents="unicode",
    )


def compute_scores_for_roc(est, X) -> np.ndarray | None:
    if hasattr(est, "predict_proba"):
        return est.predict_proba(X)
    if hasattr(est, "decision_function"):
        dec = est.decision_function(X)
        # Softmax row-wise for multi-class ROC-AUC
        exp_d = np.exp(dec - np.max(dec, axis=1, keepdims=True))
        return exp_d / np.sum(exp_d, axis=1, keepdims=True)
    return None


def bootstrap_ci(y_true: np.ndarray, y_pred: np.ndarray, n_boot: int = 1000, seed: int = SEED) -> Dict[str, List[float]]:
    rng = np.random.default_rng(seed)
    n = len(y_true)
    accs, f1s = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yt, yp = y_true[idx], y_pred[idx]
        accs.append(accuracy_score(yt, yp))
        f1s.append(f1_score(yt, yp, average="macro", zero_division=0))
    return {
        "accuracy_95ci": [round(float(np.percentile(accs, 2.5)), 4), round(float(np.percentile(accs, 97.5)), 4)],
        "macro_f1_95ci": [round(float(np.percentile(f1s, 2.5)), 4), round(float(np.percentile(f1s, 97.5)), 4)],
    }


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font_scale=1.0)

    df = pd.read_csv(CLEAN_CSV)
    tr = df[df["split"] == "train"].reset_index(drop=True)
    va = df[df["split"] == "val"].reset_index(drop=True)
    te = df[df["split"] == "test"].reset_index(drop=True)

    # Fixed label encoding in Easy(0), Medium(1), Hard(2) order
    le = LabelEncoder()
    le.fit(CLASS_ORDER)
    le.classes_ = np.array(CLASS_ORDER)

    y_tr = le.transform(tr["weak_difficulty"].astype(str).str.lower())
    y_va = le.transform(va["weak_difficulty"].astype(str).str.lower())
    y_te = le.transform(te["weak_difficulty"].astype(str).str.lower())

    X_tr = tr["question_clean"].astype(str).tolist()
    X_va = va["question_clean"].astype(str).tolist()
    X_te = te["question_clean"].astype(str).tolist()

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    model_specs = [
        (
            "Majority Baseline",
            Pipeline([("tfidf", make_tfidf()), ("clf", DummyClassifier(strategy="most_frequent", random_state=SEED))]),
            {},
        ),
        (
            "Logistic Regression",
            Pipeline([("tfidf", make_tfidf()), ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, random_state=SEED))]),
            {"clf__C": [0.5, 1.0, 2.0, 4.0, 8.0]},
        ),
        (
            "Linear SVM (SVC)",
            Pipeline([("tfidf", make_tfidf()), ("clf", LinearSVC(class_weight="balanced", max_iter=3000, random_state=SEED))]),
            {"clf__C": [0.25, 0.5, 1.0, 2.0, 4.0]},
        ),
        (
            "Multinomial Naive Bayes",
            Pipeline([("tfidf", make_tfidf()), ("clf", MultinomialNB())]),
            {"clf__alpha": [0.1, 0.25, 0.5, 1.0, 2.0]},
        ),
        (
            "KNN (Cosine)",
            Pipeline([("tfidf", make_tfidf()), ("clf", KNeighborsClassifier(metric="cosine"))]),
            {"clf__n_neighbors": [3, 5, 9, 15, 25]},
        ),
        (
            "Decision Tree",
            Pipeline([("tfidf", make_tfidf()), ("clf", DecisionTreeClassifier(class_weight="balanced", random_state=SEED))]),
            {"clf__max_depth": [10, 20, 40, None], "clf__min_samples_leaf": [1, 3, 5]},
        ),
    ]

    results: List[Dict[str, Any]] = []
    fitted_estimators: Dict[str, Any] = {}
    grid_objects: Dict[str, Any] = {}
    cms: Dict[str, np.ndarray] = {}
    roc_data: Dict[str, Any] = {}

    for name, pipe, param_grid in model_specs:
        t0 = time.perf_counter()
        if param_grid:
            gs = GridSearchCV(pipe, param_grid=param_grid, cv=cv, scoring="f1_macro", n_jobs=-1, refit=True)
            gs.fit(X_tr, y_tr)
            best_est = gs.best_estimator_
            best_idx = gs.best_index_
            cv_mean = round(float(gs.cv_results_["mean_test_score"][best_idx]), 4)
            cv_std = round(float(gs.cv_results_["std_test_score"][best_idx]), 4)
            best_params = gs.best_params_
            grid_objects[name] = gs
        else:
            pipe.fit(X_tr, y_tr)
            best_est = pipe
            cv_mean, cv_std = None, None
            best_params = {}
        fit_sec = round(time.perf_counter() - t0, 3)

        tr_pred = best_est.predict(X_tr)
        va_pred = best_est.predict(X_va)
        # Touch test ONCE after hyperparameter selection
        te_pred = best_est.predict(X_te)

        tr_acc = round(float(accuracy_score(y_tr, tr_pred)), 4)
        va_acc = round(float(accuracy_score(y_va, va_pred)), 4)
        va_f1 = round(float(f1_score(y_va, va_pred, average="macro", zero_division=0)), 4)

        te_acc = round(float(accuracy_score(y_te, te_pred)), 4)
        te_prec = round(float(precision_score(y_te, te_pred, average="macro", zero_division=0)), 4)
        te_rec = round(float(recall_score(y_te, te_pred, average="macro", zero_division=0)), 4)
        te_f1 = round(float(f1_score(y_te, te_pred, average="macro", zero_division=0)), 4)

        probs = compute_scores_for_roc(best_est, X_te)
        te_roc = None
        if probs is not None and name != "Majority Baseline":
            te_roc = round(float(roc_auc_score(y_te, probs, multi_class="ovr", average="macro")), 4)
            roc_data[name] = probs

        cm = confusion_matrix(y_te, te_pred, labels=[0, 1, 2])
        cms[name] = cm
        fitted_estimators[name] = best_est

        results.append({
            "model": name,
            "best_params": json.dumps(best_params),
            "cv_f1_mean": cv_mean,
            "cv_f1_std": cv_std,
            "train_accuracy": tr_acc,
            "val_accuracy": va_acc,
            "val_macro_f1": va_f1,
            "test_accuracy": te_acc,
            "test_precision_macro": te_prec,
            "test_recall_macro": te_rec,
            "test_macro_f1": te_f1,
            "test_macro_roc_auc": te_roc,
            "fit_seconds": fit_sec,
        })

    # Select best model strictly by validation macro-F1 (excluding Majority Baseline)
    ml_candidates = [r for r in results if r["model"] != "Majority Baseline"]
    best_row = max(ml_candidates, key=lambda r: r["val_macro_f1"])
    best_name = best_row["model"]
    best_est = fitted_estimators[best_name]

    for r in results:
        r["is_selected_by_val_f1"] = (r["model"] == best_name)

    # Bootstrap 95% CI on test set for best model + per-class Precision/Recall/F1
    best_te_pred = best_est.predict(X_te)
    best_ci = bootstrap_ci(y_te, best_te_pred, n_boot=1000, seed=SEED)
    p_cls = precision_score(y_te, best_te_pred, labels=[0, 1, 2], average=None, zero_division=0)
    r_cls = recall_score(y_te, best_te_pred, labels=[0, 1, 2], average=None, zero_division=0)
    f_cls = f1_score(y_te, best_te_pred, labels=[0, 1, 2], average=None, zero_division=0)
    per_class_test = {
        DISPLAY_ORDER[i]: {
            "precision": round(float(p_cls[i]), 4),
            "recall": round(float(r_cls[i]), 4),
            "f1": round(float(f_cls[i]), 4),
            "support": int((y_te == i).sum()),
        }
        for i in range(3)
    }
    cm_summary = {
        mname: {
            "easy_recall": round(float(cms[mname][0, 0] / max(1, cms[mname][0].sum())), 4),
            "medium_to_hard_errors": int(cms[mname][1, 2]),
            "hard_to_medium_errors": int(cms[mname][2, 1]),
        }
        for mname in cms
    }

    # Save comparison CSV
    comp_df = pd.DataFrame(results)
    comp_df.to_csv(COMP_CSV, index=False, encoding="utf-8")

    # Save production model bundle (best model selected by val macro-F1)
    joblib.dump({
        "pipeline": best_est,
        "label_encoder": le,
        "classes": CLASS_ORDER,
        "model_name": best_name,
        "best_params": json.loads(best_row["best_params"]),
        "task": "difficulty",
        "is_weak_label": True,
        "seed": SEED,
    }, MODEL_OUT)

    # --- FIGURE 1: Model Comparison Bar Chart (300 DPI) ---
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    plot_df = comp_df.melt(
        id_vars="model",
        value_vars=["val_macro_f1", "test_macro_f1", "test_accuracy"],
        var_name="Metric",
        value_name="Score",
    )
    metric_labels = {"val_macro_f1": "Val Macro-F1", "test_macro_f1": "Test Macro-F1", "test_accuracy": "Test Accuracy"}
    plot_df["Metric"] = plot_df["Metric"].map(metric_labels)
    sns.barplot(data=plot_df, x="model", y="Score", hue="Metric", palette="viridis", ax=ax)
    ax.set_title("Model Comparison Across Validation & Held-Out Test Splits (N_test = 255)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Model", fontsize=10.5)
    ax.set_ylabel("Score", fontsize=10.5)
    ax.set_ylim(0, 1.08)
    ax.tick_params(axis="x", rotation=18, labelsize=10)
    ax.tick_params(axis="y", labelsize=10)
    ax.legend(fontsize=9.5, loc="lower right")
    for c in ax.containers:
        ax.bar_label(c, fmt="%.2f", fontsize=8, padding=2)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "model_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- FIGURE 2: Per-Model Confusion Matrices (Easy, Medium, Hard) ---
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 8.2), dpi=300)
    for ax, r in zip(axes.flat, results):
        mname = r["model"]
        sns.heatmap(
            cms[mname],
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=DISPLAY_ORDER,
            yticklabels=DISPLAY_ORDER,
            ax=ax,
            cbar=False,
            annot_kws={"size": 10},
        )
        ax.set_title(f"{mname}\nAcc={r['test_accuracy']:.3f} | F1={r['test_macro_f1']:.3f}", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Predicted", fontsize=10)
        ax.set_ylabel("Actual (Weak Label)", fontsize=10)
        ax.tick_params(labelsize=9.5)
    fig.suptitle("Test Confusion Matrices (Class Order: Easy, Medium, Hard)", fontsize=13, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "confusion_matrices_all_models.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- FIGURE 3: ROC Curves (Macro OvR Comparison + Best Model Per-Class) ---
    y_bin = label_binarize(y_te, classes=[0, 1, 2])
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), dpi=300)
    for mname, probs in roc_data.items():
        # Micro-average or macro-average interpolated curve
        fpr_grid = np.linspace(0, 1, 200)
        mean_tpr = np.zeros_like(fpr_grid)
        for c_idx in range(3):
            fpr, tpr, _ = roc_curve(y_bin[:, c_idx], probs[:, c_idx])
            mean_tpr += np.interp(fpr_grid, fpr, tpr)
        mean_tpr /= 3.0
        macro_auc = roc_auc_score(y_te, probs, multi_class="ovr", average="macro")
        axes[0].plot(fpr_grid, mean_tpr, lw=2.0, label=f"{mname} (AUC={macro_auc:.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1)
    axes[0].set_title("Macro-Average OvR ROC Curves (All Models)", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("False Positive Rate", fontsize=10)
    axes[0].set_ylabel("True Positive Rate", fontsize=10)
    axes[0].legend(fontsize=9, loc="lower right")

    best_probs = roc_data[best_name]
    for c_idx, cname in enumerate(DISPLAY_ORDER):
        fpr, tpr, _ = roc_curve(y_bin[:, c_idx], best_probs[:, c_idx])
        c_auc = auc(fpr, tpr)
        axes[1].plot(fpr, tpr, lw=2.0, label=f"{cname} (AUC={c_auc:.3f})")
    axes[1].plot([0, 1], [0, 1], "k--", lw=1)
    axes[1].set_title(f"Per-Class ROC Curves: {best_name}", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("False Positive Rate", fontsize=10)
    axes[1].set_ylabel("True Positive Rate", fontsize=10)
    axes[1].legend(fontsize=9.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "roc_curves_difficulty.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- FIGURE 4: Hyperparameter Heatmap (Decision Tree 2D Grid + LR C Curve) ---
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8), dpi=300)
    dt_gs = grid_objects["Decision Tree"]
    dt_df = pd.DataFrame(dt_gs.cv_results_)
    dt_df["depth_str"] = dt_df["param_clf__max_depth"].apply(lambda x: "None" if x is None else str(x))
    piv = dt_df.pivot(index="depth_str", columns="param_clf__min_samples_leaf", values="mean_test_score")
    sns.heatmap(piv, annot=True, fmt=".3f", cmap="YlGnBu", ax=axes[0], annot_kws={"size": 10})
    axes[0].set_title("Decision Tree CV Macro-F1 Grid", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("min_samples_leaf", fontsize=10)
    axes[0].set_ylabel("max_depth", fontsize=10)

    lr_gs = grid_objects["Logistic Regression"]
    lr_df = pd.DataFrame(lr_gs.cv_results_)
    axes[1].plot(lr_df["param_clf__C"].astype(str), lr_df["mean_test_score"], marker="o", lw=2, color="#1D4ED8")
    axes[1].fill_between(
        range(len(lr_df)),
        lr_df["mean_test_score"] - lr_df["std_test_score"],
        lr_df["mean_test_score"] + lr_df["std_test_score"],
        alpha=0.2,
        color="#1D4ED8",
    )
    axes[1].set_title("Logistic Regression 5-Fold CV Macro-F1 vs C", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("Regularization C", fontsize=10)
    axes[1].set_ylabel("CV Macro-F1 (mean +/- std)", fontsize=10)
    axes[1].tick_params(labelsize=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "hyperparameter_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- FIGURE 5: Feature Importance (Top 15 TF-IDF Terms per Class for LR) ---
    lr_est = fitted_estimators["Logistic Regression"]
    feat_names = np.array(lr_est.named_steps["tfidf"].get_feature_names_out())
    coefs = lr_est.named_steps["clf"].coef_
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 5.8), dpi=300)
    palette_cols = ["#16A34A", "#D97706", "#DC2626"]
    top_terms_json = {}
    for idx, (cname, col) in enumerate(zip(DISPLAY_ORDER, palette_cols)):
        top_idx = np.argsort(coefs[idx])[-15:]
        terms = feat_names[top_idx]
        vals = coefs[idx][top_idx]
        top_terms_json[cname.lower()] = [{"term": str(t), "coef": round(float(v), 4)} for t, v in zip(terms[::-1], vals[::-1])]
        axes[idx].barh(terms, vals, color=col)
        axes[idx].set_title(f"Top 15 Terms: {cname}", fontsize=11.5, fontweight="bold")
        axes[idx].set_xlabel("LR Coefficient Weight", fontsize=10)
        axes[idx].tick_params(axis="y", labelsize=9.5)
    fig.suptitle("Logistic Regression Feature Importance (Top 15 TF-IDF Terms per Class)", fontsize=13, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "feature_importance_lr.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- FIGURE 6: Learning Curve for Best Model ---
    train_sizes, tr_scores, cv_scores = learning_curve(
        best_est, X_tr, y_tr, cv=cv, scoring="f1_macro", train_sizes=np.linspace(0.2, 1.0, 5), n_jobs=-1
    )
    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=300)
    tr_m, tr_s = tr_scores.mean(axis=1), tr_scores.std(axis=1)
    cv_m, cv_s = cv_scores.mean(axis=1), cv_scores.std(axis=1)
    ax.plot(train_sizes, tr_m, "o-", color="#1D4ED8", lw=2, label="Train Macro-F1")
    ax.fill_between(train_sizes, tr_m - tr_s, tr_m + tr_s, alpha=0.15, color="#1D4ED8")
    ax.plot(train_sizes, cv_m, "s-", color="#059669", lw=2, label="5-Fold CV Macro-F1")
    ax.fill_between(train_sizes, cv_m - cv_s, cv_m + cv_s, alpha=0.15, color="#059669")
    ax.set_title(f"Learning Curve: {best_name} (Best by Validation Macro-F1)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Training Set Size (Questions)", fontsize=10.5)
    ax.set_ylabel("Macro-F1 Score", fontsize=10.5)
    ax.set_ylim(0.4, 1.05)
    ax.legend(fontsize=10, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "learning_curve_best_model.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Save all Phase 4 results to reports/metrics.json
    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics["phase4_model_building"] = {
        "seed": SEED,
        "split_sizes": {"train": len(X_tr), "val": len(X_va), "test": len(X_te)},
        "class_order": CLASS_ORDER,
        "best_model_by_val_macro_f1": best_name,
        "best_model_bootstrap_95ci_test": best_ci,
        "best_model_per_class_test": per_class_test,
        "cm_error_summary": cm_summary,
        "models": results,
        "lr_top15_terms_per_class": top_terms_json,
    }
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(comp_df.to_string(index=False))
    print(f"\nBEST MODEL (by val_macro_f1): {best_name}")
    print(f"Best Model Test Bootstrap 95% CI: {best_ci}")


if __name__ == "__main__":
    main()
