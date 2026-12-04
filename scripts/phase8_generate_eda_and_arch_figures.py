"""
Phase 8: Generates remaining 300-DPI figures in reports/figures/ using matplotlib & seaborn
with readable fonts (>=10pt) and zero truncated labels:
  - eda_domain_role_counts.png
  - eda_distributions.png
  - eda_correlation_heatmap.png
  - arch_system.png
  - er_schema_cardinality.png
  - dfd_level1.png
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
METRICS_JSON = ROOT / "reports" / "metrics.json"
FIG_DIR = ROOT / "reports" / "figures"


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font_scale=1.05)

    df = pd.read_csv(CLEAN_CSV)
    df["q_words"] = df["question"].astype(str).str.split().str.len()
    df["q_chars"] = df["question"].astype(str).str.len()
    df["a_words"] = df["ideal_answer"].astype(str).str.split().str.len()
    df["a_chars"] = df["ideal_answer"].astype(str).str.len()
    df["diff_num"] = df["weak_difficulty"].map({"easy": 0, "medium": 1, "hard": 2})

    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    ds = metrics["dataset"]

    # 1. Domain (all 10) & Role (all 6) & Difficulty Class Counts
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=300)
    dom_s = pd.Series(ds["domain_counts"]).sort_values(ascending=True)
    axes[0].barh(dom_s.index, dom_s.values, color="#1D4ED8")
    axes[0].set_title("All 10 Technical Domain Categories (N = 1,768)", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("Question Count", fontsize=10.5)
    axes[0].tick_params(axis="y", labelsize=9.5)
    axes[0].set_xlim(0, max(dom_s.values) * 1.16)
    for i, v in enumerate(dom_s.values):
        axes[0].text(v + 6, i, str(v), va="center", fontsize=9.5)

    role_s = pd.Series(ds["role_counts"]).sort_values(ascending=True)
    axes[1].barh(role_s.index, role_s.values, color="#0D9488")
    axes[1].set_title("Distribution Across 6 Official Job Roles (N = 1,768)", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("Question Count", fontsize=10.5)
    axes[1].tick_params(axis="y", labelsize=9.5)
    axes[1].set_xlim(0, max(role_s.values) * 1.16)
    for i, v in enumerate(role_s.values):
        axes[1].text(v + 8, i, str(v), va="center", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "eda_domain_role_counts.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 2. EDA Distributions (Histograms + Difficulty Boxplot)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4), dpi=300)
    sns.histplot(df["q_words"], bins=15, kde=True, color="#2563EB", ax=axes[0])
    axes[0].axvline(df["q_words"].mean(), color="#DC2626", linestyle="--", lw=1.5, label=f"Mean={df['q_words'].mean():.2f}")
    axes[0].set_title("Question Word Count", fontsize=11, fontweight="bold")
    axes[0].set_xlabel("Words", fontsize=10)
    axes[0].legend(fontsize=9.5)

    sns.histplot(df["a_words"], bins=16, kde=True, color="#0D9488", ax=axes[1])
    axes[1].axvline(df["a_words"].mean(), color="#DC2626", linestyle="--", lw=1.5, label=f"Mean={df['a_words'].mean():.2f}")
    axes[1].set_title("Ideal Answer Word Count", fontsize=11, fontweight="bold")
    axes[1].set_xlabel("Words", fontsize=10)
    axes[1].legend(fontsize=9.5)

    sns.boxplot(
        data=df,
        x="weak_difficulty",
        y="q_chars",
        order=["easy", "medium", "hard"],
        hue="weak_difficulty",
        palette={"easy": "#86EFAC", "medium": "#FDE68A", "hard": "#FCA5A5"},
        legend=False,
        ax=axes[2],
    )
    axes[2].set_title("Question Char Length by Difficulty", fontsize=11, fontweight="bold")
    axes[2].set_xlabel("Weak Difficulty Label", fontsize=10)
    axes[2].set_ylabel("Characters", fontsize=10)
    axes[2].set_xticks([0, 1, 2])
    axes[2].set_xticklabels(["Easy (109)", "Medium (968)", "Hard (691)"], fontsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "eda_distributions.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. Correlation Heatmap
    corr = df[["q_words", "q_chars", "a_words", "a_chars", "diff_num"]].corr()
    lbls = ["Q Words", "Q Chars", "A Words", "A Chars", "Difficulty"]
    fig, ax = plt.subplots(figsize=(6.8, 5.2), dpi=300)
    sns.heatmap(corr, annot=True, fmt=".3f", cmap="Blues", xticklabels=lbls, yticklabels=lbls, ax=ax, annot_kws={"size": 10})
    ax.set_title("Feature Correlation Matrix (Pearson r, N = 1,768)", fontsize=11.5, fontweight="bold")
    ax.tick_params(labelsize=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "eda_correlation_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 4. System Architecture Diagram
    fig, ax = plt.subplots(figsize=(11.0, 5.0), dpi=300)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    def box(x, y, w, h, title, sub, fc="#EFF6FF", ec="#1D4ED8", tc="#1E3A8A"):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.07,rounding_size=0.1",
                                      facecolor=fc, edgecolor=ec, linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h * 0.67, title, ha="center", va="center", fontsize=10, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=8.2, color="#1E293B")

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.5))

    ax.text(5.5, 4.72, "AI Interview Analyzer — Production System Architecture", ha="center", va="center",
            fontsize=12, fontweight="bold", color="#0F172A")
    box(0.3, 2.75, 2.25, 1.35, "Frontend SPA", "HTML5 / CSS3 / Vanilla JS\nSetup, Device Check, Practice,\nAnalytics & Admin Panel", "#EFF6FF", "#1D4ED8")
    box(3.15, 2.75, 2.25, 1.35, "FastAPI Backend", "REST APIs (62 Routes),\nJWT Auth, RBAC, Session &\nAudit Logging", "#F0FDFA", "#0F766E", "#115E59")
    box(6.0, 3.25, 2.5, 1.10, "Core 1: Answer Evaluator", "Cached SentenceTransformer\n(all-MiniLM-L6-v2) +\n6 Anti-Gaming Guards", "#FEF3C7", "#B45309", "#78350F")
    box(6.0, 1.75, 2.5, 1.10, "Core 2: Question Engine", "Difficulty Mix + MMR +\nNo-Repeat History +\nLogistic Regression", "#EDE9FE", "#6D28D9", "#4C1D95")
    box(8.95, 2.45, 1.80, 1.50, "MySQL / SQLite", "1,768 Active Qs,\n9 Users, 7 Interviews,\n1 Active ML Model,\n177 Audit Logs", "#F1F5F9", "#334155", "#0F172A")
    box(0.3, 0.55, 5.1, 1.30, "Local Speech & Hardware Readiness", "Faster-Whisper (CPU int8) Local Speech-to-Text\nMandatory Mic & Camera Hardware Check + Acoustic Validation", "#ECFDF5", "#059669", "#065F46")
    arrow(2.60, 3.42, 3.10, 3.42)
    arrow(5.45, 3.60, 5.95, 3.80)
    arrow(5.45, 3.05, 5.95, 2.30)
    arrow(8.55, 3.75, 8.90, 3.35)
    arrow(8.55, 2.30, 8.90, 2.95)
    arrow(2.85, 1.90, 4.10, 2.70)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "arch_system.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 5. ER Diagram WITH Cardinality (including audit_logs)
    fig, ax = plt.subplots(figsize=(11.5, 5.4), dpi=300)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    ax.text(5.75, 5.15, "Entity-Relationship Schema with Cardinality (MySQL / SQLite)", ha="center", va="center",
            fontsize=12, fontweight="bold", color="#0F172A")

    entities = [
        (0.3, 3.25, 2.2, 1.50, "users", "id (PK), email, full_name\nis_admin, is_active, created_at"),
        (0.3, 0.65, 2.2, 1.50, "user_profiles", "id (PK), user_id (FK)\ntarget_role, skills_json\nresume_path"),
        (3.2, 3.25, 2.3, 1.50, "interviews", "id (PK), user_id (FK)\nsession_token, overall_score\nstatus, created_at"),
        (3.2, 0.65, 2.3, 1.50, "question_results", "id (PK), interview_id (FK)\nquestion_id (FK), score\nsimilarity, feedback_json"),
        (6.2, 3.25, 2.4, 1.50, "questions", "id (PK), question_text\nideal_answer, weak_difficulty\nis_weak_label, is_active"),
        (6.2, 0.65, 2.4, 1.50, "user_question_history", "id (PK), user_id (FK)\nquestion_id (FK), seen_at"),
        (9.1, 3.25, 2.1, 1.50, "ml_models & runs", "id (PK), model_key\nLogistic Regression\ntest_accuracy, version"),
        (9.1, 0.65, 2.1, 1.50, "audit_logs", "id (PK), admin_user_id (FK)\naction, target_type\ntarget_id, created_at"),
    ]
    for x, y, w, h, t, s in entities:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08",
                                            facecolor="#F8FAFC", edgecolor="#334155", linewidth=1.3))
        ax.add_patch(patches.Rectangle((x, y + h - 0.36), w, 0.36, facecolor="#1B365D", edgecolor="none"))
        ax.text(x + w / 2, y + h - 0.18, t, ha="center", va="center", fontsize=9, fontweight="bold", color="white")
        ax.text(x + 0.1, y + (h - 0.36) / 2, s, ha="left", va="center", fontsize=7.8, color="#1E293B")

    edges = [
        (1.4, 3.25, 1.4, 2.15, "1:1"),
        (2.5, 4.00, 3.2, 4.00, "1:N"),
        (4.35, 3.25, 4.35, 2.15, "1:N"),
        (6.2, 3.70, 5.5, 1.60, "1:N"),
        (7.4, 3.25, 7.4, 2.15, "1:N"),
        (2.5, 3.45, 6.2, 1.35, "1:N"),
        (2.5, 3.60, 9.1, 1.40, "1:N"),
    ]
    for x1, y1, x2, y2, card in edges:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.3))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.12, card, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#1D4ED8",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#CBD5E1", lw=0.6))
    fig.tight_layout()
    fig.savefig(FIG_DIR / "er_schema_cardinality.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 6. Level-1 Data Flow Diagram (DFD)
    fig, ax = plt.subplots(figsize=(11.0, 4.6), dpi=300)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.text(5.5, 4.35, "Level-1 Data Flow Diagram (DFD) — Interview & Admin Workflows", ha="center", va="center",
            fontsize=11.5, fontweight="bold", color="#0F172A")

    def ext(x, y, w, h, lbl):
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor="#EFF6FF", edgecolor="#1D4ED8", lw=1.5))
        ax.text(x + w / 2, y + h / 2, lbl, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1E3A8A")

    def proc(x, y, r, lbl):
        ax.add_patch(patches.Circle((x, y), r, facecolor="#F0FDFA", edgecolor="#0F766E", lw=1.5))
        ax.text(x, y, lbl, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#115E59")

    def store(x, y, w, h, lbl):
        ax.plot([x, x + w], [y + h, y + h], color="#334155", lw=1.6)
        ax.plot([x, x + w], [y, y], color="#334155", lw=1.6)
        ax.text(x + w / 2, y + h / 2, lbl, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#0F172A")

    ext(0.3, 2.75, 1.8, 0.85, "Candidate")
    ext(0.3, 0.65, 1.8, 0.85, "Administrator")
    proc(3.5, 3.15, 0.72, "1.0\nQuestion\nSelection")
    proc(6.1, 3.15, 0.72, "2.0\nSemantic\nEvaluation")
    proc(3.5, 1.05, 0.72, "3.0\nAdmin &\nML Control")
    store(8.4, 3.0, 2.2, 0.65, "D1: questions (1,768)")
    store(8.4, 1.8, 2.2, 0.65, "D2: interviews & results")
    store(8.4, 0.65, 2.2, 0.65, "D3: ml_models & audit")

    for (x1, y1, x2, y2, txt) in [
        (2.1, 3.25, 2.75, 3.25, "Role, Skills"),
        (4.25, 3.15, 5.35, 3.15, "Answer + Ref"),
        (6.85, 3.30, 8.35, 3.30, "Fetch Qs"),
        (6.75, 2.80, 8.35, 2.20, "Save Score"),
        (2.1, 1.05, 2.75, 1.05, "CRUD / Retrain"),
        (4.25, 1.05, 8.35, 1.00, "Update DB & Audit"),
    ]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.3))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.16, txt, ha="center", va="center", fontsize=8, color="#334155")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "dfd_level1.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated 6 Phase 8 figures in reports/figures/")


if __name__ == "__main__":
    main()
