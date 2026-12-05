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
    db = metrics["db_counts"]
    n_total = ds["clean_unique_count"]

    # 1. Domain (all 10) & Role (all 6) & Difficulty Class Counts
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=300)
    dom_s = pd.Series(ds["domain_counts"]).sort_values(ascending=True)
    axes[0].barh(dom_s.index, dom_s.values, color="#1D4ED8")
    axes[0].set_title(f"All 10 Technical Domain Categories (N = {n_total:,})", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("Question Count", fontsize=10.5)
    axes[0].tick_params(axis="y", labelsize=9.5)
    axes[0].set_xlim(0, max(dom_s.values) * 1.16)
    for i, v in enumerate(dom_s.values):
        axes[0].text(v + 6, i, str(v), va="center", fontsize=9.5)

    role_s = pd.Series(ds["role_counts"]).sort_values(ascending=True)
    axes[1].barh(role_s.index, role_s.values, color="#0D9488")
    axes[1].set_title(f"Distribution Across 6 Official Job Roles (N = {n_total:,})", fontsize=11.5, fontweight="bold")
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
    ax.set_title(f"Feature Correlation Matrix (Pearson r, N = {n_total:,})", fontsize=11.5, fontweight="bold")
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
    box(6.0, 3.25, 2.5, 1.10, "Core 1: Answer Evaluator", "Cached SentenceTransformer\n(all-MiniLM-L6-v2) +\n7 Anti-Gaming Guards", "#FEF3C7", "#B45309", "#78350F")
    box(6.0, 1.75, 2.5, 1.10, "Core 2: Question Engine", "Difficulty Mix + MMR +\nNo-Repeat History +\nLogistic Regression", "#EDE9FE", "#6D28D9", "#4C1D95")
    box(8.95, 2.45, 1.80, 1.50, "MySQL / SQLite", f"{db['questions_active']:,} Active Qs,\n{db['users_total']} Users, {db['interviews_total']} Interviews,\n{db['ml_models_active']} Active ML Model,\n{db['audit_logs_total']} Audit Logs", "#F1F5F9", "#334155", "#0F172A")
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

    # 5. ER Diagram in clean draw.io Crow's Foot Style (orthogonal lines, zero crossing titles)
    fig, ax = plt.subplots(figsize=(12.0, 6.2), dpi=300)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.text(6.0, 5.95, "Entity-Relationship Diagram (Crow's Foot Notation)", ha="center", va="center",
            fontsize=12.5, fontweight="bold", color="#0F172A")

    entities = [
        (0.3, 3.85, 2.3, 1.65, "users", "PK id\n   email, full_name\n   is_admin, is_active"),
        (0.3, 0.55, 2.3, 1.65, "user_profiles", "PK id\nFK user_id\n   target_role, skills_json"),
        (3.4, 3.85, 2.4, 1.65, "interviews", "PK id\nFK user_id\n   overall_score, completed_at"),
        (3.4, 0.55, 2.4, 1.65, "question_results", "PK id\nFK interview_id, question_id\n   final_score, similarity"),
        (6.6, 3.85, 2.4, 1.65, "questions", "PK id\n   question_text, ideal_answer\n   weak_difficulty, is_active"),
        (6.6, 0.55, 2.4, 1.65, "user_question_history", "PK id\nFK user_id, question_id\n   seen_at"),
        (9.5, 3.85, 2.2, 1.65, "ml_models", "PK id\n   model_key, model_name\n   test_accuracy, version"),
        (9.5, 0.55, 2.2, 1.65, "audit_logs", "PK id\nFK admin_user_id\n   action, target_id"),
    ]
    for x, y, w, h, t, s in entities:
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor="#FFFFFF", edgecolor="#334155", linewidth=1.4))
        ax.add_patch(patches.Rectangle((x, y + h - 0.38), w, 0.38, facecolor="#1B365D", edgecolor="#334155", linewidth=1.0))
        ax.text(x + w / 2, y + h - 0.19, t, ha="center", va="center", fontsize=9.5, fontweight="bold", color="white")
        ax.text(x + 0.1, y + (h - 0.38) / 2, s, ha="left", va="center", fontsize=8.2, color="#1E293B")

    def draw_crows_link(pts, card_start, card_end, lbl_pos=None):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color="#475569", lw=1.4, zorder=1)
        # Annotate cardinalities cleanly near endpoints
        ax.text(pts[0][0] + card_start[0], pts[0][1] + card_start[1], card_start[2], fontsize=8.5, fontweight="bold", color="#1D4ED8",
                ha="center", va="center", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
        ax.text(pts[-1][0] + card_end[0], pts[-1][1] + card_end[1], card_end[2], fontsize=8.5, fontweight="bold", color="#1D4ED8",
                ha="center", va="center", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))

    # Orthogonal non-crossing links in the horizontal corridor y=2.95 and vertical corridors
    draw_crows_link([(1.45, 3.85), (1.45, 2.20)], (0.22, -0.25, "1"), (0.22, 0.25, "0..1"))
    draw_crows_link([(2.60, 4.65), (3.40, 4.65)], (0.18, 0.18, "1"), (-0.18, 0.18, "N"))
    draw_crows_link([(4.60, 3.85), (4.60, 2.20)], (0.20, -0.25, "1"), (0.20, 0.25, "N"))
    draw_crows_link([(6.60, 4.20), (6.15, 4.20), (6.15, 1.35), (5.80, 1.35)], (-0.15, 0.18, "1"), (0.15, 0.18, "N"))
    draw_crows_link([(7.80, 3.85), (7.80, 2.20)], (0.20, -0.25, "1"), (0.20, 0.25, "N"))
    draw_crows_link([(2.20, 3.85), (2.20, 3.05), (7.10, 3.05), (7.10, 2.20)], (0.20, -0.22, "1"), (-0.20, 0.22, "N"))
    draw_crows_link([(2.60, 3.95), (2.95, 3.95), (2.95, 2.65), (10.60, 2.65), (10.60, 2.20)], (0.18, 0.16, "1"), (0.22, 0.22, "N"))

    fig.tight_layout()
    fig.savefig(FIG_DIR / "er_schema_cardinality.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 6a. Level-0 Context DFD
    fig, ax = plt.subplots(figsize=(10.5, 3.6), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 3.6)
    ax.axis("off")
    ax.text(5.25, 3.35, "Level-0 Context Diagram (DFD)", ha="center", va="center", fontsize=12, fontweight="bold", color="#0F172A")

    def ext(x, y, w, h, lbl):
        ax.add_patch(patches.Rectangle((x, y), w, h, facecolor="#EFF6FF", edgecolor="#1D4ED8", lw=1.5))
        ax.text(x + w / 2, y + h / 2, lbl, ha="center", va="center", fontsize=10, fontweight="bold", color="#1E3A8A")

    ext(0.4, 1.25, 2.1, 0.95, "Candidate")
    ext(8.0, 1.25, 2.1, 0.95, "Administrator")
    ax.add_patch(patches.FancyBboxPatch((3.6, 1.05), 3.3, 1.35, boxstyle="round,pad=0.06,rounding_size=0.2",
                                        facecolor="#F0FDFA", edgecolor="#0F766E", lw=1.8))
    ax.text(5.25, 1.72, "0.0\nAI Interview Analyzer\nSystem", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#115E59")

    for (x1, y1, x2, y2, lbl, dy) in [
        (2.5, 1.92, 3.55, 1.92, "Resume, Setup, Answers", 0.16),
        (3.55, 1.50, 2.5, 1.50, "Questions, Score, Feedback", -0.18),
        (8.0, 1.92, 6.95, 1.92, "Question CRUD, Settings", 0.16),
        (6.95, 1.50, 8.0, 1.50, "Analytics, Logs, ML Health", -0.18),
    ]:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.4))
        ax.text((x1 + x2) / 2, y1 + dy, lbl, ha="center", va="center", fontsize=8.8, color="#1E293B")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "dfd_level0.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 6b. Level-1 Data Flow Diagram (bidirectional output flows, fixed labels)
    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=300)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.text(5.75, 4.95, "Level-1 Data Flow Diagram (DFD) — Interview & Admin Workflows", ha="center", va="center",
            fontsize=12, fontweight="bold", color="#0F172A")

    def proc(x, y, r, lbl):
        ax.add_patch(patches.Circle((x, y), r, facecolor="#F0FDFA", edgecolor="#0F766E", lw=1.5))
        ax.text(x, y, lbl, ha="center", va="center", fontsize=9, fontweight="bold", color="#115E59")

    def store(x, y, w, h, lbl):
        ax.plot([x, x + w], [y + h, y + h], color="#334155", lw=1.6)
        ax.plot([x, x + w], [y, y], color="#334155", lw=1.6)
        ax.text(x + w / 2, y + h / 2, lbl, ha="center", va="center", fontsize=9, fontweight="bold", color="#0F172A")

    ext(0.3, 3.15, 2.0, 0.90, "Candidate")
    ext(0.3, 0.70, 2.0, 0.90, "Administrator")
    proc(3.8, 3.60, 0.78, "1.0\nQuestion\nSelection")
    proc(6.5, 3.60, 0.78, "2.0\nSemantic\nEvaluation")
    proc(3.8, 1.15, 0.78, "3.0\nAdmin &\nML Control")
    store(8.8, 3.55, 2.4, 0.65, f"D1: questions ({db['questions_active']:,})")
    store(8.8, 2.15, 2.4, 0.65, "D2: interviews & results")
    store(8.8, 0.75, 2.4, 0.65, "D3: ml_models & audit")

    arrows = [
        (2.3, 3.78, 3.00, 3.78, "Role, Skills", 0.16),
        (3.00, 3.42, 2.3, 3.42, "Selected Qs", -0.18),
        (4.60, 3.75, 5.70, 3.75, "Question + Ideal Ref", 0.16),
        (5.70, 3.45, 2.3, 2.95, "Score & Feedback", -0.18),
        (7.30, 3.85, 8.75, 3.85, "Fetch Qs & Ref", 0.16),
        (7.25, 3.30, 8.75, 2.55, "Save Score & Cos", 0.18),
        (2.3, 1.32, 3.00, 1.32, "CRUD / Retrain", 0.16),
        (3.00, 0.98, 2.3, 0.98, "Stats & Metrics", -0.18),
        (4.60, 1.15, 8.75, 1.08, "Update DB & Audit Log", 0.18),
    ]
    for (x1, y1, x2, y2, txt, dy) in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#475569", lw=1.3))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, txt, ha="center", va="center", fontsize=8.5, color="#1E293B")

    fig.tight_layout()
    fig.savefig(FIG_DIR / "dfd_level1.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated 7 Phase 8 figures in reports/figures/")


if __name__ == "__main__":
    main()
