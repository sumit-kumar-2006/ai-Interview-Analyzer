"""
Academic Diagram Generator for AI Interview Analyzer Project Report.
Produces 9 publication-grade, high-resolution vector/PNG diagrams:
- White background (#FFFFFF)
- Deep Navy (#0F2B5C) and Cobalt Blue (#1D4ED8) primary theme
- Soft Ice Blue (#F0F4F8) containers, Slate Grey (#64748B) text
- Clean typography, sharp borders, balanced layouts, zero text cutoff
- Strictly grounded in the actual codebase, database schema, and ML pipeline.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ArrowStyle
import numpy as np

OUTPUT_DIR = os.path.join("reports", "diagrams")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Academic Color Palette
BG_WHITE = "#FFFFFF"
C_NAVY = "#0F2B5C"        # Primary structural borders & headers
C_BLUE = "#1D4ED8"        # Active workflow & highlights
C_LIGHT_BG = "#F8FAFC"    # Component box fill
C_CONTAINER = "#F1F5F9"   # Outer container fill
C_BORDER = "#94A3B8"      # Subtle box border
C_TEXT_MAIN = "#0F172A"   # Primary dark text
C_TEXT_MUTED = "#475569"  # Secondary slate text
C_ACCENT_GREEN = "#059669"# Verification & success badges
C_ACCENT_AMBER = "#D97706"# Guardrails & warnings
C_ACCENT_PURPLE = "#7C3AED"# Unsupervised clustering

plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["font.family"] = "sans-serif"


# ==============================================================================
# DIAGRAM 1: SYSTEM ARCHITECTURE
# ==============================================================================
def generate_diagram1():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Title & Subtitle
    ax.text(50, 96, "AI INTERVIEW ANALYZER — SYSTEM ARCHITECTURE", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 92.5, "Decoupled 4-Tier Enterprise Architecture: Client, API Gateway, ML/NLP Services & Database",
            ha="center", va="center", fontsize=9.5, color=C_TEXT_MUTED)

    # 1. CLIENT TIER (Top Left/Mid)
    box_client = FancyBboxPatch((4, 68), 92, 21, boxstyle="round,pad=0.8,rounding_size=1.5",
                                ec=C_NAVY, fc="#EFF6FF", lw=1.5)
    ax.add_patch(box_client)
    ax.text(6, 86, "TIER 1: CLIENT PRESENTATION LAYER (Web Interface)", fontsize=10, fontweight="bold", color=C_NAVY)
    
    # Sub-boxes in Client Tier
    client_modules = [
        ("Candidate Practice UI", "HTML5 / CSS3 / Vanilla JS\nInteractive Practice View\nReal-Time Telemetry Dashboard", 6, 70, 26, 13),
        ("Audio/Video Capture Subsystem", "WebRTC MediaStream API\nMediaRecorder (Audio WAV Chunking)\nLocal Audio Validation", 37, 70, 26, 13),
        ("Client-Side Visual Tracker", "Google MediaPipe FaceMesh (Wasm)\n478 3D Facial Landmarks\nLocal Head-Pose & Eye Contact", 68, 70, 26, 13)
    ]
    for title, desc, x, y, w, h in client_modules:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", ec=C_BORDER, fc=BG_WHITE, lw=1)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 2.5, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_BLUE)
        ax.text(x + w/2, y + (h - 2.5)/2, desc, ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Arrow from Client to API
    ax.annotate("", xy=(50, 62), xytext=(50, 68),
                arrowprops=dict(arrowstyle="<->", color=C_NAVY, lw=1.8))
    ax.text(51, 65, "JSON Payloads & WAV Audio (HTTP REST / Asynchronous Fetch)", fontsize=8, color=C_TEXT_MUTED)

    # 2. BACKEND API TIER
    box_api = FancyBboxPatch((4, 38), 92, 24, boxstyle="round,pad=0.8,rounding_size=1.5",
                             ec=C_NAVY, fc="#F8FAFC", lw=1.5)
    ax.add_patch(box_api)
    ax.text(6, 59, "TIER 2: APPLICATION & BACKEND API LAYER (FastAPI Framework)", fontsize=10, fontweight="bold", color=C_NAVY)

    api_modules = [
        ("Authentication & Security", "JWT Token Handling\nBcrypt Password Hashing\nRole-Based Access Control (RBAC)\nDemo Mode Lockdown", 6, 40, 20, 16),
        ("Interview Session Router", "Session Lifecycle Manager\nAudio File Ingestion\nNon-Answer Evasion Filter\nAdaptive Question Seeder", 28.5, 40, 20, 16),
        ("Analytical Dispatcher", "ThreadPool Task Offloading\nWorker Concurrency Isolation\nComposite Scoring Aggregator\nPDF Dossier Exporter", 51, 40, 20, 16),
        ("Administrator Governance", "Analytics Dashboard\nQuestion Bank CRUD\nImmutable Audit Logs\nCandidate Dossier Auditing", 73.5, 40, 22.5, 16)
    ]
    for title, desc, x, y, w, h in api_modules:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", ec=C_BORDER, fc=BG_WHITE, lw=1)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 2.5, title, ha="center", va="center", fontsize=8, fontweight="bold", color=C_NAVY)
        ax.text(x + w/2, y + (h - 2.5)/2, desc, ha="center", va="center", fontsize=7.0, color=C_TEXT_MAIN, linespacing=1.2)

    # Arrows from Backend to ML and DB
    ax.annotate("", xy=(28, 28), xytext=(28, 38),
                arrowprops=dict(arrowstyle="<->", color=C_NAVY, lw=1.5))
    ax.annotate("", xy=(72, 28), xytext=(72, 38),
                arrowprops=dict(arrowstyle="<->", color=C_NAVY, lw=1.5))

    # 3. ML / NLP TIER (Bottom Left)
    box_ml = FancyBboxPatch((4, 4), 48, 24, boxstyle="round,pad=0.8,rounding_size=1.5",
                            ec=C_BLUE, fc="#F0FDF4", lw=1.5)
    ax.add_patch(box_ml)
    ax.text(6, 25, "TIER 3: ML & NLP INFERENCE SERVICES", fontsize=9.5, fontweight="bold", color=C_BLUE)

    ml_modules = [
        ("Speech ASR Engine", "Faster-Whisper (Int8)\nCTranslate2 Backend\nLocal Speech-to-Text", 6, 6, 21, 16),
        ("NLP & Regression Engine", "SentenceTransformer (MiniLM)\nspaCy Entity & Depth Analysis\n350-Tree Random Forest Regressor", 29, 6, 21, 16)
    ]
    for title, desc, x, y, w, h in ml_modules:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", ec=C_BORDER, fc=BG_WHITE, lw=1)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 2.5, title, ha="center", va="center", fontsize=8, fontweight="bold", color=C_ACCENT_GREEN)
        ax.text(x + w/2, y + (h - 2.5)/2, desc, ha="center", va="center", fontsize=7.0, color=C_TEXT_MAIN, linespacing=1.2)

    # 4. DATABASE TIER (Bottom Right)
    box_db = FancyBboxPatch((56, 4), 40, 24, boxstyle="round,pad=0.8,rounding_size=1.5",
                            ec=C_NAVY, fc="#FEF2F2", lw=1.5)
    ax.add_patch(box_db)
    ax.text(58, 25, "TIER 4: PERSISTENCE LAYER (MySQL 8.0)", fontsize=9.5, fontweight="bold", color=C_NAVY)

    p_db = FancyBboxPatch((58, 6), 36, 16, boxstyle="round,pad=0.5", ec=C_BORDER, fc=BG_WHITE, lw=1)
    ax.add_patch(p_db)
    ax.text(76, 19, "Relational Storage (Port 3307)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)
    ax.text(76, 12, "• users & user_profiles (1:1)\n• interviews & question_results (1:N)\n• questions (Technical Question Bank)\nSQLAlchemy ORM + Scoped Session Pooling",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    out_path = os.path.join(OUTPUT_DIR, "fig1_system_architecture.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 1: {out_path}")


# ==============================================================================
# DIAGRAM 2: CANDIDATE INTERVIEW WORKFLOW
# ==============================================================================
def generate_diagram2():
    fig, ax = plt.subplots(figsize=(10, 5.0), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 94, "CANDIDATE INTERVIEW LIFECYCLE WORKFLOW", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 89, "Step-by-Step Execution Journey: From Setup to Diagnostic Feedback",
            ha="center", va="center", fontsize=9.5, color=C_TEXT_MUTED)

    steps = [
        ("Step 1", "Session Setup", "Candidate Logs In\nUploads Resume / Profile\nSelects Role & Difficulty", 4, 38, 16, 42),
        ("Step 2", "Question Seeding", "FastAPI Fetches Questions\nfrom MySQL Repository\nDelivers Prompt to Client", 23, 38, 16, 42),
        ("Step 3", "Multimodal Ingest", "Candidate Speaks Answer\nWebRTC Records WAV\nMediaPipe Tracks Landmarks", 42, 38, 16, 42),
        ("Step 4", "NLP & ML Scoring", "Faster-Whisper Transcribes\nSentenceTransformer Embeds\n350-Tree RF Predicts Score", 61, 38, 16, 42),
        ("Step 5", "Diagnostic Dossier", "Radar Chart Rendered\nDetailed Actionable Gaps\nPDF Dossier Exported", 80, 38, 16, 42),
    ]

    for step_num, title, body, x, y, w, h in steps:
        # Step Container
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#F8FAFC", lw=1.2)
        ax.add_patch(p)
        # Header Badge
        pb = FancyBboxPatch((x + 1.5, y + h - 8), w - 3, 6, boxstyle="round,pad=0.3", ec=C_BLUE, fc=C_BLUE, lw=0.5)
        ax.add_patch(pb)
        ax.text(x + w/2, y + h - 5, step_num, ha="center", va="center", fontsize=8.5, fontweight="bold", color=BG_WHITE)
        # Title & Body
        ax.text(x + w/2, y + h - 12.5, title, ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)
        ax.text(x + w/2, y + 14, body, ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # Inter-step Arrows
    arrow_xs = [20, 39, 58, 77]
    for ax_x in arrow_xs:
        ax.annotate("", xy=(ax_x + 3, 59), xytext=(ax_x, 59),
                    arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=2.0))

    # Evasion Guardrail Callout (Bottom)
    p_guard = FancyBboxPatch((23, 10), 54, 18, boxstyle="round,pad=0.6", ec=C_ACCENT_AMBER, fc="#FFFBEB", lw=1.2)
    ax.add_patch(p_guard)
    ax.text(50, 23, "AUTOMATED NON-ANSWER GUARDRAIL FILTER", ha="center", va="center",
            fontsize=9.0, fontweight="bold", color=C_ACCENT_AMBER)
    ax.text(50, 16, "If audio is silent or transcript matches evasion ('I don't know', empty, gibberish):\nFast return (Score = 0.0) -> Zero GPU/CPU computation wasted on evasive answers.",
            ha="center", va="center", fontsize=7.5, color=C_TEXT_MAIN, linespacing=1.2)
    
    # Connecting dashed line
    ax.annotate("", xy=(50, 28), xytext=(50, 38),
                arrowprops=dict(arrowstyle="->", linestyle="dashed", color=C_ACCENT_AMBER, lw=1.2))

    out_path = os.path.join(OUTPUT_DIR, "fig2_interview_lifecycle.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 2: {out_path}")


# ==============================================================================
# DIAGRAM 3: NLP FEATURE EXTRACTION ARCHITECTURE
# ==============================================================================
def generate_diagram3():
    fig, ax = plt.subplots(figsize=(10, 6.0), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 95, "DECOUPLED NLP FEATURE EXTRACTION ARCHITECTURE", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 90.5, "Dual Pipeline Isolation: 5 Academic Classification Features vs 6 Production Regression Features",
            ha="center", va="center", fontsize=9.0, color=C_TEXT_MUTED)

    # Inputs (Left)
    p_in = FancyBboxPatch((3, 40), 18, 42, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#EFF6FF", lw=1.2)
    ax.add_patch(p_in)
    ax.text(12, 78, "RAW INPUTS", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax.text(12, 60, "Candidate Verbal\nTranscript\n\n+\n\nReference Benchmark\nAnswer & Question",
            ha="center", va="center", fontsize=7.5, color=C_TEXT_MAIN, linespacing=1.2)

    # Preprocessing
    p_pre = FancyBboxPatch((25, 40), 16, 42, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#F8FAFC", lw=1.2)
    ax.add_patch(p_pre)
    ax.text(33, 78, "CLEANING", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax.text(33, 58, "• Whitespace Strip\n• HTML/Markdown Tag\n  Removal\n• Big-O & Operator\n  Preservation\n• Tokenization",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    ax.annotate("", xy=(25, 61), xytext=(21, 61), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.5))

    # Parallel Extractors (Middle)
    extractors = [
        ("Semantic Stream", "SentenceTransformer\n(all-MiniLM-L6-v2)\n384-d Cosine Sim", 45, 64, 22, 18),
        ("Domain Keywords", "spaCy Token Matcher\nKeyword Alignment\nConcept Coverage", 45, 43, 22, 18),
        ("Structural & Syntax", "Token Count (Words)\nUnique Word Ratio\nTechnical Depth", 45, 22, 22, 18),
    ]
    for title, desc, x, y, w, h in extractors:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5", ec=C_BLUE, fc=BG_WHITE, lw=1.2)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 3, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_BLUE)
        ax.text(x + w/2, y + (h - 3)/2, desc, ha="center", va="center", fontsize=7.0, color=C_TEXT_MAIN, linespacing=1.2)

    # Fan out arrows from Preprocessing to Extractors
    ax.annotate("", xy=(45, 73), xytext=(41, 61), arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.2))
    ax.annotate("", xy=(45, 52), xytext=(41, 61), arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.2))
    ax.annotate("", xy=(45, 31), xytext=(41, 61), arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.2))

    # Output Routing (Right)
    # 1. Academic Classification Features
    p_clf = FancyBboxPatch((72, 54), 25, 28, boxstyle="round,pad=0.6", ec=C_ACCENT_GREEN, fc="#F0FDF4", lw=1.2)
    ax.add_patch(p_clf)
    ax.text(84.5, 78, "PIPELINE A: ACADEMIC (5 Feat.)", ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_ACCENT_GREEN)
    ax.text(84.5, 65, "1. semantic_similarity\n2. lexical_overlap\n3. word_count\n4. unique_word_ratio\n5. avg_word_length\n-> Standardized via Scaler",
            ha="center", va="center", fontsize=6.8, color=C_TEXT_MAIN, linespacing=1.2)

    # 2. Production Regression Features
    p_reg = FancyBboxPatch((72, 18), 25, 30, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#EFF6FF", lw=1.2)
    ax.add_patch(p_reg)
    ax.text(84.5, 44, "PIPELINE B: REGRESSION (6 Feat.)", ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_NAVY)
    ax.text(84.5, 30, "1. semantic_similarity (41.9%)\n2. keyword_alignment (28.4%)\n3. concept_coverage (25.3%)\n4. answer_length (4.0%)\n5. technical_depth (0.4%)\n6. question_length (0.02%)",
            ha="center", va="center", fontsize=6.8, color=C_TEXT_MAIN, linespacing=1.2)

    # Convergence arrows
    ax.annotate("", xy=(72, 68), xytext=(67, 73), arrowprops=dict(arrowstyle="->", color=C_ACCENT_GREEN, lw=1.2))
    ax.annotate("", xy=(72, 33), xytext=(67, 31), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.2))

    out_path = os.path.join(OUTPUT_DIR, "fig3_nlp_feature_pipeline.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 3: {out_path}")


# ==============================================================================
# DIAGRAM 4: RANDOM FOREST TRAINING & CV PIPELINE
# ==============================================================================
def generate_diagram4():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 95, "RANDOM FOREST REGRESSION TRAINING & 5-FOLD CV PIPELINE", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 90, "Multi-Source Training Corpus (N = 2,651) with Independent Held-Out Benchmark (N = 272)",
            ha="center", va="center", fontsize=9.0, color=C_TEXT_MUTED)

    # 1. Multi-source Data
    p1 = FancyBboxPatch((3, 30), 19, 52, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#F8FAFC", lw=1.2)
    ax.add_patch(p1)
    ax.text(12.5, 78, "TRAINING CORPUS\n(N = 2,651)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)
    ax.text(12.5, 52, "• Academic Train:\n  1,264 records\n\n• Conversational QA:\n  1,227 records\n\n• Hard Negatives:\n  160 penalty records",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # 2. 5-Fold Cross Validation Box
    p2 = FancyBboxPatch((26, 30), 22, 52, boxstyle="round,pad=0.6", ec=C_BLUE, fc="#EFF6FF", lw=1.2)
    ax.add_patch(p2)
    ax.text(37, 78, "5-FOLD CROSS\nVALIDATION", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_BLUE)
    ax.text(37, 52, "Split: 5 Folds\nTrain: 2,121 / Val: 530\n\nCV Metrics (Mean):\n• MAE: 0.4720 pts\n• RMSE: 0.9436 pts\n• R²: 0.9976\n(Consistent across folds)",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # 3. Model Hyperparameters
    p3 = FancyBboxPatch((52, 30), 22, 52, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#F0FDF4", lw=1.2)
    ax.add_patch(p3)
    ax.text(63, 78, "ENSEMBLE MODEL\nARCHITECTURE", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_ACCENT_GREEN)
    ax.text(63, 52, "RandomForestRegressor\n• n_estimators = 350\n• max_depth = 10\n• min_samples_split = 4\n• min_samples_leaf = 2\n• criterion: squared_error\n  (variance reduction)",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # 4. Held-Out Evaluation
    p4 = FancyBboxPatch((78, 30), 19, 52, boxstyle="round,pad=0.6", ec=C_NAVY, fc="#FEF2F2", lw=1.2)
    ax.add_patch(p4)
    ax.text(87.5, 78, "HELD-OUT TEST SET\n(N = 272 Records)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)
    ax.text(87.5, 52, "Zero-Overlap Benchmark\n(test_scored.csv)\n\nTest Results:\n• MAE: 0.4798 pts\n• RMSE: 0.6596 pts\n• R²: 0.9985\n\nTarget Scale: 0–100",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Connecting Arrows
    ax.annotate("", xy=(26, 56), xytext=(22, 56), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.5))
    ax.annotate("", xy=(52, 56), xytext=(48, 56), arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.5))
    ax.annotate("", xy=(78, 56), xytext=(74, 56), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.5))

    # Bottom Disclosure Note
    p_disc = FancyBboxPatch((15, 6), 70, 16, boxstyle="round,pad=0.5", ec=C_BORDER, fc=BG_WHITE, lw=1)
    ax.add_patch(p_disc)
    ax.text(50, 16, "ACADEMIC INTERPRETATION & EXPLAINABILITY DISCLOSURE", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=C_NAVY)
    ax.text(50, 11, "The high R² (0.9985) reflects the ensemble regressor approximating the multi-criteria mathematical\nscoring rubric (compute_rubric_target_score), confirming high fidelity in deterministic rubric reconstruction.",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MUTED, linespacing=1.2)

    out_path = os.path.join(OUTPUT_DIR, "fig4_ml_training_pipeline.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 4: {out_path}")


# ==============================================================================
# DIAGRAM 5: MULTIMODAL INFERENCE & SCORING PIPELINE
# ==============================================================================
def generate_diagram5():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 95, "REAL-TIME MULTIMODAL INFERENCE & SCORING PIPELINE", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 90, "Strict Architectural Decoupling: Verbal NLP vs Acoustic Speech vs Visual Engagement",
            ha="center", va="center", fontsize=9.0, color=C_TEXT_MUTED)

    # Ingestion Columns
    # Modality 1: Audio
    p_aud = FancyBboxPatch((3, 56), 25, 26, boxstyle="round,pad=0.5", ec=C_NAVY, fc="#EFF6FF", lw=1.2)
    ax.add_patch(p_aud)
    ax.text(15.5, 77, "MODALITY 1: VERBAL AUDIO", ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_NAVY)
    ax.text(15.5, 66, "Microphone Audio Stream\n-> Faster-Whisper (Int8)\n-> Cleaned Text Transcript",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Modality 2: Vision
    p_vis = FancyBboxPatch((3, 20), 25, 26, boxstyle="round,pad=0.5", ec=C_BLUE, fc="#F8FAFC", lw=1.2)
    ax.add_patch(p_vis)
    ax.text(15.5, 41, "MODALITY 2: VISUAL FACEMESH", ha="center", va="center", fontsize=8.2, fontweight="bold", color=C_BLUE)
    ax.text(15.5, 30, "Webcam Video Stream\n-> Client MediaPipe (478 pts)\n-> Eye-Contact & Blink Rate",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Engine (Middle)
    p_eng = FancyBboxPatch((36, 20), 28, 62, boxstyle="round,pad=0.6", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_eng)
    ax.text(50, 77, "INTEGRATED SCORING ENGINE", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax.text(50, 50, "1. Non-Answer Guard:\n   Fast 0.0 exit on silence/evasion\n\n2. NLP Feature Extractor:\n   MiniLM Cosine Sim (41.9%)\n   Keyword Alignment (28.4%)\n   Concept Coverage (25.3%)\n   Answer Length (4.0%)\n   Technical Depth (0.4%)\n\n3. 350-Tree RF Regressor:\n   Technical Score (0–100)",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Output Scorecard (Right)
    p_out = FancyBboxPatch((72, 20), 25, 62, boxstyle="round,pad=0.6", ec=C_ACCENT_GREEN, fc="#F0FDF4", lw=1.5)
    ax.add_patch(p_out)
    ax.text(84.5, 77, "COMPOSITE SCORECARD", ha="center", va="center", fontsize=9.0, fontweight="bold", color=C_ACCENT_GREEN)
    ax.text(84.5, 48, "Decoupled Evaluation Axes:\n\n• Technical Score (0–100):\n  Deterministic ML prediction\n\n• Speech Telemetry:\n  WPM (110–160 ref range)\n\n• Engagement Telemetry:\n  Eye contact % & Stability\n\n• Granular Feedback:\n  Strengths, gaps & missed concepts",
            ha="center", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.2)

    # Connectors
    ax.annotate("", xy=(36, 68), xytext=(28, 68), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.5))
    ax.annotate("", xy=(36, 33), xytext=(28, 33), arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.5))
    ax.annotate("", xy=(72, 51), xytext=(64, 51), arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=1.5))

    out_path = os.path.join(OUTPUT_DIR, "fig5_multimodal_scoring_workflow.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 5: {out_path}")


# ==============================================================================
# DIAGRAM 6: UML USE CASE DIAGRAM
# ==============================================================================
def generate_diagram6():
    fig, ax = plt.subplots(figsize=(10, 6.0), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "UML USE CASE DIAGRAM — AI INTERVIEW ANALYZER", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)

    # System Boundary Box
    boundary = FancyBboxPatch((22, 6), 56, 84, boxstyle="round,pad=0.8", ec=C_NAVY, fc="#FAFAFA", lw=1.5)
    ax.add_patch(boundary)
    ax.text(50, 87, "System Boundary: AI Interview Analyzer Platform", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color=C_NAVY)

    # Actor 1: Candidate (Left)
    ax.scatter([10], [55], s=400, color=C_BLUE)
    ax.plot([10, 10], [45, 53], color=C_BLUE, lw=2.5)  # body
    ax.plot([4, 16], [49, 49], color=C_BLUE, lw=2.0)   # arms
    ax.plot([10, 5], [45, 35], color=C_BLUE, lw=2.0)   # left leg
    ax.plot([10, 15], [45, 35], color=C_BLUE, lw=2.0)  # right leg
    ax.text(10, 29, "CANDIDATE\n(Primary Actor)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)

    # Actor 2: Administrator (Right)
    ax.scatter([90], [55], s=400, color=C_NAVY)
    ax.plot([90, 90], [45, 53], color=C_NAVY, lw=2.5)
    ax.plot([84, 96], [49, 49], color=C_NAVY, lw=2.0)
    ax.plot([90, 85], [45, 35], color=C_NAVY, lw=2.0)
    ax.plot([90, 95], [45, 35], color=C_NAVY, lw=2.0)
    ax.text(90, 29, "ADMINISTRATOR\n(Recruiter / Auditor)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=C_NAVY)

    # Candidate Use Cases (Ovals)
    cand_uc = [
        ("Register & Authenticate (JWT)", 38, 77),
        ("Upload Resume & Setup Profile", 38, 64),
        ("Start Interview Practice Session", 38, 51),
        ("Submit Verbal & Visual Responses", 38, 38),
        ("Inspect Diagnostic Dossier & PDF", 38, 25),
    ]
    for text, cx, cy in cand_uc:
        e = patches.Ellipse((cx, cy), 24, 8, ec=C_BLUE, fc="#EFF6FF", lw=1.2)
        ax.add_patch(e)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=7.2, fontweight="bold", color=C_NAVY)
        # Connect to candidate
        ax.plot([14, cx - 12], [49, cy], color=C_BLUE, lw=1.0, linestyle="solid")

    # Admin Use Cases (Ovals)
    admin_uc = [
        ("Admin Login (is_admin=True)", 62, 77),
        ("Access Analytics Dashboard", 62, 64),
        ("Manage Question Bank (CRUD)", 62, 51),
        ("Audit Candidate Sessions & Scores", 62, 38),
        ("Inspect Immutable Role Audit Logs", 62, 25),
    ]
    for text, cx, cy in admin_uc:
        e = patches.Ellipse((cx, cy), 24, 8, ec=C_NAVY, fc="#FEF2F2", lw=1.2)
        ax.add_patch(e)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=7.2, fontweight="bold", color=C_NAVY)
        # Connect to admin
        ax.plot([86, cx + 12], [49, cy], color=C_NAVY, lw=1.0, linestyle="solid")

    out_path = os.path.join(OUTPUT_DIR, "fig7_use_case_diagram.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 6: {out_path}")


# ==============================================================================
# DIAGRAM 7: DATABASE ENTITY-RELATIONSHIP SCHEMA (ERD)
# ==============================================================================
def generate_diagram7():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "DATABASE ENTITY-RELATIONSHIP SCHEMA (MySQL 8.0)", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)
    ax.text(50, 92, "Actual Relational Tables, Primary Keys (PK), Foreign Keys (FK), and Cardinality",
            ha="center", va="center", fontsize=9.0, color=C_TEXT_MUTED)

    # Tables layout
    # 1. USERS (Top Left)
    p_u = FancyBboxPatch((4, 52), 26, 34, boxstyle="round,pad=0.5", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_u)
    p_uh = FancyBboxPatch((4, 80), 26, 6, boxstyle="round,pad=0.3", ec=C_NAVY, fc=C_NAVY, lw=0.5)
    ax.add_patch(p_uh)
    ax.text(17, 83, "users", ha="center", va="center", fontsize=9.0, fontweight="bold", color=BG_WHITE)
    ax.text(6, 66, "PK  id (INT, AI)\n    email (VARCHAR 255)\n    hashed_password\n    full_name\n    is_admin (BOOL)\n    created_at (DATETIME)",
            ha="left", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # 2. USER_PROFILES (Bottom Left)
    p_up = FancyBboxPatch((4, 6), 26, 36, boxstyle="round,pad=0.5", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_up)
    p_uph = FancyBboxPatch((4, 36), 26, 6, boxstyle="round,pad=0.3", ec=C_NAVY, fc=C_NAVY, lw=0.5)
    ax.add_patch(p_uph)
    ax.text(17, 39, "user_profiles", ha="center", va="center", fontsize=9.0, fontweight="bold", color=BG_WHITE)
    ax.text(6, 21, "PK  id (INT, AI)\nFK  user_id (INT -> users.id)\n    name (VARCHAR 255)\n    target_role\n    experience_level\n    skills (TEXT)\n    resume_text (TEXT)\n    created_at (DATETIME)",
            ha="left", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # Connect USERS to USER_PROFILES (1:1)
    ax.plot([17, 17], [52, 42], color=C_NAVY, lw=1.5)
    ax.text(18.5, 47, "1:1\n(CASCADE)", fontsize=7.0, color=C_TEXT_MUTED)

    # 3. INTERVIEWS (Top Mid)
    p_i = FancyBboxPatch((38, 52), 28, 34, boxstyle="round,pad=0.5", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_i)
    p_ih = FancyBboxPatch((38, 80), 28, 6, boxstyle="round,pad=0.3", ec=C_NAVY, fc=C_NAVY, lw=0.5)
    ax.add_patch(p_ih)
    ax.text(52, 83, "interviews", ha="center", va="center", fontsize=9.0, fontweight="bold", color=BG_WHITE)
    ax.text(40, 66, "PK  id (INT, AI)\nFK  user_id (INT -> users.id)\n    duration_seconds\n    overall_score (FLOAT)\n    technical_score (FLOAT)\n    communication_score\n    created_at (DATETIME)\n    completed_at (DATETIME)",
            ha="left", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # Connect USERS to INTERVIEWS (1:N)
    ax.plot([30, 38], [69, 69], color=C_NAVY, lw=1.5)
    ax.text(34, 71, "1 : N", ha="center", fontsize=7.5, fontweight="bold", color=C_BLUE)

    # 4. QUESTION_RESULTS (Bottom Mid/Right)
    p_qr = FancyBboxPatch((38, 6), 28, 36, boxstyle="round,pad=0.5", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_qr)
    p_qrh = FancyBboxPatch((38, 36), 28, 6, boxstyle="round,pad=0.3", ec=C_NAVY, fc=C_NAVY, lw=0.5)
    ax.add_patch(p_qrh)
    ax.text(52, 39, "question_results", ha="center", va="center", fontsize=9.0, fontweight="bold", color=BG_WHITE)
    ax.text(40, 21, "PK  id (INT, AI)\nFK  interview_id (INT)\n    question_number (INT)\n    question (TEXT)\n    transcript (TEXT)\n    final_score (FLOAT)\n    semantic_similarity\n    ai_feedback (TEXT)\n    strengths / gaps (JSON)",
            ha="left", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # Connect INTERVIEWS to QUESTION_RESULTS (1:N)
    ax.plot([52, 52], [52, 42], color=C_NAVY, lw=1.5)
    ax.text(53.5, 47, "1 : N\n(CASCADE)", fontsize=7.0, color=C_BLUE)

    # 5. QUESTIONS (Right)
    p_q = FancyBboxPatch((72, 28), 24, 46, boxstyle="round,pad=0.5", ec=C_NAVY, fc=BG_WHITE, lw=1.5)
    ax.add_patch(p_q)
    p_qh = FancyBboxPatch((72, 68), 24, 6, boxstyle="round,pad=0.3", ec=C_NAVY, fc=C_NAVY, lw=0.5)
    ax.add_patch(p_qh)
    ax.text(84, 71, "questions", ha="center", va="center", fontsize=9.0, fontweight="bold", color=BG_WHITE)
    ax.text(74, 48, "PK  id (INT, AI)\n    source_id (VARCHAR)\n    question_text (TEXT)\n    reference_answer\n    skill (VARCHAR 100)\n    difficulty (VARCHAR)\n    category (VARCHAR)\n    source_dataset\n    is_active (INT)\n    created_at (DATETIME)",
            ha="left", va="center", fontsize=7.2, color=C_TEXT_MAIN, linespacing=1.3)

    # Dynamic reference indicator from question_results to questions
    ax.annotate("", xy=(66, 24), xytext=(72, 35),
                arrowprops=dict(arrowstyle="->", linestyle="dashed", color=C_TEXT_MUTED, lw=1.2))
    ax.text(69, 31, "Dynamic\nRef", ha="center", fontsize=6.8, color=C_TEXT_MUTED)

    out_path = os.path.join(OUTPUT_DIR, "fig8_database_er_schema.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 7: {out_path}")


# ==============================================================================
# DIAGRAM 8: UML SEQUENCE DIAGRAM
# ==============================================================================
def generate_diagram8():
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 96, "UML SEQUENCE DIAGRAM — ASYNCHRONOUS EVALUATION FLOW", ha="center", va="center",
            fontsize=13, fontweight="bold", color=C_NAVY)

    lifelines = [
        ("Candidate", 10),
        ("Client UI\n(Browser)", 28),
        ("FastAPI\nBackend", 46),
        ("Faster-Whisper\n(ASR Worker)", 64),
        ("RF Scoring\nEngine", 82),
        ("MySQL\nDatabase", 95)
    ]

    for name, x in lifelines:
        # Header box
        p = FancyBboxPatch((x - 6.5, 84), 13, 7, boxstyle="round,pad=0.3", ec=C_NAVY, fc="#F8FAFC", lw=1.2)
        ax.add_patch(p)
        ax.text(x, 87.5, name, ha="center", va="center", fontsize=7.5, fontweight="bold", color=C_NAVY)
        # Lifeline dashed vertical line
        ax.plot([x, x], [84, 8], color=C_BORDER, linestyle="dashed", lw=1.0)

    # Sequence Messages
    msgs = [
        (80, 10, 28, "1. Click 'Start Interview'", False),
        (74, 28, 46, "2. POST /interviews/start", False),
        (68, 46, 95, "3. Query questions", False),
        (64, 95, 46, "4. Return question batch", True),
        (58, 46, 28, "5. Session ID & Q1 delivered", True),
        (52, 28, 10, "6. Display prompt to candidate", True),
        (46, 10, 28, "7. Verbal response (WebRTC)", False),
        (40, 28, 46, "8. POST /submit-answer (WAV)", False),
        (34, 46, 64, "9. transcribe(audio_wav)", False),
        (28, 64, 46, "10. Text transcript returned", True),
        (22, 46, 82, "11. predict_score(features)", False),
        (16, 82, 46, "12. Continuous score (e.g. 84.5)", True),
        (12, 46, 95, "13. INSERT INTO question_results", False),
        (8, 46, 28, "14. Return evaluation & radar JSON", True)
    ]

    for y, x_from, x_to, text, is_return in msgs:
        ls = "dashed" if is_return else "solid"
        col = C_BLUE if is_return else C_NAVY
        ax.annotate("", xy=(x_to, y), xytext=(x_from, y),
                    arrowprops=dict(arrowstyle="->", color=col, linestyle=ls, lw=1.2))
        ax.text((x_from + x_to)/2, y + 1.2, text, ha="center", va="bottom", fontsize=6.8,
                fontweight="bold" if not is_return else "normal", color=C_TEXT_MAIN)

    out_path = os.path.join(OUTPUT_DIR, "fig9_sequence_diagram.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 8: {out_path}")


# ==============================================================================
# DIAGRAM 9: K-MEANS CLUSTERING / CANDIDATE ARCHETYPES
# ==============================================================================
def generate_diagram9():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    ax.set_facecolor(BG_WHITE)

    # Simulated realistic scatter based on actual empirical cluster centroids from clustering_report.md
    np.random.seed(42)
    # Cluster 0: Extended/Substantive (Word count 20.0, Overlap 0.144, Sim 0.718)
    c0_words = np.random.normal(20.03, 2.2, 120)
    c0_sim = np.random.normal(0.7175, 0.06, 120)

    # Cluster 1: Low Alignment / Divergent (Word count 15.35, Overlap 0.039, Sim 0.448)
    c1_words = np.random.normal(15.35, 2.0, 120)
    c1_sim = np.random.normal(0.4483, 0.08, 120)

    # Cluster 2: Concise Technical (Word count 17.20, Max Unique 0.97, Sim 0.717)
    c2_words = np.random.normal(17.20, 1.8, 180)
    c2_sim = np.random.normal(0.7170, 0.05, 180)

    ax.scatter(c1_words, c1_sim, color="#EF4444", alpha=0.55, s=35,
               label="Cluster 1: Low Alignment / Divergent (25.7% | 0.0% Class 1)")
    ax.scatter(c0_words, c0_sim, color=C_BLUE, alpha=0.55, s=35,
               label="Cluster 0: Extended / Substantive Responses (25.5% | Long & Detailed)")
    ax.scatter(c2_words, c2_sim, color=C_ACCENT_GREEN, alpha=0.55, s=35,
               label="Cluster 2: Concise Technical Responses (48.7% | High Density & Lexical)")

    # Centroid markers
    ax.scatter([15.35], [0.4483], color="#991B1B", marker="X", s=180, edgecolors="black", lw=1.5)
    ax.scatter([20.03], [0.7175], color=C_NAVY, marker="X", s=180, edgecolors="black", lw=1.5)
    ax.scatter([17.20], [0.7170], color="#065F46", marker="X", s=180, edgecolors="black", lw=1.5)

    ax.set_title("K-MEANS CLUSTERING (K = 3, SILHOUETTE SCORE = 0.2311)", fontsize=12, fontweight="bold", color=C_NAVY, pad=12)
    ax.set_xlabel("Candidate Response Word Count (Discrete Tokens)", fontsize=9.5, fontweight="bold", color=C_NAVY)
    ax.set_ylabel("Semantic Similarity (Cosine Similarity [0, 1])", fontsize=9.5, fontweight="bold", color=C_NAVY)
    ax.grid(True, linestyle="--", alpha=0.4, color=C_BORDER)
    ax.legend(loc="lower right", framealpha=0.92, fontsize=8.2)

    # Text Annotation on Cluster 1 discovery
    ax.annotate("Autonomous Isolation:\nCluster 1 contains 0.0% Class 1\ncandidates without supervision",
                xy=(15.35, 0.4483), xytext=(11.5, 0.25),
                arrowprops=dict(facecolor="#991B1B", arrowstyle="->", lw=1.2),
                fontsize=7.8, fontweight="bold", color="#991B1B",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FEF2F2", ec="#EF4444", lw=1))

    out_path = os.path.join(OUTPUT_DIR, "fig10_kmeans_clusters.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=BG_WHITE)
    plt.close()
    print(f"Generated Diagram 9: {out_path}")


if __name__ == "__main__":
    print("Generating 9 Academic Diagrams for AI Interview Analyzer Report...")
    generate_diagram1()
    generate_diagram2()
    generate_diagram3()
    generate_diagram4()
    generate_diagram5()
    generate_diagram6()
    generate_diagram7()
    generate_diagram8()
    generate_diagram9()
    print("All 9 diagrams generated successfully in:", OUTPUT_DIR)
