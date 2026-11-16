"""
================================================================================
AI INTERVIEW ANALYZER - SYSTEM ARCHITECTURE & WORKFLOW DIAGRAMS GENERATOR
Generates 7 publication-grade high-resolution diagrams (300 DPI) for the project report:
1. System Architecture Diagram (MySQL 8.0, 1816 questions, Faster-Whisper, MediaPipe)
2. Interview Workflow Diagram (6-step end-to-end lifecycle)
3. ML Training Pipeline Diagram (Corpus partition, MiniLM, Random Forest, Metrics)
4. ML Prediction and Scoring Workflow (Real-time inference, multi-rubric, guards)
5. Use Case Diagram (Candidate vs Administrator governance)
6. Database Entity-Relationship (ER) Diagram (MySQL 8.0 Port 3307 schema)
7. Sequence Diagram (Full session execution lifecycle)
================================================================================
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

OUTPUT_DIR = os.path.join("docs", "diagrams")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Executive Modern Academic Palette
NAVY_PRIMARY = "#0f2b5c"     # Deep Oxford Navy
BLUE_SECONDARY = "#0284c7"   # Sapphire Blue
TEAL_ACCENT = "#0f766e"      # Deep Teal
EMERALD_SUCCESS = "#15803d"  # Forest Emerald
AMBER_WARN = "#b45309"       # Deep Amber
INDIGO_PURPLE = "#4f46e5"    # Royal Indigo
SLATE_DARK = "#0f172a"       # Slate 900
SLATE_MUTED = "#475569"      # Slate 600
CARD_BG = "#f8fafc"          # Slate 50
BORDER_COLOR = "#94a3b8"     # Slate 400


# ------------------------------------------------------------------------------
# 1. OVERALL SYSTEM ARCHITECTURE DIAGRAM
# ------------------------------------------------------------------------------
def generate_system_architecture():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.5)
    ax.axis("off")

    # Header
    ax.text(7, 7.15, "AI INTERVIEW ANALYZER — ENTERPRISE SYSTEM ARCHITECTURE", 
            ha="center", va="center", fontsize=15, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(7, 6.8, "Three-Tier Decoupled Architecture: Presentation Layer, FastAPI Gateway, Multimodal ML Engines & MySQL 8.0",
            ha="center", va="center", fontsize=9.5, color=SLATE_MUTED)

    # 1. Presentation Layer (Top)
    client_box = FancyBboxPatch((0.6, 5.25), 12.8, 1.35, boxstyle="round,pad=0.08,rounding_size=0.12",
                                ec=BLUE_SECONDARY, fc="#f0f9ff", lw=1.6)
    ax.add_patch(client_box)
    ax.text(0.9, 6.25, "PRESENTATION LAYER — SINGLE PAGE APPLICATION (SPA)", fontsize=10.5, fontweight="bold", color=NAVY_PRIMARY)
    
    components = [
        ("UI & Glassmorphism", "HTML5, CSS3, Modern UI\nResponsive 320px–1920px Viewports"),
        ("Client State Manager", "Modular JavaScript (ES6+)\nInterview Controller & Audio Pipeline"),
        ("MediaStream Capture", "WebRTC MediaStream API\nMic Audio Blob + Webcam Feed"),
        ("Live Visual Analytics", "Chart.js Telemetry Charts\nPDF Dossier Export Engine")
    ]
    for i, (title, desc) in enumerate(components):
        x = 0.9 + i * 3.1
        box = FancyBboxPatch((x, 5.35), 2.9, 0.78, boxstyle="round,pad=0.05,rounding_size=0.08",
                             ec=BORDER_COLOR, fc="#ffffff", lw=1)
        ax.add_patch(box)
        ax.text(x + 1.45, 5.85, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY_PRIMARY)
        ax.text(x + 1.45, 5.52, desc, ha="center", va="center", fontsize=7.5, color=SLATE_MUTED)

    # Down arrow
    ax.annotate("", xy=(7, 4.8), xytext=(7, 5.25),
                arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.text(7.2, 5.02, "RESTful APIs / Multipart Audio Form / JWT Auth", fontsize=8.2, fontweight="bold", color=BLUE_SECONDARY)

    # 2. Application Gateway Layer (Middle)
    api_box = FancyBboxPatch((0.6, 3.25), 12.8, 1.45, boxstyle="round,pad=0.08,rounding_size=0.12",
                             ec=NAVY_PRIMARY, fc="#f8fafc", lw=1.6)
    ax.add_patch(api_box)
    ax.text(0.9, 4.35, "APPLICATION GATEWAY LAYER — FASTAPI BACKEND (PYTHON 3.11)", fontsize=10.5, fontweight="bold", color=NAVY_PRIMARY)

    api_modules = [
        ("Authentication & RBAC", "OAuth2 Password Bearer & JWT\nRole Access (Candidate / Admin)"),
        ("Session Orchestrator", "Question Dispatch, Answer Routing\nSession Lifecycle State Machine"),
        ("Evaluation Pipeline", "Deterministic NLP Rule Engine\nSemantic Alignment & Rubric Scores"),
        ("Curated Question Engine", "1,816 Curated Questions Bank\n7 Roles & 6 Taxonomy Categories")
    ]
    for i, (title, desc) in enumerate(api_modules):
        x = 0.9 + i * 3.1
        box = FancyBboxPatch((x, 3.35), 2.9, 0.85, boxstyle="round,pad=0.05,rounding_size=0.08",
                             ec=BORDER_COLOR, fc="#ffffff", lw=1)
        ax.add_patch(box)
        ax.text(x + 1.45, 3.92, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY_PRIMARY)
        ax.text(x + 1.45, 3.55, desc, ha="center", va="center", fontsize=7.5, color=SLATE_MUTED)

    # Arrows to 3 sub-engines
    ax.annotate("", xy=(2.6, 2.7), xytext=(2.6, 3.25), arrowprops=dict(arrowstyle="->", lw=2, color=TEAL_ACCENT))
    ax.annotate("", xy=(7.0, 2.7), xytext=(7.0, 3.25), arrowprops=dict(arrowstyle="->", lw=2, color=AMBER_WARN))
    ax.annotate("", xy=(11.4, 2.7), xytext=(11.4, 3.25), arrowprops=dict(arrowstyle="->", lw=2, color=INDIGO_PURPLE))

    # 3. Microservices & Storage Layer (Bottom Row)
    # 3a. ML NLP Scoring Engine
    ml_box = FancyBboxPatch((0.6, 0.4), 3.9, 2.3, boxstyle="round,pad=0.08,rounding_size=0.12",
                            ec=TEAL_ACCENT, fc="#f0fdfa", lw=1.6)
    ax.add_patch(ml_box)
    ax.text(2.55, 2.4, "ML NLP SCORING ENGINE", ha="center", fontsize=9.8, fontweight="bold", color=TEAL_ACCENT)
    ml_items = [
        "SentenceTransformer ('all-MiniLM-L6-v2')",
        "384-Dim Dense Semantic Embeddings",
        "Random Forest Regressor (350 Trees)",
        "Zero-Floor Heuristic Non-Answer Guard",
        "MAE: 0.4798 | RMSE: 0.6596 | R²: 0.9985"
    ]
    for idx, item in enumerate(ml_items):
        ax.text(0.85, 2.05 - idx * 0.36, f"• {item}", fontsize=7.6, color=SLATE_DARK)

    # 3b. Speech & Vision Pipeline
    av_box = FancyBboxPatch((4.8, 0.4), 4.4, 2.3, boxstyle="round,pad=0.08,rounding_size=0.12",
                            ec=AMBER_WARN, fc="#fffbeb", lw=1.6)
    ax.add_patch(av_box)
    ax.text(7.0, 2.4, "SPEECH & COMPUTER VISION", ha="center", fontsize=9.8, fontweight="bold", color=AMBER_WARN)
    av_items = [
        "Faster-Whisper (Int8 CTranslate2 Engine)",
        "Speech-to-Text Transcription & Timestamps",
        "Pacing Analysis (Conversational 110–160 WPM)",
        "Speech Filler Detection ('um', 'uh', 'like')",
        "MediaPipe FaceMesh (478 3D Landmarks)",
        "Real-Time Eye Gaze Tracking & Attention %"
    ]
    for idx, item in enumerate(av_items):
        ax.text(5.05, 2.05 - idx * 0.36, f"• {item}", fontsize=7.6, color=SLATE_DARK)

    # 3c. Relational Database Engine
    db_box = FancyBboxPatch((9.5, 0.4), 3.9, 2.3, boxstyle="round,pad=0.08,rounding_size=0.12",
                            ec=INDIGO_PURPLE, fc="#faf5ff", lw=1.6)
    ax.add_patch(db_box)
    ax.text(11.45, 2.4, "ENTERPRISE PERSISTENCE LAYER", ha="center", fontsize=9.8, fontweight="bold", color=INDIGO_PURPLE)
    db_items = [
        "MySQL 8.0 Relational DB (Port 3307)",
        "SQLAlchemy 2.0 ORM (Connection Pool: 10)",
        "1,816 Curated Question Bank Table",
        "User Profiles, Sessions & Answer Dossiers",
        "Role-Based Access Control & Audit Logs"
    ]
    for idx, item in enumerate(db_items):
        ax.text(9.75, 2.05 - idx * 0.36, f"• {item}", fontsize=7.6, color=SLATE_DARK)

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "01_system_architecture.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 2. INTERVIEW WORKFLOW DIAGRAM
# ------------------------------------------------------------------------------
def generate_interview_workflow():
    fig, ax = plt.subplots(figsize=(13, 6.8), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    ax.text(6.5, 6.45, "END-TO-END CANDIDATE INTERVIEW LIFECYCLE WORKFLOW", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(6.5, 6.15, "Sequential Execution: Setup -> Hardware Check -> Question Dispatch -> Capture -> NLP -> Final Report",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    steps = [
        ("Step 1: Setup & Profile", "Candidate authenticates, selects Job Track (SWE, ML, Frontend, Backend, DevOps, Data) or uploads Resume for PDF keyword parsing.", 0.8, 3.8, NAVY_PRIMARY),
        ("Step 2: Device Check", "System tests microphone audio levels, webcam video feed, and browser WebRTC compatibility before interview initiation.", 4.9, 3.8, BLUE_SECONDARY),
        ("Step 3: Question Dispatch", "Backend question engine selects calibrated technical questions from 1,816 curated question repository matching role & seniority.", 9.0, 3.8, TEAL_ACCENT),
        ("Step 4: Live Answer Capture", "Candidate records audio answer while MediaPipe tracks face landmarks, head posture, and visual eye gaze attention in real time.", 9.0, 1.0, AMBER_WARN),
        ("Step 5: Transcription & NLP", "Faster-Whisper converts audio to text. NLP engine evaluates Concept Coverage (50%), Semantic Alignment (25%), and Prompt Relevance (25%).", 4.9, 1.0, INDIGO_PURPLE),
        ("Step 6: Scoring & Report", "Random Forest Regressor infers technical score (0–100). Aggregator compiles speech & vision telemetry into an interactive PDF dossier.", 0.8, 1.0, EMERALD_SUCCESS)
    ]

    for title, desc, x, y, color in steps:
        box = FancyBboxPatch((x, y), 3.3, 1.85, boxstyle="round,pad=0.06,rounding_size=0.1",
                             ec=color, fc="#ffffff", lw=1.5)
        ax.add_patch(box)
        header_bar = FancyBboxPatch((x, y + 1.35), 3.3, 0.5, boxstyle="round,pad=0.03,rounding_size=0.06",
                                    ec=color, fc=color, lw=1)
        ax.add_patch(header_bar)
        ax.text(x + 1.65, y + 1.6, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#ffffff")
        ax.text(x + 1.65, y + 0.68, desc, ha="center", va="center", fontsize=7.6, color=SLATE_DARK, wrap=True)

    # Workflow arrows
    ax.annotate("", xy=(4.9, 4.7), xytext=(4.1, 4.7), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.annotate("", xy=(9.0, 4.7), xytext=(8.2, 4.7), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.annotate("", xy=(10.65, 2.85), xytext=(10.65, 3.8), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.annotate("", xy=(8.2, 1.9), xytext=(9.0, 1.9), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.annotate("", xy=(4.1, 1.9), xytext=(4.9, 1.9), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "02_interview_workflow.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 3. ML TRAINING PIPELINE DIAGRAM
# ------------------------------------------------------------------------------
def generate_ml_training_pipeline():
    fig, ax = plt.subplots(figsize=(14, 6.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    ax.text(7, 6.45, "MACHINE LEARNING MODEL TRAINING & VALIDATION PIPELINE", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(7, 6.15, "Corpus Ingestion (3,193 Records) -> MiniLM Embeddings -> Isolated Scaler -> 350-Tree Random Forest",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    blocks = [
        ("1. Multi-Source Ingestion", ["Academic QA (1,806)", "HF Interview QA (1,227)", "Hard Negatives (160)", "Total Records: 3,193"], 0.6, 2.5, NAVY_PRIMARY),
        ("2. Data Preparation", ["Zero Duplicate Overlap", "Null Value Verification", "Regex Token Normalization", "Strict Split Isolation"], 3.3, 2.5, BLUE_SECONDARY),
        ("3. Feature Extraction", ["MiniLM-L6-v2 Embeddings", "Cosine Similarity (384-d)", "Coverage & Depth Rubrics", "Lexical Overlap Metrics"], 6.0, 2.5, TEAL_ACCENT),
        ("4. Strict Split Partition", ["Train Split: 2,651 rows", "Validation Split: 270 rows", "Held-Out Test: 272 rows", "Zero Target Snooping"], 8.7, 2.5, AMBER_WARN),
        ("5. Random Forest Fit", ["350 Regressor Trees", "Max Depth: 10", "5-Fold Cross Validation", "Mean MAE: 0.472 | R²: 0.998"], 11.4, 2.5, EMERALD_SUCCESS)
    ]

    for title, items, x, y, color in blocks:
        box = FancyBboxPatch((x, y), 2.2, 3.1, boxstyle="round,pad=0.06,rounding_size=0.1",
                             ec=color, fc="#f8fafc", lw=1.5)
        ax.add_patch(box)
        header = FancyBboxPatch((x, y + 2.55), 2.2, 0.55, boxstyle="round,pad=0.03,rounding_size=0.06",
                                ec=color, fc=color, lw=1)
        ax.add_patch(header)
        ax.text(x + 1.1, y + 2.82, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#ffffff")
        for i, item in enumerate(items):
            ax.text(x + 0.12, y + 2.1 - i * 0.48, f"• {item}", fontsize=7.4, color=SLATE_DARK)

    for i in range(4):
        ax.annotate("", xy=(3.3 + i * 2.7, 4.0), xytext=(2.8 + i * 2.7, 4.0),
                    arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))

    # Persisted Artifacts Banner
    export_box = FancyBboxPatch((2.0, 0.4), 10.0, 1.4, boxstyle="round,pad=0.06,rounding_size=0.1",
                                ec=INDIGO_PURPLE, fc="#faf5ff", lw=1.5)
    ax.add_patch(export_box)
    ax.text(7.0, 1.45, "PERSISTED PRODUCTION ARTIFACTS & EMPIRICAL BENCHMARKS", ha="center", fontsize=9.2, fontweight="bold", color=INDIGO_PURPLE)
    ax.text(7.0, 1.08, "interview_scoring_model.pkl (Random Forest Regressor, 350 Trees)  |  scoring_scaler.pkl (StandardScaler)",
            ha="center", fontsize=8.2, color=SLATE_DARK)
    ax.text(7.0, 0.72, "Held-Out Test Partition (N = 272): MAE = 0.4798 | RMSE = 0.6596 | R² = 0.9985 | 5-Fold MAE = 0.4720",
            ha="center", fontsize=8.2, color=SLATE_MUTED)

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "03_ml_training_pipeline.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 4. ML PREDICTION & SCORING WORKFLOW DIAGRAM
# ------------------------------------------------------------------------------
def generate_prediction_workflow():
    fig, ax = plt.subplots(figsize=(13, 6.8), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    ax.text(6.5, 6.45, "REAL-TIME ML INFERENCE & MULTI-CRITERIA SCORING WORKFLOW", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(6.5, 6.15, "Mathematical Pipeline: Speech -> ASR -> MiniLM -> 6-Feature Extraction -> RF Regressor -> Calibrated Output",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    stages = [
        ("1. Input Intake", "Candidate Audio (WAV)\n+ Target Question Context", 0.6, 3.6, NAVY_PRIMARY),
        ("2. Speech Recognition", "Faster-Whisper (Int8)\nTranscribed Answer Text", 3.1, 3.6, BLUE_SECONDARY),
        ("3. Embedding Generator", "SentenceTransformer MiniLM\n384-d Cosine Similarity", 5.6, 3.6, TEAL_ACCENT),
        ("4. Feature Vector", "[Similarity, Lengths, Rubric\nCoverage, Alignment, Depth]", 8.1, 3.6, AMBER_WARN),
        ("5. Random Forest Model", "350 Trees Ensemble Regressor\nSurrogate Quality Predictor", 10.6, 3.6, EMERALD_SUCCESS),
    ]

    for title, desc, x, y, color in stages:
        box = FancyBboxPatch((x, y), 2.0, 1.9, boxstyle="round,pad=0.06,rounding_size=0.1",
                             ec=color, fc="#f8fafc", lw=1.5)
        ax.add_patch(box)
        header = FancyBboxPatch((x, y + 1.4), 2.0, 0.5, boxstyle="round,pad=0.03,rounding_size=0.06",
                                ec=color, fc=color, lw=1)
        ax.add_patch(header)
        ax.text(x + 1.0, y + 1.65, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#ffffff")
        ax.text(x + 1.0, y + 0.65, desc, ha="center", va="center", fontsize=7.4, color=SLATE_DARK)

    for i in range(4):
        ax.annotate("", xy=(3.1 + i * 2.5, 4.5), xytext=(2.6 + i * 2.5, 4.5),
                    arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))

    # Guardrails box
    post_box = FancyBboxPatch((1.5, 0.4), 10.0, 2.3, boxstyle="round,pad=0.06,rounding_size=0.1",
                              ec=INDIGO_PURPLE, fc="#faf5ff", lw=1.5)
    ax.add_patch(post_box)
    ax.text(6.5, 2.35, "PRODUCTION POST-PROCESSING, HEURISTIC GUARDS & REPORT CALIBRATION", ha="center", fontsize=9.5, fontweight="bold", color=INDIGO_PURPLE)
    
    post_items = [
        ("Zero-Floor Non-Answer Guard", "If answer word count < 3 or evasive ('I don't know', gibberish), score is clamped strictly to 0.0."),
        ("Score Range Bound Guarantee", "Raw regression output clamped strictly to [0.0, 100.0] range, eliminating mathematical overshoot."),
        ("Multi-Dimensional Metric Breakdown", "Generates granular feedback: Technical Score (0–100), Speaking Pacing (WPM), Eye Gaze Attention (%)."),
        ("Actionable Diagnostic Advice", "Identifies missing technical concepts, highlights strengths, and quantifies speech filler penalties.")
    ]
    for idx, (head, text) in enumerate(post_items):
        ax.text(1.8, 1.95 - idx * 0.42, f"• {head}: ", fontsize=7.8, fontweight="bold", color=NAVY_PRIMARY)
        ax.text(4.7, 1.95 - idx * 0.42, text, fontsize=7.6, color=SLATE_DARK)

    ax.annotate("", xy=(10.8, 2.7), xytext=(11.6, 3.6),
                arrowprops=dict(arrowstyle="->", lw=2, color=INDIGO_PURPLE, connectionstyle="arc3,rad=0.3"))

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "04_ml_prediction_workflow.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 5. USE CASE DIAGRAM (USER & ADMIN)
# ------------------------------------------------------------------------------
def generate_use_case_diagram():
    fig, ax = plt.subplots(figsize=(13, 7.2), dpi=300)
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    ax.text(6.5, 6.85, "UML USE CASE DIAGRAM: CANDIDATE & ADMINISTRATOR ACTORS", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(6.5, 6.55, "Separation of Candidate Practice Capabilities vs Enterprise Governance & Question Bank Curation",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    # Candidate Actor (Left)
    ax.text(1.2, 4.4, "CANDIDATE\n(STUDENT)", ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY_PRIMARY)
    circle_user = plt.Circle((1.2, 5.1), 0.32, color=NAVY_PRIMARY, fill=False, lw=2)
    ax.add_patch(circle_user)
    ax.plot([1.2, 1.2], [4.1, 4.78], color=NAVY_PRIMARY, lw=2)
    ax.plot([0.8, 1.6], [4.5, 4.5], color=NAVY_PRIMARY, lw=2)
    ax.plot([1.2, 0.8], [4.1, 3.6], color=NAVY_PRIMARY, lw=2)
    ax.plot([1.2, 1.6], [4.1, 3.6], color=NAVY_PRIMARY, lw=2)

    # Administrator Actor (Right)
    ax.text(11.8, 4.4, "ADMINISTRATOR\n(EVALUATOR)", ha="center", va="center", fontsize=9.5, fontweight="bold", color=AMBER_WARN)
    circle_admin = plt.Circle((11.8, 5.1), 0.32, color=AMBER_WARN, fill=False, lw=2)
    ax.add_patch(circle_admin)
    ax.plot([11.8, 11.8], [4.1, 4.78], color=AMBER_WARN, lw=2)
    ax.plot([11.4, 12.2], [4.5, 4.5], color=AMBER_WARN, lw=2)
    ax.plot([11.8, 11.4], [4.1, 3.6], color=AMBER_WARN, lw=2)
    ax.plot([11.8, 12.2], [4.1, 3.6], color=AMBER_WARN, lw=2)

    # System Boundary Box (Center)
    sys_box = FancyBboxPatch((2.6, 0.4), 7.8, 5.8, boxstyle="round,pad=0.08,rounding_size=0.12",
                             ec=BORDER_COLOR, fc="#ffffff", lw=1.5, ls="--")
    ax.add_patch(sys_box)
    ax.text(6.5, 5.95, "AI Interview Analyzer Subsystem Boundary", ha="center", fontsize=10.2, fontweight="bold", color=NAVY_PRIMARY)

    user_use_cases = [
        ("Register & Authenticate Account", 5.2),
        ("Upload Resume & Extract Keywords", 4.4),
        ("Configure Mock Interview Session", 3.6),
        ("Perform Real-Time Multimodal Interview", 2.8),
        ("View Performance Analytics & Scores", 2.0),
        ("Export Comprehensive PDF Dossier", 1.2),
    ]

    admin_use_cases = [
        ("Curate Question Bank (1,816 Items)", 4.8),
        ("Quarantine / Reactivate Questions", 3.9),
        ("Monitor Live AI Health Telemetry", 3.0),
        ("Manage User Roles & Permissions", 2.1),
        ("Conduct Session Transcript Audits", 1.2),
    ]

    for title, y in user_use_cases:
        ellipse = FancyBboxPatch((2.9, y - 0.26), 3.4, 0.52, boxstyle="round,pad=0.04,rounding_size=0.22",
                                 ec=BLUE_SECONDARY, fc="#f0f9ff", lw=1.2)
        ax.add_patch(ellipse)
        ax.text(4.6, y, title, ha="center", va="center", fontsize=7.6, fontweight="bold", color=SLATE_DARK)
        ax.plot([1.6, 2.9], [4.4, y], color=BLUE_SECONDARY, lw=1.1, ls=":")

    for title, y in admin_use_cases:
        ellipse = FancyBboxPatch((6.8, y - 0.26), 3.3, 0.52, boxstyle="round,pad=0.04,rounding_size=0.22",
                                 ec=AMBER_WARN, fc="#fffbeb", lw=1.2)
        ax.add_patch(ellipse)
        ax.text(8.45, y, title, ha="center", va="center", fontsize=7.6, fontweight="bold", color=SLATE_DARK)
        ax.plot([11.4, 10.1], [4.4, y], color=AMBER_WARN, lw=1.1, ls=":")

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "05_use_case_diagram.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 6. DATABASE ENTITY-RELATIONSHIP (ER) DIAGRAM
# ------------------------------------------------------------------------------
def generate_database_er_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.8)
    ax.axis("off")

    ax.text(7, 7.45, "DATABASE ENTITY-RELATIONSHIP (ER) SCHEMA DIAGRAM", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(7, 7.15, "Production MySQL 8.0 Relational Architecture (Port 3307) with Primary Keys, Foreign Keys & Constraints",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    tables = [
        ("users", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("email", "VARCHAR(255) UNIQUE"),
            ("hashed_password", "VARCHAR(255)"),
            ("full_name", "VARCHAR(100)"),
            ("role", "VARCHAR(20) [candidate/admin]"),
            ("created_at", "DATETIME")
        ], 0.6, 3.8, 3.4, 2.8, NAVY_PRIMARY),

        ("interviews", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("user_id", "INT (FK -> users.id)"),
            ("job_role", "VARCHAR(100)"),
            ("experience_level", "VARCHAR(50)"),
            ("overall_score", "FLOAT"),
            ("status", "VARCHAR(30)"),
            ("created_at", "DATETIME")
        ], 5.3, 3.8, 3.5, 2.8, BLUE_SECONDARY),

        ("questions", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("question_text", "TEXT"),
            ("category", "VARCHAR(50)"),
            ("difficulty", "VARCHAR(30)"),
            ("expected_answer", "TEXT"),
            ("is_active", "BOOLEAN (Default 1)")
        ], 10.0, 3.8, 3.4, 2.8, TEAL_ACCENT),

        ("user_answers", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("interview_id", "INT (FK -> interviews.id)"),
            ("question_id", "INT (FK -> questions.id)"),
            ("candidate_text", "TEXT"),
            ("technical_score", "FLOAT"),
            ("wpm_pacing", "FLOAT"),
            ("gaze_confidence", "FLOAT")
        ], 5.3, 0.4, 3.5, 2.9, AMBER_WARN),

        ("feedback", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("interview_id", "INT (FK -> interviews.id)"),
            ("overall_score", "FLOAT"),
            ("strengths", "TEXT"),
            ("weaknesses", "TEXT"),
            ("recommendations", "TEXT")
        ], 0.6, 0.4, 3.4, 2.8, EMERALD_SUCCESS),

        ("system_audit_logs", [
            ("id", "INT AUTO_INCREMENT (PK)"),
            ("user_id", "INT (FK -> users.id)"),
            ("event_type", "VARCHAR(50)"),
            ("endpoint", "VARCHAR(100)"),
            ("status_code", "INT"),
            ("created_at", "DATETIME")
        ], 10.0, 0.4, 3.4, 2.8, INDIGO_PURPLE),
    ]

    for title, fields, x, y, w, h, color in tables:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.08",
                             ec=color, fc="#ffffff", lw=1.5)
        ax.add_patch(box)
        header = FancyBboxPatch((x, y + h - 0.5), w, 0.5, boxstyle="round,pad=0.02,rounding_size=0.05",
                                ec=color, fc=color, lw=1)
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - 0.25, f"TABLE: {title}", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#ffffff")
        for i, (field_name, field_type) in enumerate(fields):
            is_pk = "PK" in field_type
            is_fk = "FK" in field_type
            f_color = NAVY_PRIMARY if is_pk else (AMBER_WARN if is_fk else SLATE_DARK)
            ax.text(x + 0.12, y + h - 0.85 - i * 0.35, field_name, fontsize=7.3, fontweight="bold" if is_pk else "normal", color=f_color)
            ax.text(x + w - 0.12, y + h - 0.85 - i * 0.35, field_type, ha="right", fontsize=6.9, color=SLATE_MUTED)

    # Relationships
    ax.annotate("", xy=(5.3, 5.2), xytext=(4.0, 5.2), arrowprops=dict(arrowstyle="->", lw=2, color=BLUE_SECONDARY))
    ax.text(4.2, 5.35, "1", fontsize=8, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(5.0, 5.35, "N", fontsize=8, fontweight="bold", color=BLUE_SECONDARY)

    ax.annotate("", xy=(7.05, 3.3), xytext=(7.05, 3.8), arrowprops=dict(arrowstyle="->", lw=2, color=AMBER_WARN))
    ax.text(7.2, 3.55, "1 : N", fontsize=8, fontweight="bold", color=AMBER_WARN)

    ax.annotate("", xy=(8.8, 2.4), xytext=(10.0, 4.2), arrowprops=dict(arrowstyle="->", lw=1.8, color=TEAL_ACCENT, connectionstyle="arc3,rad=0.2"))
    ax.text(9.5, 3.4, "1 : N", fontsize=8, fontweight="bold", color=TEAL_ACCENT)

    ax.annotate("", xy=(4.0, 1.8), xytext=(5.3, 4.2), arrowprops=dict(arrowstyle="->", lw=1.8, color=EMERALD_SUCCESS, connectionstyle="arc3,rad=0.2"))
    ax.text(4.4, 2.8, "1 : 1", fontsize=8, fontweight="bold", color=EMERALD_SUCCESS)

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "06_database_er_diagram.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


# ------------------------------------------------------------------------------
# 7. SEQUENCE DIAGRAM (INTERVIEW SESSION LIFECYCLE)
# ------------------------------------------------------------------------------
def generate_sequence_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7.8)
    ax.axis("off")

    ax.text(7, 7.45, "UML SEQUENCE DIAGRAM: INTERVIEW SESSION EXECUTION LIFECYCLE", 
            ha="center", va="center", fontsize=14, fontweight="bold", color=NAVY_PRIMARY)
    ax.text(7, 7.15, "Synchronous & Asynchronous Message Flow Across Candidate, Frontend, FastAPI, ML & MySQL 8.0 (Port 3307)",
            ha="center", va="center", fontsize=9, color=SLATE_MUTED)

    lifelines = [
        ("Candidate", 1.0, NAVY_PRIMARY),
        ("Frontend UI", 3.0, BLUE_SECONDARY),
        ("FastAPI Gateway", 5.2, TEAL_ACCENT),
        ("Whisper Service", 7.4, AMBER_WARN),
        ("ML Scoring Engine", 9.6, EMERALD_SUCCESS),
        ("MySQL 8.0 DB", 12.0, INDIGO_PURPLE)
    ]

    for name, x, color in lifelines:
        header = FancyBboxPatch((x - 0.8, 6.4), 1.6, 0.5, boxstyle="round,pad=0.03,rounding_size=0.06",
                                ec=color, fc=color, lw=1)
        ax.add_patch(header)
        ax.text(x, 6.65, name, ha="center", va="center", fontsize=8.2, fontweight="bold", color="#ffffff")
        ax.plot([x, x], [0.8, 6.4], color="#cbd5e1", lw=1.2, ls="--")

    messages = [
        (1.0, 3.0, 5.9, "1: Click 'Start Interview'", False),
        (3.0, 5.2, 5.5, "2: POST /api/interview/start (role, tech)", False),
        (5.2, 12.0, 5.1, "3: Query 1,816 Question Bank for Role", False),
        (12.0, 5.2, 4.8, "4: Return Curated Question List", True),
        (5.2, 3.0, 4.5, "5: 200 OK + First Question Data", True),
        (3.0, 1.0, 4.2, "6: Display Question & Prompt Mic/Cam", True),
        (1.0, 3.0, 3.8, "7: Record Voice Answer (Audio Blob)", False),
        (3.0, 5.2, 3.4, "8: POST /api/interview/submit-answer", False),
        (5.2, 7.4, 3.0, "9: Dispatch Audio -> Faster-Whisper", False),
        (7.4, 5.2, 2.7, "10: Return Transcribed Text + WPM", True),
        (5.2, 9.6, 2.3, "11: Dispatch Text -> SentenceTransformer + RF", False),
        (9.6, 5.2, 2.0, "12: Return Technical Score (0–100) + Rubrics", True),
        (5.2, 12.0, 1.6, "13: INSERT user_answers & update session", False),
        (5.2, 3.0, 1.3, "14: 200 OK + Score Feedback & Next Question", True),
        (3.0, 1.0, 1.0, "15: Render Immediate Score Badge & Advice", True)
    ]

    for fx, tx, y, label, is_ret in messages:
        color = BLUE_SECONDARY if not is_ret else EMERALD_SUCCESS
        ls = "-" if not is_ret else "--"
        ax.annotate("", xy=(tx, y), xytext=(fx, y),
                    arrowprops=dict(arrowstyle="->", lw=1.3, color=color, ls=ls))
        mid_x = (fx + tx) / 2
        ax.text(mid_x, y + 0.1, label, ha="center", va="bottom", fontsize=7.2, fontweight="bold" if not is_ret else "normal", color=SLATE_DARK)

    plt.tight_layout()
    out_path = os.path.join(OUTPUT_DIR, "07_sequence_diagram.png")
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Generated: {out_path}")


if __name__ == "__main__":
    print("Generating 7 System Architecture & Workflow Diagrams (High-Resolution 300 DPI)...")
    generate_system_architecture()
    generate_interview_workflow()
    generate_ml_training_pipeline()
    generate_prediction_workflow()
    generate_use_case_diagram()
    generate_database_er_diagram()
    generate_sequence_diagram()
    print("All 7 Diagrams Successfully Generated in docs/diagrams/!")
