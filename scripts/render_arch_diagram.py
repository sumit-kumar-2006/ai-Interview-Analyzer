import os
import subprocess

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT_DIR = os.path.abspath("docs/diagrams")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def render_html_to_png(html_content, output_png, width=1600, height=900):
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
    return res.returncode == 0 and os.path.exists(output_png)

# ==============================================================================
# 1. SYSTEM ARCHITECTURE HTML TEMPLATE
# ==============================================================================
html_arch = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b132b; color: #f8fafc; padding: 30px; display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 100vh; }
  
  .header-box { text-align: center; margin-bottom: 25px; }
  .badge-top { display: inline-block; background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); padding: 4px 14px; border-radius: 20px; font-size: 12px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; margin-bottom: 8px; }
  h1 { font-size: 26px; font-weight: 800; color: #ffffff; letter-spacing: -0.5px; }
  .subtitle { font-size: 13px; color: #94a3b8; margin-top: 4px; }

  .container { width: 1500px; display: flex; flex-direction: column; gap: 20px; }
  
  /* Tier Cards */
  .tier-card { background: #1c2541; border: 1px solid #3a506b; border-radius: 14px; padding: 18px 24px; box-shadow: 0 10px 25px rgba(0,0,0,0.3); position: relative; }
  .tier-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; border-bottom: 1px solid rgba(255,255,255,0.08); padding-bottom: 10px; }
  .tier-title { font-size: 15px; font-weight: 700; display: flex; align-items: center; gap: 10px; }
  .tier-tag { font-size: 11px; padding: 3px 10px; border-radius: 6px; font-weight: 600; text-transform: uppercase; }

  .grid-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
  .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }

  .sub-box { background: rgba(11, 19, 43, 0.6); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 10px; padding: 14px; transition: all 0.2s; }
  .sub-box-title { font-size: 13px; font-weight: 700; color: #38bdf8; margin-bottom: 6px; display: flex; align-items: center; gap: 6px; }
  .sub-box-desc { font-size: 11px; color: #cbd5e1; line-height: 1.5; }
  .bullet-list { list-style: none; margin-top: 6px; }
  .bullet-list li { font-size: 11px; color: #94a3b8; margin-bottom: 4px; display: flex; align-items: center; gap: 6px; }
  .bullet-list li::before { content: "•"; color: #38bdf8; font-weight: bold; }

  /* Connecting arrow indicator */
  .flow-arrow { text-align: center; color: #38bdf8; font-size: 12px; font-weight: 700; margin: -6px 0; display: flex; align-items: center; justify-content: center; gap: 8px; text-transform: uppercase; letter-spacing: 0.5px; }
  .flow-arrow::before, .flow-arrow::after { content: ""; height: 1px; width: 80px; background: #38bdf8; opacity: 0.5; }

  /* Custom Tier Color Styles */
  .tier-client { border-color: #0284c7; }
  .tier-client .tier-title { color: #38bdf8; }
  .tier-client .tier-tag { background: rgba(56, 189, 248, 0.2); color: #38bdf8; }

  .tier-gateway { border-color: #4f46e5; }
  .tier-gateway .tier-title { color: #818cf8; }
  .tier-gateway .tier-tag { background: rgba(99, 102, 241, 0.2); color: #818cf8; }

  .tier-engine-ml { border-color: #0d9488; }
  .tier-engine-ml .sub-box-title { color: #2dd4bf; }
  .tier-engine-av { border-color: #d97706; }
  .tier-engine-av .sub-box-title { color: #fbbf24; }
  .tier-engine-db { border-color: #7c3aed; }
  .tier-engine-db .sub-box-title { color: #a78bfa; }
</style>
</head>
<body>

  <div class="header-box">
    <div class="badge-top">Enterprise Architecture Schematic</div>
    <h1>AI INTERVIEW ANALYZER — MULTIMODAL SYSTEM ARCHITECTURE</h1>
    <div class="subtitle">Decoupled Three-Tier Topology: Web Client SPA, FastAPI Orchestration Gateway, and Multimodal Processing Engines</div>
  </div>

  <div class="container">
    
    <!-- TIER 1: CLIENT -->
    <div class="tier-card tier-client">
      <div class="tier-header">
        <div class="tier-title"><span>💻</span> PRESENTATION LAYER — CLIENT SPA (SINGLE PAGE APPLICATION)</div>
        <div class="tier-tag">Client-Side Runtime</div>
      </div>
      <div class="grid-4">
        <div class="sub-box">
          <div class="sub-box-title">Modern Responsive UI</div>
          <div class="sub-box-desc">HTML5, CSS3, Glassmorphism design system. Seamless adaptive layouts for mobile, tablet, and desktop (320px–1920px).</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">Modular Controller Logic</div>
          <div class="sub-box-desc">Vanilla ES6+ JavaScript modules managing session state, timer, pre-flight device checks, and seamless API calls.</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">MediaStream Capture Engine</div>
          <div class="sub-box-desc">WebRTC audio streaming capturing candidate voice blobs (WAV/WebM) and live webcam video frames.</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">Interactive Telemetry Dashboards</div>
          <div class="sub-box-desc">Chart.js visualizations rendering speaking pacing meters, gaze attention dials, and instant PDF evaluation report export.</div>
        </div>
      </div>
    </div>

    <!-- Arrow 1 -> 2 -->
    <div class="flow-arrow">▼ RESTful APIs • Multipart Audio Streams • JWT Bearer Auth ▼</div>

    <!-- TIER 2: GATEWAY -->
    <div class="tier-card tier-gateway">
      <div class="tier-header">
        <div class="tier-title"><span>⚡</span> APPLICATION GATEWAY LAYER — FASTAPI BACKEND (PYTHON 3.11)</div>
        <div class="tier-tag">Asynchronous Gateway</div>
      </div>
      <div class="grid-4">
        <div class="sub-box">
          <div class="sub-box-title">Auth & Security Router</div>
          <div class="sub-box-desc">OAuth2 Password Bearer authentication, Argon2 password hashing, and role-based access control (Candidate / Admin).</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">Interview Orchestrator</div>
          <div class="sub-box-desc">Session state machine managing candidate progress, audio validation, prompt routing, and final report compilation.</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">Curated Question Engine</div>
          <div class="sub-box-desc">Manages 1,816 curated questions across 7 career tracks, difficulty calibration, and instant status quarantine switches.</div>
        </div>
        <div class="sub-box">
          <div class="sub-box-title">Enterprise Governance API</div>
          <div class="sub-box-desc">Executive KPIs, candidate dossier inspection, audit logging, system health telemetry, and server-gated demo switch.</div>
        </div>
      </div>
    </div>

    <!-- Arrow 2 -> 3 -->
    <div class="flow-arrow">▼ Microservice Invocation • Threadpool Execution • Relational Persistence ▼</div>

    <!-- TIER 3: ENGINES -->
    <div class="grid-3">
      
      <!-- ML Text Engine -->
      <div class="tier-card tier-engine-ml">
        <div class="tier-header">
          <div class="tier-title" style="color: #2dd4bf;"><span>🧠</span> ML NLP SCORING ENGINE</div>
          <div class="tier-tag" style="background: rgba(45, 212, 191, 0.2); color: #2dd4bf;">Scoring Subsystem</div>
        </div>
        <ul class="bullet-list">
          <li><strong>SentenceTransformer (all-MiniLM-L6-v2):</strong> 384-dimensional dense semantic vector embeddings.</li>
          <li><strong>Cosine Similarity Calculation:</strong> Exact mathematical distance metric.</li>
          <li><strong>Random Forest Regressor:</strong> 350 decision trees, max depth 10, predicting continuous score (0–100).</li>
          <li><strong>Empirical Benchmark:</strong> MAE = 0.4798, RMSE = 0.6596, R² = 0.9985.</li>
          <li><strong>Zero-Floor Heuristics:</strong> Rejects evasions, &lt;3 words, and off-topic gibberish.</li>
        </ul>
      </div>

      <!-- Audio / Vision Engine -->
      <div class="tier-card tier-engine-av">
        <div class="tier-header">
          <div class="tier-title" style="color: #fbbf24;"><span>🎙️</span> AUDIO & VISION PIPELINE</div>
          <div class="tier-tag" style="background: rgba(251, 191, 36, 0.2); color: #fbbf24;">Multimodal Subsystem</div>
        </div>
        <ul class="bullet-list">
          <li><strong>Faster-Whisper STT:</strong> Int8 CTranslate2 model performing low-latency local speech-to-text transcription.</li>
          <li><strong>Speech Cadence Pacing:</strong> Word timestamps tracking conversational reference rate (110–160 WPM).</li>
          <li><strong>Speech Filler Counter:</strong> Detects hesitation tokens ("um", "uh", "like").</li>
          <li><strong>MediaPipe FaceMesh:</strong> 478 3D landmarks via WebGL.</li>
          <li><strong>Visual Engagement Metric:</strong> Real-time eye gaze attention score.</li>
        </ul>
      </div>

      <!-- Relational DB Engine -->
      <div class="tier-card tier-engine-db">
        <div class="tier-header">
          <div class="tier-title" style="color: #a78bfa;"><span>🗄️</span> RELATIONAL DATABASE</div>
          <div class="tier-tag" style="background: rgba(167, 139, 250, 0.2); color: #a78bfa;">MySQL 8.0 (Port 3307)</div>
        </div>
        <ul class="bullet-list">
          <li><strong>Relational MySQL 8.0:</strong> High-throughput ACID storage on port 3307.</li>
          <li><strong>SQLAlchemy 2.0 ORM:</strong> Connection pool (size: 10, max overflow: 20).</li>
          <li><strong>1,816 Curated Questions:</strong> Categorized across 7 technical tracks.</li>
          <li><strong>Candidate Profiles:</strong> Educational background, resumes, skills.</li>
          <li><strong>Session Dossiers:</strong> User answers, audio transcripts, audit logs.</li>
        </ul>
      </div>

    </div>

  </div>

</body>
</html>
"""

out_arch = os.path.join(OUTPUT_DIR, "01_system_architecture.png")
success = render_html_to_png(html_arch, out_arch, width=1560, height=840)
print(f"Generated 01_system_architecture.png: {success} ({os.path.getsize(out_arch)} bytes)")
