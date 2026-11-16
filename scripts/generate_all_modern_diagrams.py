import os
import subprocess

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT_DIR = os.path.abspath("docs/diagrams")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def render_html_to_png(html_content, output_png, width=1560, height=840):
    temp_html = os.path.join(OUTPUT_DIR, "temp_render.html")
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    html_url = "file:///" + temp_html.replace("\\", "/")
    cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--screenshot={output_png}",
        f"--window-size={width},{height}",
        html_url
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(temp_html):
        os.remove(temp_html)
    print(f"Generated {os.path.basename(output_png)}: {res.returncode == 0} ({os.path.getsize(output_png) if os.path.exists(output_png) else 0} bytes)")

# ==============================================================================
# 2. WORKFLOW DIAGRAM
# ==============================================================================
html_workflow = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 30px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 25px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
  h1 { font-size: 26px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  .workflow-grid { width: 1480px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
  .step-card { background: #1c2541; border: 1px solid #3a506b; border-radius: 14px; padding: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.3); position: relative; }
  .step-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px; }
  .step-badge { width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 14px; font-weight: 800; color: white; }
  .step-title { font-size: 14.5px; font-weight: 700; color: #ffffff; }
  .step-icon { font-size: 20px; }
  .step-desc { font-size: 11.5px; color: #cbd5e1; line-height: 1.6; }
  .step-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
  .tag { font-size: 10px; font-weight: 600; padding: 3px 8px; border-radius: 4px; background: rgba(255,255,255,0.06); color: #94a3b8; }

  .card-1 .step-badge { background: #0284c7; }
  .card-2 .step-badge { background: #0d9488; }
  .card-3 .step-badge { background: #4f46e5; }
  .card-4 .step-badge { background: #d97706; }
  .card-5 .step-badge { background: #7c3aed; }
  .card-6 .step-badge { background: #16a34a; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">Sequential Process Pipeline</div>
    <h1>END-TO-END CANDIDATE INTERVIEW LIFECYCLE WORKFLOW</h1>
    <div class="subtitle">From Initial Profile Setup and Pre-Flight Hardware Checks to Live Multimodal Telemetry and Scoring</div>
  </div>

  <div class="workflow-grid">
    <!-- Step 1 -->
    <div class="step-card card-1">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">1</div>
          <div class="step-title">Setup & Profile Config</div>
        </div>
        <div class="step-icon">👤</div>
      </div>
      <div class="step-desc">Candidate registers/authenticates via OAuth2/JWT. Selects career track (SWE, ML, Frontend, Backend, DevOps, Data) and seniority level, or uploads resume for PyPDF automated skill extraction.</div>
      <div class="step-tags">
        <span class="tag">OAuth2 / JWT</span><span class="tag">PyPDF Parser</span><span class="tag">Skill Taxonomy</span>
      </div>
    </div>

    <!-- Step 2 -->
    <div class="step-card card-2">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">2</div>
          <div class="step-title">Hardware & Device Check</div>
        </div>
        <div class="step-icon">🎙️</div>
      </div>
      <div class="step-desc">Browser initiates WebRTC MediaStream. Tests microphone audio input levels, background noise, and webcam feed. Candidate confirms functional camera and audio before interview initiation.</div>
      <div class="step-tags">
        <span class="tag">WebRTC API</span><span class="tag">Audio Meter</span><span class="tag">Webcam Check</span>
      </div>
    </div>

    <!-- Step 3 -->
    <div class="step-card card-3">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">3</div>
          <div class="step-title">Question Dispatch Engine</div>
        </div>
        <div class="step-icon">📋</div>
      </div>
      <div class="step-desc">Backend selects calibrated technical questions from 1,816 curated question repository matching track and seniority. Enforces anti-leakage guards so expected answers remain secure on server.</div>
      <div class="step-tags">
        <span class="tag">1,816 Questions</span><span class="tag">Track Matching</span><span class="tag">Zero Leakage</span>
      </div>
    </div>

    <!-- Step 4 -->
    <div class="step-card card-4">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">4</div>
          <div class="step-title">Live Multimodal Recording</div>
        </div>
        <div class="step-icon">🎥</div>
      </div>
      <div class="step-desc">Candidate records spoken response. MediaRecorder encodes audio into temporary WAV blobs. In parallel, MediaPipe Face Landmarker tracks 478 3D landmarks for real-time eye gaze and head pose.</div>
      <div class="step-tags">
        <span class="tag">Audio Blob</span><span class="tag">MediaPipe (478 pts)</span><span class="tag">Gaze Tracking</span>
      </div>
    </div>

    <!-- Step 5 -->
    <div class="step-card card-5">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">5</div>
          <div class="step-title">ASR Transcription & NLP</div>
        </div>
        <div class="step-icon">⚡</div>
      </div>
      <div class="step-desc">Faster-Whisper converts candidate audio to text. NLP engine extracts semantic similarity (MiniLM-L6-v2), concept coverage, lexical overlap, and technical depth metrics with zero-floor non-answer guards.</div>
      <div class="step-tags">
        <span class="tag">Faster-Whisper</span><span class="tag">SentenceTransformer</span><span class="tag">WPM Pacing</span>
      </div>
    </div>

    <!-- Step 6 -->
    <div class="step-card card-6">
      <div class="step-header">
        <div style="display: flex; align-items: center; gap: 10px;">
          <div class="step-badge">6</div>
          <div class="step-title">Multimodal Scoring & Report</div>
        </div>
        <div class="step-icon">📊</div>
      </div>
      <div class="step-desc">Random Forest regressor (350 trees) infers multi-criteria technical score (0–100). Aggregator compiles speech cadence and visual attention into an interactive dashboard with cryptographic PDF dossier.</div>
      <div class="step-tags">
        <span class="tag">Random Forest (350T)</span><span class="tag">Chart.js Dashboard</span><span class="tag">PDF Export</span>
      </div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# 3. ML TRAINING PIPELINE
# ==============================================================================
html_ml_pipeline = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 30px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 25px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
  h1 { font-size: 26px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  .pipeline-row { width: 1500px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 20px; }
  .stage-card { background: #1c2541; border: 1px solid #3a506b; border-radius: 12px; padding: 16px; box-shadow: 0 8px 20px rgba(0,0,0,0.3); }
  .stage-badge { font-size: 11px; font-weight: 700; text-transform: uppercase; margin-bottom: 8px; display: flex; align-items: center; gap: 6px; }
  .stage-title { font-size: 14px; font-weight: 700; color: #ffffff; margin-bottom: 10px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 6px; }
  .stage-list { list-style: none; }
  .stage-list li { font-size: 11px; color: #cbd5e1; margin-bottom: 6px; display: flex; align-items: flex-start; gap: 6px; line-height: 1.4; }
  .stage-list li::before { content: "•"; color: #38bdf8; font-weight: bold; }

  .artifacts-card { width: 1500px; background: rgba(124, 58, 237, 0.15); border: 1px solid #7c3aed; border-radius: 12px; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; }
  .art-left h3 { font-size: 14px; font-weight: 700; color: #c4b5fd; margin-bottom: 4px; }
  .art-left p { font-size: 11.5px; color: #e2e8f0; }
  .art-badges { display: flex; gap: 10px; }
  .art-badge { background: #7c3aed; color: white; padding: 6px 14px; border-radius: 6px; font-size: 11px; font-weight: 700; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">Machine Learning Lifecycle</div>
    <h1>MACHINE LEARNING MODEL TRAINING & VALIDATION PIPELINE</h1>
    <div class="subtitle">Multi-Source Corpus Ingestion (3,193 Records) -> MiniLM Embeddings -> Isolated Scaler -> 350-Tree Random Forest</div>
  </div>

  <div class="pipeline-row">
    <!-- Stage 1 -->
    <div class="stage-card">
      <div class="stage-badge" style="color: #38bdf8;"><span>📥</span> Stage 1</div>
      <div class="stage-title">Multi-Source Ingestion</div>
      <ul class="stage-list">
        <li><strong>Academic QA:</strong> 1,806 pairs from academic curricula.</li>
        <li><strong>Conversational QA:</strong> 1,227 interview coaching pairs.</li>
        <li><strong>Synthetic Hard Negatives:</strong> 160 evasive/off-topic pairs.</li>
        <li><strong>Total Available Corpus:</strong> 3,193 raw records.</li>
      </ul>
    </div>

    <!-- Stage 2 -->
    <div class="stage-card">
      <div class="stage-badge" style="color: #2dd4bf;"><span>🧹</span> Stage 2</div>
      <div class="stage-title">Data Preparation</div>
      <ul class="stage-list">
        <li><strong>Zero Duplicates:</strong> Strict deduplication across prompt sets.</li>
        <li><strong>Null Imputation:</strong> Exactly zero missing fields.</li>
        <li><strong>Regex Normalization:</strong> Preserves domain acronyms (API, SQL).</li>
        <li><strong>Partition Isolation:</strong> Zero cross-split lookahead bias.</li>
      </ul>
    </div>

    <!-- Stage 3 -->
    <div class="stage-card">
      <div class="stage-badge" style="color: #818cf8;"><span>🔬</span> Stage 3</div>
      <div class="stage-title">Feature Engineering</div>
      <ul class="stage-list">
        <li><strong>all-MiniLM-L6-v2:</strong> 384-dimensional dense embeddings.</li>
        <li><strong>Cosine Distance:</strong> Measures conceptual alignment.</li>
        <li><strong>Lexical & Length:</strong> Jaccard overlap, word count, TTR.</li>
        <li><strong>Multi-Criteria Rubrics:</strong> Coverage & technical depth.</li>
      </ul>
    </div>

    <!-- Stage 4 -->
    <div class="stage-card">
      <div class="stage-badge" style="color: #fbbf24;"><span>✂️</span> Stage 4</div>
      <div class="stage-title">Partition Accounting</div>
      <ul class="stage-list">
        <li><strong>Training Split:</strong> 2,651 production records.</li>
        <li><strong>Validation Split:</strong> 270 reserved tuning records.</li>
        <li><strong>Held-Out Test Split:</strong> 272 evaluation records.</li>
        <li><strong>Scaler Fit Isolation:</strong> Fit on train, transform on test.</li>
      </ul>
    </div>

    <!-- Stage 5 -->
    <div class="stage-card">
      <div class="stage-badge" style="color: #4ade80;"><span>🌲</span> Stage 5</div>
      <div class="stage-title">Ensemble Model Fit</div>
      <ul class="stage-list">
        <li><strong>Random Forest:</strong> 350 regressor decision trees.</li>
        <li><strong>Tree Depth:</strong> Constrained to max depth 10.</li>
        <li><strong>5-Fold CV:</strong> Mean MAE = 0.4720 across folds.</li>
        <li><strong>Surrogate Regressor:</strong> Reproduces continuous rubric.</li>
      </ul>
    </div>
  </div>

  <div class="artifacts-card">
    <div class="art-left">
      <h3>PERSISTED PRODUCTION ARTIFACTS & INDEPENDENT TEST BENCHMARKS</h3>
      <p>Artifacts: <code>interview_scoring_model.pkl</code> (350 Trees) | <code>scoring_scaler.pkl</code> (StandardScaler) | <code>vif_analysis.csv</code> (All VIF &lt; 1.6)</p>
    </div>
    <div class="art-badges">
      <div class="art-badge">Test MAE: 0.4798</div>
      <div class="art-badge">Test RMSE: 0.6596</div>
      <div class="art-badge">Test R²: 0.9985</div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# 4. PREDICTION WORKFLOW
# ==============================================================================
html_prediction = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 30px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 25px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
  h1 { font-size: 26px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  .pipeline-row { width: 1480px; display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; margin-bottom: 20px; }
  .step-box { background: #1c2541; border: 1px solid #3a506b; border-radius: 12px; padding: 18px; box-shadow: 0 8px 20px rgba(0,0,0,0.3); text-align: center; }
  .step-num { width: 28px; height: 28px; border-radius: 50%; background: #0284c7; color: white; display: inline-flex; align-items: center; justify-content: center; font-size: 12px; font-weight: bold; margin-bottom: 10px; }
  .step-title { font-size: 14px; font-weight: 700; color: #ffffff; margin-bottom: 6px; }
  .step-desc { font-size: 11px; color: #cbd5e1; line-height: 1.5; }

  .guards-box { width: 1480px; background: rgba(16, 185, 129, 0.12); border: 1px solid #10b981; border-radius: 12px; padding: 18px 24px; }
  .guards-title { font-size: 14px; font-weight: 700; color: #34d399; margin-bottom: 10px; display: flex; align-items: center; gap: 8px; }
  .guards-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
  .guard-item { font-size: 11px; color: #e2e8f0; line-height: 1.4; }
  .guard-item strong { color: #ffffff; display: block; margin-bottom: 3px; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">Live Execution Pipeline</div>
    <h1>REAL-TIME ML INFERENCE & MULTI-CRITERIA SCORING WORKFLOW</h1>
    <div class="subtitle">Speech Audio -> Faster-Whisper ASR -> MiniLM Embeddings -> Feature Vector -> Random Forest Regressor -> Feedback</div>
  </div>

  <div class="pipeline-row">
    <div class="step-box">
      <div class="step-num">1</div>
      <div class="step-title">Audio Intake</div>
      <div class="step-desc">Multipart form upload of candidate voice recording (WAV) along with target question context and role metadata.</div>
    </div>
    <div class="step-box">
      <div class="step-num">2</div>
      <div class="step-title">Whisper ASR</div>
      <div class="step-desc">Faster-Whisper (Int8 CTranslate2) converts voice to raw text transcript with word-level timestamps and speech rate.</div>
    </div>
    <div class="step-box">
      <div class="step-num">3</div>
      <div class="step-title">Embedding Engine</div>
      <div class="step-desc">SentenceTransformer all-MiniLM-L6-v2 maps candidate response and reference answer into 384-d semantic space.</div>
    </div>
    <div class="step-box">
      <div class="step-num">4</div>
      <div class="step-title">Feature Extractor</div>
      <div class="step-desc">Computes 7-dimensional vector: semantic similarity, concept coverage, keyword alignment, depth, and length rubrics.</div>
    </div>
    <div class="step-box">
      <div class="step-num">5</div>
      <div class="step-title">RF Regressor</div>
      <div class="step-desc">Ensemble of 350 decision trees infers continuous candidate technical score (0–100) calibrated against ground truth.</div>
    </div>
  </div>

  <div class="guards-box">
    <div class="guards-title"><span>🛡️</span> PRODUCTION GUARDRAILS, HEURISTICS & CALIBRATED REPORT SYNTHESIS</div>
    <div class="guards-grid">
      <div class="guard-item">
        <strong>Zero-Floor Non-Answer Guard</strong>
        If candidate response is &lt;3 words, contains "I don't know", or off-topic evasions, score is clamped strictly to 0.0.
      </div>
      <div class="guard-item">
        <strong>Mathematical Range Guarantee</strong>
        Regression output is strictly clamped to [0.0, 100.0] bounds, preventing any anomalous overshoot or negative scores.
      </div>
      <div class="guard-item">
        <strong>Multimodal Score Aggregation</strong>
        Combines technical accuracy (0–100), speaking pacing (WPM), speech filler counts, and MediaPipe eye gaze attention.
      </div>
      <div class="guard-item">
        <strong>Actionable Diagnostic Cards</strong>
        Synthesizes personalized strength bullet points, targeted technical omissions, and cryptographic PDF evaluation dossiers.
      </div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# 5. USE CASE DIAGRAM
# ==============================================================================
html_use_case = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 30px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 25px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
  h1 { font-size: 26px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  .use-case-container { width: 1480px; display: grid; grid-template-columns: 260px 1fr 260px; gap: 24px; align-items: center; }
  
  .actor-box { background: #1c2541; border: 2px solid #3a506b; border-radius: 14px; padding: 24px; text-align: center; box-shadow: 0 10px 25px rgba(0,0,0,0.3); }
  .actor-avatar { width: 70px; height: 70px; border-radius: 50%; margin: 0 auto 12px; display: flex; align-items: center; justify-content: center; font-size: 32px; }
  .actor-candidate .actor-avatar { background: rgba(56, 189, 248, 0.2); border: 2px solid #38bdf8; }
  .actor-admin .actor-avatar { background: rgba(245, 158, 11, 0.2); border: 2px solid #f59e0b; }
  .actor-name { font-size: 16px; font-weight: 800; color: #ffffff; margin-bottom: 4px; }
  .actor-role { font-size: 11px; color: #94a3b8; text-transform: uppercase; font-weight: 600; }

  .system-boundary { background: rgba(28, 37, 65, 0.6); border: 2px dashed #0284c7; border-radius: 16px; padding: 24px; position: relative; }
  .boundary-header { text-align: center; font-size: 13px; font-weight: 700; color: #38bdf8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 20px; }
  
  .uc-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .uc-pill { background: #0f172a; border: 1px solid #334155; border-radius: 30px; padding: 12px 20px; font-size: 12px; font-weight: 600; color: #e2e8f0; display: flex; align-items: center; gap: 10px; transition: all 0.2s; }
  .uc-pill-user { border-left: 4px solid #38bdf8; }
  .uc-pill-admin { border-right: 4px solid #f59e0b; justify-content: flex-end; text-align: right; }
  .uc-icon { font-size: 15px; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">UML Behavioral Modeling</div>
    <h1>UML USE CASE DIAGRAM: CANDIDATE & ADMINISTRATOR ROLES</h1>
    <div class="subtitle">Architectural Boundary: Student Practice Simulations vs Enterprise Governance & Question Bank Curation</div>
  </div>

  <div class="use-case-container">
    <!-- Actor: Candidate -->
    <div class="actor-box actor-candidate" style="border-color: #0284c7;">
      <div class="actor-avatar">👨‍💻</div>
      <div class="actor-name">CANDIDATE</div>
      <div class="actor-role">Student / Job Seeker</div>
      <p style="font-size: 11px; color: #cbd5e1; margin-top: 10px;">Authenticated user practicing mock technical interviews.</p>
    </div>

    <!-- System Boundary -->
    <div class="system-boundary">
      <div class="boundary-header">AI INTERVIEW ANALYZER — SUBSYSTEM BOUNDARY</div>
      <div class="uc-grid">
        <!-- Candidate Use Cases -->
        <div style="display: flex; flex-direction: column; gap: 10px;">
          <div class="uc-pill uc-pill-user"><span class="uc-icon">🔑</span> Register & Authenticate Account</div>
          <div class="uc-pill uc-pill-user"><span class="uc-icon">📄</span> Upload Resume & Extract Skills</div>
          <div class="uc-pill uc-pill-user"><span class="uc-icon">⚙️</span> Configure Practice Track & Seniority</div>
          <div class="uc-pill uc-pill-user"><span class="uc-icon">🎙️</span> Perform Audio/Video Mock Interview</div>
          <div class="uc-pill uc-pill-user"><span class="uc-icon">📈</span> View Multimodal Score Dashboard</div>
          <div class="uc-pill uc-pill-user"><span class="uc-icon">📑</span> Export Cryptographic PDF Dossier</div>
        </div>

        <!-- Administrator Use Cases -->
        <div style="display: flex; flex-direction: column; gap: 10px;">
          <div class="uc-pill uc-pill-admin">Curate 1,816 Question Bank <span class="uc-icon">📚</span></div>
          <div class="uc-pill uc-pill-admin">Instant Question Quarantine Toggle <span class="uc-icon">🛡️</span></div>
          <div class="uc-pill uc-pill-admin">Monitor Live AI Health Telemetry <span class="uc-icon">🩺</span></div>
          <div class="uc-pill uc-pill-admin">Inspect Candidate Audio Transcripts <span class="uc-icon">🔍</span></div>
          <div class="uc-pill uc-pill-admin">Manage User Roles & RBAC Gates <span class="uc-icon">👥</span></div>
          <div class="uc-pill uc-pill-admin">Secured Viva Demo Role Toggle (403) <span class="uc-icon">🔒</span></div>
        </div>
      </div>
    </div>

    <!-- Actor: Administrator -->
    <div class="actor-box actor-admin" style="border-color: #f59e0b;">
      <div class="actor-avatar">👨‍🏫</div>
      <div class="actor-name">ADMINISTRATOR</div>
      <div class="actor-role">Evaluator / Institutional Staff</div>
      <p style="font-size: 11px; color: #cbd5e1; margin-top: 10px;">Privileged user managing questions, audits, and platform KPIs.</p>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# 6. DATABASE ER DIAGRAM
# ==============================================================================
html_database = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 25px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 20px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 6px; }
  h1 { font-size: 24px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 12.5px; color: #94a3b8; margin-top: 3px; }

  .db-grid { width: 1480px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
  .table-card { background: #1c2541; border: 1px solid #3a506b; border-radius: 10px; overflow: hidden; box-shadow: 0 8px 20px rgba(0,0,0,0.3); }
  .table-header { padding: 10px 14px; font-size: 13px; font-weight: 800; color: white; display: flex; justify-content: space-between; align-items: center; }
  .table-rows { padding: 10px 14px; }
  .row-item { display: flex; justify-content: space-between; font-size: 11px; padding: 4px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
  .col-name { font-weight: 600; color: #e2e8f0; display: flex; align-items: center; gap: 6px; }
  .col-type { color: #94a3b8; font-family: monospace; font-size: 10.5px; }
  .pk { color: #38bdf8; font-weight: 700; }
  .fk { color: #f59e0b; font-weight: 700; }

  .hdr-users { background: #0284c7; }
  .hdr-interviews { background: #0d9488; }
  .hdr-questions { background: #4f46e5; }
  .hdr-answers { background: #d97706; }
  .hdr-feedback { background: #16a34a; }
  .hdr-logs { background: #7c3aed; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">Relational Architecture</div>
    <h1>DATABASE ENTITY-RELATIONSHIP (ER) SCHEMA DIAGRAM</h1>
    <div class="subtitle">Production MySQL 8.0 Relational Architecture (Port 3307) with Primary Keys, Foreign Keys & 1:N Cardinalities</div>
  </div>

  <div class="db-grid">
    <!-- users -->
    <div class="table-card">
      <div class="table-header hdr-users"><span>TABLE: users</span><span>PK: id</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name">email</span><span class="col-type">VARCHAR(255) UNIQUE</span></div>
        <div class="row-item"><span class="col-name">hashed_password</span><span class="col-type">VARCHAR(255)</span></div>
        <div class="row-item"><span class="col-name">full_name</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row-item"><span class="col-name">role</span><span class="col-type">VARCHAR(20) [candidate/admin]</span></div>
        <div class="row-item"><span class="col-name">created_at</span><span class="col-type">DATETIME</span></div>
      </div>
    </div>

    <!-- interviews -->
    <div class="table-card">
      <div class="table-header hdr-interviews"><span>TABLE: interviews</span><span>FK -> users.id</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name fk">🔗 user_id</span><span class="col-type">INT (FK -> users.id)</span></div>
        <div class="row-item"><span class="col-name">job_role</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row-item"><span class="col-name">experience_level</span><span class="col-type">VARCHAR(50)</span></div>
        <div class="row-item"><span class="col-name">overall_score</span><span class="col-type">FLOAT</span></div>
        <div class="row-item"><span class="col-name">status</span><span class="col-type">VARCHAR(30)</span></div>
      </div>
    </div>

    <!-- questions -->
    <div class="table-card">
      <div class="table-header hdr-questions"><span>TABLE: questions (1,816 items)</span><span>PK: id</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name">question_text</span><span class="col-type">TEXT</span></div>
        <div class="row-item"><span class="col-name">category</span><span class="col-type">VARCHAR(50) [7 Tracks]</span></div>
        <div class="row-item"><span class="col-name">difficulty</span><span class="col-type">VARCHAR(30)</span></div>
        <div class="row-item"><span class="col-name">expected_answer</span><span class="col-type">TEXT (Server-Gated)</span></div>
        <div class="row-item"><span class="col-name">is_active</span><span class="col-type">BOOLEAN (Default 1)</span></div>
      </div>
    </div>

    <!-- feedback -->
    <div class="table-card">
      <div class="table-header hdr-feedback"><span>TABLE: feedback</span><span>FK -> interviews.id</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name fk">🔗 interview_id</span><span class="col-type">INT (FK -> interviews.id)</span></div>
        <div class="row-item"><span class="col-name">overall_score</span><span class="col-type">FLOAT</span></div>
        <div class="row-item"><span class="col-name">strengths</span><span class="col-type">TEXT (JSON Array)</span></div>
        <div class="row-item"><span class="col-name">weaknesses</span><span class="col-type">TEXT (JSON Array)</span></div>
        <div class="row-item"><span class="col-name">recommendations</span><span class="col-type">TEXT</span></div>
      </div>
    </div>

    <!-- user_answers -->
    <div class="table-card">
      <div class="table-header hdr-answers"><span>TABLE: user_answers</span><span>FKs -> interviews, questions</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name fk">🔗 interview_id</span><span class="col-type">INT (FK -> interviews.id)</span></div>
        <div class="row-item"><span class="col-name fk">🔗 question_id</span><span class="col-type">INT (FK -> questions.id)</span></div>
        <div class="row-item"><span class="col-name">candidate_text</span><span class="col-type">TEXT (ASR Transcript)</span></div>
        <div class="row-item"><span class="col-name">technical_score</span><span class="col-type">FLOAT (0–100)</span></div>
        <div class="row-item"><span class="col-name">wpm_pacing</span><span class="col-type">FLOAT</span></div>
      </div>
    </div>

    <!-- system_audit_logs -->
    <div class="table-card">
      <div class="table-header hdr-logs"><span>TABLE: system_audit_logs</span><span>FK -> users.id</span></div>
      <div class="table-rows">
        <div class="row-item"><span class="col-name pk">🔑 id</span><span class="col-type">INT AUTO_INCREMENT (PK)</span></div>
        <div class="row-item"><span class="col-name fk">🔗 user_id</span><span class="col-type">INT (FK -> users.id)</span></div>
        <div class="row-item"><span class="col-name">event_type</span><span class="col-type">VARCHAR(50)</span></div>
        <div class="row-item"><span class="col-name">endpoint</span><span class="col-type">VARCHAR(100)</span></div>
        <div class="row-item"><span class="col-name">status_code</span><span class="col-type">INT</span></div>
        <div class="row-item"><span class="col-name">created_at</span><span class="col-type">DATETIME</span></div>
      </div>
    </div>
  </div>
</body>
</html>
"""

# ==============================================================================
# 7. SEQUENCE DIAGRAM
# ==============================================================================
html_sequence = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 25px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  .header-box { text-align: center; margin-bottom: 20px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 6px; }
  h1 { font-size: 24px; font-weight: 800; color: #ffffff; }
  .subtitle { font-size: 12.5px; color: #94a3b8; margin-top: 3px; }

  .seq-container { width: 1480px; background: #1c2541; border: 1px solid #3a506b; border-radius: 12px; padding: 20px 25px; box-shadow: 0 10px 25px rgba(0,0,0,0.3); }
  .lifeline-headers { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin-bottom: 16px; }
  .actor-pill { background: #0f172a; border: 1px solid #38bdf8; border-radius: 8px; padding: 8px; text-align: center; font-size: 12.5px; font-weight: 700; color: #38bdf8; }

  .msg-list { display: flex; flex-direction: column; gap: 8px; font-size: 11.5px; }
  .msg-row { display: flex; align-items: center; padding: 6px 14px; background: rgba(11, 19, 43, 0.6); border-radius: 6px; border-left: 4px solid #0284c7; }
  .msg-num { width: 24px; font-weight: 800; color: #38bdf8; }
  .msg-actor { width: 340px; font-weight: 600; color: #94a3b8; display: flex; align-items: center; gap: 8px; }
  .msg-actor span { color: #f8fafc; font-weight: 700; }
  .msg-text { flex: 1; color: #e2e8f0; }
  .msg-ret { border-left-color: #10b981; }
  .msg-ret .msg-num { color: #34d399; }
</style>
</head>
<body>
  <div class="header-box">
    <div class="badge-top">Dynamic Interaction Sequence</div>
    <h1>UML SEQUENCE DIAGRAM: INTERVIEW SESSION LIFECYCLE</h1>
    <div class="subtitle">Synchronous & Asynchronous Message Exchange Across Candidate, Frontend, Gateway, Whisper, ML & MySQL 8.0</div>
  </div>

  <div class="seq-container">
    <div class="lifeline-headers">
      <div class="actor-pill">Candidate</div>
      <div class="actor-pill" style="border-color: #0284c7; color: #38bdf8;">Frontend UI</div>
      <div class="actor-pill" style="border-color: #4f46e5; color: #818cf8;">FastAPI Gateway</div>
      <div class="actor-pill" style="border-color: #d97706; color: #fbbf24;">Faster-Whisper</div>
      <div class="actor-pill" style="border-color: #0d9488; color: #2dd4bf;">ML Scoring Engine</div>
      <div class="actor-pill" style="border-color: #7c3aed; color: #a78bfa;">MySQL 8.0 DB</div>
    </div>

    <div class="msg-list">
      <div class="msg-row"><div class="msg-num">1</div><div class="msg-actor"><span>Candidate</span> ➔ <span>Frontend UI</span></div><div class="msg-text">Selects job track, seniority level, and clicks 'Start Interview'</div></div>
      <div class="msg-row"><div class="msg-num">2</div><div class="msg-actor"><span>Frontend UI</span> ➔ <span>FastAPI Gateway</span></div><div class="msg-text">POST /api/interview/start (track="Software Engineer", experience="Mid")</div></div>
      <div class="msg-row"><div class="msg-num">3</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>MySQL 8.0 DB</span></div><div class="msg-text">SELECT * FROM questions WHERE category = :track AND is_active = 1 ORDER BY RAND() LIMIT 5</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">4</div><div class="msg-actor"><span>MySQL 8.0 DB</span> ➔ <span>FastAPI Gateway</span></div><div class="msg-text">Returns curated technical questions matching candidate track</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">5</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>Frontend UI</span></div><div class="msg-text">HTTP 200 OK: session_id, first question text (expected answer filtered for security)</div></div>
      <div class="msg-row"><div class="msg-num">6</div><div class="msg-actor"><span>Frontend UI</span> ➔ <span>Candidate</span></div><div class="msg-text">Renders question on screen, prompts microphone recording & starts MediaPipe tracking</div></div>
      <div class="msg-row"><div class="msg-num">7</div><div class="msg-actor"><span>Candidate</span> ➔ <span>Frontend UI</span></div><div class="msg-text">Records voice response; clicks 'Submit Answer'</div></div>
      <div class="msg-row"><div class="msg-num">8</div><div class="msg-actor"><span>Frontend UI</span> ➔ <span>FastAPI Gateway</span></div><div class="msg-text">POST /api/interview/submit-answer (multipart audio WAV blob + gaze telemetry)</div></div>
      <div class="msg-row"><div class="msg-num">9</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>Faster-Whisper</span></div><div class="msg-text">Dispatches temp audio blob to Int8 CTranslate2 speech recognition service</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">10</div><div class="msg-actor"><span>Faster-Whisper</span> ➔ <span>FastAPI Gateway</span></div><div class="msg-text">Returns clean text transcript, word timestamps, and speaking rate (WPM)</div></div>
      <div class="msg-row"><div class="msg-num">11</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>ML Scoring Engine</span></div><div class="msg-text">Dispatches transcript -> MiniLM embedding, feature vector extraction, and 350-Tree RF</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">12</div><div class="msg-actor"><span>ML Scoring Engine</span> ➔ <span>FastAPI Gateway</span></div><div class="msg-text">Returns technical score (0–100), concept coverage %, and diagnostic advice</div></div>
      <div class="msg-row"><div class="msg-num">13</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>MySQL 8.0 DB</span></div><div class="msg-text">INSERT INTO user_answers (interview_id, question_id, score, transcript, gaze_pct)</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">14</div><div class="msg-actor"><span>FastAPI Gateway</span> ➔ <span>Frontend UI</span></div><div class="msg-text">HTTP 200 OK: question score badge, immediate feedback card & next question payload</div></div>
      <div class="msg-row msg-ret"><div class="msg-num">15</div><div class="msg-actor"><span>Frontend UI</span> ➔ <span>Candidate</span></div><div class="msg-text">Displays score badge, strengths/improvements card, and advances to next interview query</div></div>
    </div>
  </div>
</body>
</html>
"""

if __name__ == "__main__":
    print("Generating all modern web-rendered diagrams (300 DPI 4K)...")
    render_html_to_png(html_workflow, os.path.join(OUTPUT_DIR, "02_interview_workflow.png"), 1560, 840)
    render_html_to_png(html_ml_pipeline, os.path.join(OUTPUT_DIR, "03_ml_training_pipeline.png"), 1560, 840)
    render_html_to_png(html_prediction, os.path.join(OUTPUT_DIR, "04_ml_prediction_workflow.png"), 1560, 840)
    render_html_to_png(html_use_case, os.path.join(OUTPUT_DIR, "05_use_case_diagram.png"), 1560, 840)
    render_html_to_png(html_database, os.path.join(OUTPUT_DIR, "06_database_er_diagram.png"), 1560, 840)
    render_html_to_png(html_sequence, os.path.join(OUTPUT_DIR, "07_sequence_diagram.png"), 1560, 840)
    print("All modern diagrams successfully generated!")
