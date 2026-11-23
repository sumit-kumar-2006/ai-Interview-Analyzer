import os

path = "d:/AI-Interview-Analyzer/frontend/style.css"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Find the start of #view-practice
start_str = "#view-practice {\n  display: none !important;\n}"
if start_str not in content:
    start_str = "#view-practice {"

start_pos = content.find(start_str)
end_str = "/* --------------------------------------------------------------------------\n   12. POST-INTERVIEW COMPREHENSIVE REPORT STYLES"
end_pos = content.find(end_str)

print(f"Start pos: {start_pos}, End pos: {end_pos}")

new_css = """/* ==========================================================================
   11. LIVE INTERVIEW WORKSPACE (FOCUS MODE - 2026 LIGHT SAAS REDESIGN)
   ========================================================================== */

/* Focus Mode: Suppress Global App Navbar & Footer during Live Interview */
body.in-interview #main-navbar,
body.in-interview header.navbar,
body.in-interview #global-app-footer,
body.in-interview footer.app-footer,
body:has(#view-practice.active) #main-navbar,
body:has(#view-practice.active) header.navbar,
body:has(#view-practice.active) #global-app-footer,
body:has(#view-practice.active) footer.app-footer {
  display: none !important;
}

body.in-interview {
  overflow-x: hidden !important;
  background: var(--bg) !important;
}

#view-practice {
  display: none !important;
}

#view-practice.active {
  display: block !important;
  position: relative;
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
  background: var(--bg);
  color: var(--text);
  box-sizing: border-box;
  padding-bottom: calc(68px + 32px); /* Space for fixed bottom bar */
  overflow-x: hidden;
}

/* Ambient Soft Lighting Accents (Continuous Body Background) */
.interview-ambient-glow {
  position: fixed;
  border-radius: 50%;
  pointer-events: none;
  filter: blur(90px);
  z-index: 0;
  opacity: 0.45;
}

.glow-top-left {
  top: -60px;
  left: -80px;
  width: 520px;
  height: 520px;
  background: radial-gradient(circle, color-mix(in srgb, var(--primary) 14%, transparent) 0%, color-mix(in srgb, var(--sky) 8%, transparent) 50%, transparent 80%);
}

.glow-bottom-right {
  bottom: -40px;
  right: -80px;
  width: 540px;
  height: 540px;
  background: radial-gradient(circle, color-mix(in srgb, var(--sky) 14%, transparent) 0%, color-mix(in srgb, var(--primary) 8%, transparent) 50%, transparent 80%);
}

/* Unified 1200-1280px Container */
.interview-workspace-wrapper {
  position: relative;
  z-index: 2;
  max-width: 1260px;
  width: 100%;
  margin-inline: auto;
  box-sizing: border-box;
  padding: 16px 24px 28px;
  display: flex;
  flex-direction: column;
}

/* 1. TOP BAR (STICKY 60PX PILL/CARD WITH BLUR) */
.interview-progress-header {
  position: sticky;
  top: 12px;
  z-index: 50;
  height: 60px;
  min-height: 60px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border: 1px solid var(--border);
  border-radius: 999px;
  box-shadow: 0 4px 18px rgba(30, 20, 90, 0.05);
  box-sizing: border-box;
  transition: all 0.2s ease;
}

.iph-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.btn-ghost-exit {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: transparent;
  border: 1px solid transparent;
  color: var(--muted);
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  padding: 6px 14px;
  border-radius: 999px;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-ghost-exit:hover {
  background: var(--surface-2);
  color: var(--text);
  border-color: var(--border);
}

.iph-divider-dot {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--border);
}

.iph-quiet-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
  white-space: nowrap;
}

.iph-center {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  flex-grow: 1;
  max-width: 480px;
  padding: 0 16px;
}

.iph-progress-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  white-space: nowrap;
}

.iph-counter-text {
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.01em;
}

.iph-track-chip-sm {
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
}

/* 5-Segment Progress Bar */
.topbar-segment-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 100%;
  max-width: 320px;
}

.segment-pill {
  flex: 1;
  height: 4px;
  border-radius: 999px;
  background: var(--border);
  transition: background-color 0.3s ease;
}

.segment-pill.done {
  background: var(--primary);
}

.segment-pill.active {
  background: var(--primary);
  opacity: 0.9;
  animation: segmentPulse 2s ease-in-out infinite;
}

@keyframes segmentPulse {
  0%, 100% { opacity: 0.55; }
  50% { opacity: 1; }
}

.iph-right {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

/* Status Pill */
.iph-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: -0.01em;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
  white-space: nowrap;
  transition: all 0.2s ease;
}

.status-dot-pulse {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--muted);
}

.iph-status-pill.status-ready {
  background: color-mix(in srgb, var(--primary) 8%, var(--surface));
  border-color: color-mix(in srgb, var(--primary) 22%, transparent);
  color: var(--primary);
}
.iph-status-pill.status-ready .status-dot-pulse {
  background: var(--primary);
}

.iph-status-pill.status-recording {
  background: color-mix(in srgb, var(--danger) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--danger) 28%, transparent);
  color: var(--danger);
}
.iph-status-pill.status-recording .status-dot-pulse {
  background: var(--danger);
  animation: pulseRecordingDot 1.4s ease-in-out infinite;
}

.iph-status-pill.status-processing {
  background: color-mix(in srgb, var(--sky) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--sky) 28%, transparent);
  color: var(--sky);
}
.iph-status-pill.status-processing .status-dot-pulse {
  background: var(--sky);
}

.iph-status-pill.status-evaluated {
  background: color-mix(in srgb, var(--success) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--success) 28%, transparent);
  color: var(--success);
}
.iph-status-pill.status-evaluated .status-dot-pulse {
  background: var(--success);
}

@keyframes pulseRecordingDot {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.35); opacity: 0.6; }
}

/* Labeled Session Timer */
.iph-timer-chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
}

.iph-timer-label {
  color: var(--muted);
}

.iph-timer-val {
  font-family: var(--font-body);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}

/* Theme Toggle Button in Topbar */
.btn-theme-toggle-topbar {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text);
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-theme-toggle-topbar:hover {
  background: var(--surface);
  transform: translateY(-1px);
}

/* 2. DISMISSIBLE HEADPHONES BANNER */
.interview-headphones-tip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 18px;
  margin-top: 12px;
  border-radius: 16px;
  background: color-mix(in srgb, var(--primary) 7%, var(--surface));
  border: 1px solid color-mix(in srgb, var(--primary) 18%, transparent);
  color: var(--text);
  font-size: 13px;
  box-sizing: border-box;
  animation: fadeInDown 0.25s ease-out;
}

.iht-content {
  display: flex;
  align-items: center;
  gap: 10px;
}

.iht-icon {
  color: var(--primary);
  flex-shrink: 0;
}

.btn-dismiss-iht {
  background: transparent;
  border: none;
  color: var(--muted);
  cursor: pointer;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: color 0.15s ease;
}

.btn-dismiss-iht:hover {
  color: var(--text);
}

/* 3. MAIN TWO-COLUMN STAGE (12-COLUMN GRID) */
.interview-main-stage {
  display: grid;
  grid-template-columns: 7fr 5fr;
  gap: 24px;
  align-items: stretch;
  margin-top: 18px;
  width: 100%;
}

.interview-qa-col {
  display: flex;
  flex-direction: column;
  gap: 18px;
  min-width: 0;
}

/* QUESTION CARD (STATE A) */
.question-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 4px 18px rgba(30, 20, 90, 0.04);
  display: flex;
  flex-direction: column;
  gap: 16px;
  box-sizing: border-box;
}

.question-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.interviewer-tag {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.interviewer-avatar-circle {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary) 0%, var(--sky) 100%);
  color: #FFFFFF;
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px color-mix(in srgb, var(--primary) 30%, transparent);
}

.interviewer-label {
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}

.qh-meta-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.q-quiet-chip {
  font-size: 13px;
  font-weight: 500;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
}

.chip-diff {
  color: var(--primary);
  background: color-mix(in srgb, var(--primary) 8%, var(--surface));
  border-color: color-mix(in srgb, var(--primary) 20%, transparent);
}

.question-body-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.question-title-text {
  font-family: var(--font-heading);
  font-size: clamp(22px, 2.6vw, 30px);
  font-weight: 700;
  line-height: 1.35;
  color: var(--text);
  margin: 0;
  letter-spacing: -0.015em;
}

.question-subhint {
  font-size: 15px;
  line-height: 1.5;
  color: var(--muted);
  margin: 0;
}

/* 4. LIVE TRANSCRIPT CARD (STATE A) */
.live-transcript-panel {
  flex: 1 1 auto;
  min-height: 220px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 20px;
  box-shadow: 0 4px 18px rgba(30, 20, 90, 0.04);
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-sizing: border-box;
}

.ltp-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.ltp-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.ltp-icon-tile {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: color-mix(in srgb, var(--primary) 10%, var(--surface));
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
}

.ltp-title {
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}

/* Live Status Chip with 5-Bar Waveform */
.ltp-status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--muted);
  transition: all 0.2s ease;
}

.ltp-status-pill.status-waiting {
  background: var(--surface-2);
  color: var(--muted);
}

.ltp-status-pill.status-listening {
  background: color-mix(in srgb, var(--success) 12%, var(--surface));
  border-color: color-mix(in srgb, var(--success) 30%, transparent);
  color: var(--success);
}

.ltp-status-pill.status-transcribing {
  background: color-mix(in srgb, var(--primary) 12%, var(--surface));
  border-color: color-mix(in srgb, var(--primary) 30%, transparent);
  color: var(--primary);
}

.ltp-status-pill.status-done {
  background: color-mix(in srgb, var(--success) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--success) 25%, transparent);
  color: var(--success);
}

/* Animated 5-Bar Waveform */
.ltp-status-indicator {
  display: inline-flex;
  align-items: center;
  gap: 2px;
  height: 14px;
}

.waveform-bar {
  width: 2.5px;
  height: 6px;
  border-radius: 999px;
  background: currentColor;
  transition: height 0.15s ease;
}

.status-listening .waveform-bar {
  animation: waveformBounce 1s ease-in-out infinite alternate;
}

.status-listening .waveform-bar.bar-1 { animation-delay: 0.0s; height: 10px; }
.status-listening .waveform-bar.bar-2 { animation-delay: 0.15s; height: 14px; }
.status-listening .waveform-bar.bar-3 { animation-delay: 0.3s; height: 8px; }
.status-listening .waveform-bar.bar-4 { animation-delay: 0.45s; height: 12px; }
.status-listening .waveform-bar.bar-5 { animation-delay: 0.6s; height: 9px; }

@keyframes waveformBounce {
  0% { transform: scaleY(0.4); }
  100% { transform: scaleY(1.2); }
}

@media (prefers-reduced-motion: reduce) {
  .status-listening .waveform-bar {
    animation: none;
  }
}

.ltp-body-row {
  flex: 1 1 auto;
  display: flex;
  flex-direction: column;
}

.ltp-scroll-box {
  flex: 1 1 auto;
  min-height: 140px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.ltp-scroll-box:focus-within {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary) 15%, transparent);
}

.live-answer-textarea {
  width: 100%;
  height: 100%;
  flex: 1 1 auto;
  min-height: 120px;
  background: transparent;
  border: none;
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.65;
  color: var(--text);
  resize: none;
  outline: none;
  box-sizing: border-box;
}

.live-answer-textarea::placeholder {
  color: var(--muted);
  opacity: 0.8;
}

.ltp-footer-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: var(--muted);
  padding: 2px 4px 0;
}

/* 5. CAMERA PANEL (RIGHT 5 COLS - STICKY) */
.interview-cam-col {
  min-width: 0;
}

.webcam-monitor-card {
  position: sticky;
  top: calc(60px + 24px);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 4px 18px rgba(30, 20, 90, 0.04);
  box-sizing: border-box;
  transition: border-color 0.25s ease, box-shadow 0.25s ease;
}

/* Subtle glow ONLY while recording */
.webcam-monitor-card.is-recording {
  border-color: var(--danger);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--danger) 25%, transparent), 0 10px 30px rgba(217, 63, 63, 0.12);
}

/* Header bar using Theme Tokens (NOT black) */
.webcam-card-topbar {
  background: var(--surface-2);
  border-bottom: 1px solid var(--border);
  padding: 10px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-sizing: border-box;
}

.cam-badge-live {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
}

.cam-dot-red {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--danger);
  animation: pulseRecordingDot 1.4s infinite;
}

.cam-switch-label {
  display: inline-flex;
  align-items: center;
  color: var(--muted);
  margin-right: 6px;
  cursor: pointer;
}

.cam-select-input-sm {
  height: 36px;
  max-width: 220px;
  padding: 0 10px;
  font-family: var(--font-body);
  font-size: 13px;
  color: var(--text);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 999px;
  outline: none;
  text-overflow: ellipsis;
  white-space: nowrap;
  overflow: hidden;
  cursor: pointer;
}

.camera-viewport-container {
  position: relative;
  width: 100%;
  aspect-ratio: 4/3; /* 4:3 in State A */
  background: #000000;
  overflow: hidden;
  transition: aspect-ratio 0.3s ease;
}

/* State B: Compact 16:9 camera */
#view-practice:has(#question-result-card:not(.hidden)) .camera-viewport-container {
  aspect-ratio: 16/9;
}

/* Mirror ONLY video stream */
.camera-stream-video {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center 30%;
  transform: scaleX(-1);
  display: block;
}

/* Canvas overlay NOT mirrored via CSS to keep text legible */
.face-overlay-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
  display: block;
}

/* Alert Banner */
.face-detection-alert-banner {
  position: absolute;
  top: 14px;
  left: 50%;
  transform: translateX(-50%);
  background: color-mix(in srgb, var(--danger) 92%, #000000);
  color: #FFFFFF;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 7px;
  z-index: 10;
  white-space: nowrap;
  box-shadow: 0 4px 14px rgba(217, 63, 63, 0.4);
}

/* Bottom Status Pill Group (Anchored Bottom-Left, Inset 16px) */
.camera-status-pill-group {
  position: absolute;
  bottom: 16px;
  left: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  max-width: calc(100% - 32px);
  z-index: 5;
  pointer-events: none;
}

.hud-pill {
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 5px 12px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.hud-pill.warn {
  background: color-mix(in srgb, var(--warning) 90%, #000000);
  border-color: var(--warning);
  color: #FFFFFF;
}

.hud-dot-green {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--success);
}

.hud-pill.warn .hud-dot-green {
  background: var(--warning);
}

/* Camera Off Placeholder */
.camera-off-placeholder {
  position: absolute;
  inset: 0;
  background: var(--surface-2);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  color: var(--muted);
  z-index: 6;
}

.cam-off-icon-circle {
  width: 54px;
  height: 54px;
  border-radius: 50%;
  background: var(--surface);
  border: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--muted);
}

.cam-off-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}

/* 6. EVALUATION REPORT CARD (STATE B) */
.question-complete-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 4px 18px rgba(30, 20, 90, 0.04);
  display: flex;
  flex-direction: column;
  gap: 24px;
  box-sizing: border-box;
}

.qrc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.qrc-title {
  font-family: var(--font-heading);
  font-size: 24px;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}

.qrc-subtitle {
  font-size: 14px;
  color: var(--muted);
  margin-top: 2px;
  display: block;
}

/* Score Ring with SVG */
.qrc-score-ring-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.score-ring-wrapper {
  position: relative;
  width: 76px;
  height: 76px;
}

.score-ring-svg {
  transform: rotate(-90deg);
}

.score-ring-bg {
  fill: none;
  stroke: var(--surface-2);
  stroke-width: 6;
}

.score-ring-progress {
  fill: none;
  stroke: var(--primary);
  stroke-width: 6;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.8s ease, stroke 0.3s ease;
}

.score-ring-content {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.score-ring-num {
  font-family: var(--font-heading);
  font-size: 26px;
  font-weight: 700;
  color: var(--text);
}

.score-band-label {
  font-size: 12px;
  font-weight: 600;
  padding: 2px 10px;
  border-radius: 999px;
  white-space: nowrap;
}

.band-danger {
  background: color-mix(in srgb, var(--danger) 10%, var(--surface));
  color: var(--danger);
  border: 1px solid color-mix(in srgb, var(--danger) 25%, transparent);
}
.band-warning {
  background: color-mix(in srgb, var(--warning) 10%, var(--surface));
  color: var(--warning);
  border: 1px solid color-mix(in srgb, var(--warning) 25%, transparent);
}
.band-success {
  background: color-mix(in srgb, var(--success) 10%, var(--surface));
  color: var(--success);
  border: 1px solid color-mix(in srgb, var(--success) 25%, transparent);
}

/* Low-Audio / Hallucination Notice Callout (Section 8d) */
.qrc-hallucination-callout {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 18px;
  border-radius: 16px;
  background: color-mix(in srgb, var(--warning) 10%, var(--surface));
  border: 1px solid var(--warning);
  color: var(--text);
  font-size: 14px;
  line-height: 1.5;
}

.qrc-hallucination-callout svg {
  color: var(--warning);
  flex-shrink: 0;
  margin-top: 1px;
}

.qrc-body {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.qrc-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
  border-top: 1px solid var(--border);
  padding-top: 20px;
}

.qrc-section:first-of-type {
  border-top: none;
  padding-top: 0;
}

.qrc-sec-title {
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 600;
  color: var(--muted);
  text-transform: none; /* Sentence case strictly */
}

/* Question Context Blockquote */
.qrc-question-context blockquote {
  background: var(--surface-2);
  border-left: 3px solid var(--primary);
  border-radius: 0 12px 12px 0;
  padding: 12px 16px;
  margin: 0;
  font-size: 15px;
  font-weight: 500;
  line-height: 1.5;
  color: var(--text);
}

/* Submitted Answer with 4-Line Clamp */
.qrc-transcript-container {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 14px 18px;
}

.qrc-transcript-text {
  font-family: var(--font-body);
  font-size: 15px;
  line-height: 1.6;
  color: var(--text);
  margin: 0;
}

.qrc-transcript-text.clamped {
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.btn-toggle-clamp {
  background: transparent;
  border: none;
  color: var(--primary);
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  padding: 6px 0 0 0;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

/* Concept Cards */
.qrc-concepts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.concept-group-col {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.concept-col-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
}

.concept-group-col.covered .concept-col-header {
  color: var(--success);
}

.concept-group-col.missing .concept-col-header {
  color: var(--warning);
}

.concept-chips-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.concept-chip {
  font-size: 13px;
  font-weight: 500;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text);
}

.concept-chip.covered {
  background: color-mix(in srgb, var(--success) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--success) 25%, transparent);
  color: var(--success);
}

.concept-chip.missing {
  background: color-mix(in srgb, var(--warning) 10%, var(--surface));
  border-color: color-mix(in srgb, var(--warning) 25%, transparent);
  color: var(--warning);
}

/* Shortcomings Card (Replaces Misconceptions) */
.shortcomings-card {
  background: color-mix(in srgb, var(--danger) 6%, var(--surface));
  border: 1px solid color-mix(in srgb, var(--danger) 20%, transparent);
  border-radius: 16px;
  padding: 16px;
  margin-top: 10px;
}

.shortcomings-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: var(--danger);
  margin-bottom: 8px;
}

.shortcomings-body {
  font-size: 14px;
  line-height: 1.5;
  color: var(--text);
}

.tech-details-disclosure {
  margin-top: 10px;
  font-size: 13px;
}

.tech-details-disclosure summary {
  cursor: pointer;
  color: var(--muted);
  font-weight: 500;
}

.tech-details-content {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

/* Explanation Text (Max 75ch) */
.qrc-explanation-text {
  font-size: 15px;
  line-height: 1.65;
  color: var(--text);
  max-width: 75ch;
  margin: 0;
}

/* Feedback Columns Grid (What worked / What to improve) */
.feedback-columns-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.fb-column {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.qrc-feedback-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.qrc-feedback-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.5;
}

.qrc-feedback-item.success {
  background: color-mix(in srgb, var(--success) 8%, var(--surface));
  border: 1px solid color-mix(in srgb, var(--success) 20%, transparent);
  color: var(--text);
}

.qrc-feedback-item.warn {
  background: color-mix(in srgb, var(--warning) 8%, var(--surface));
  border: 1px solid color-mix(in srgb, var(--warning) 20%, transparent);
  color: var(--text);
}

.qrc-fb-icon {
  flex-shrink: 0;
  margin-top: 1px;
}

.concepts-to-study-wrap {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.cts-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--muted);
}

.cts-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

/* Communication Fluency (3 Stat Tiles) */
.comm-tiles-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.comm-stat-tile {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.cst-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
}

.cst-val {
  font-family: var(--font-heading);
  font-size: 24px;
  font-weight: 700;
  color: var(--text);
  font-variant-numeric: tabular-nums;
}

.cst-sub {
  font-size: 12px;
  color: var(--muted);
}

.cst-bar-wrap {
  height: 4px;
  border-radius: 999px;
  background: var(--border);
  margin-top: 4px;
  overflow: hidden;
}

.cst-bar-fill {
  height: 100%;
  background: var(--primary);
  border-radius: 999px;
}

/* 7. FLOATING BOTTOM BAR (FIXED, GLASS BLUR, CONTAINER WIDTH) */
.interview-bottombar {
  position: fixed;
  bottom: 16px;
  left: 50%;
  transform: translateX(-50%);
  width: min(1260px, calc(100% - 32px));
  height: 68px;
  min-height: 68px;
  background: color-mix(in srgb, var(--surface) 90%, transparent);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--border);
  border-radius: 999px;
  box-shadow: 0 10px 30px rgba(30, 20, 90, 0.08);
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-sizing: border-box;
  z-index: 40;
}

.ibb-left {
  display: flex;
  align-items: center;
}

.answer-state-bubble {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

.asi-live-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
}

.asi-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}

.ibb-center {
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

/* State A: Start Answer (52px tall, primary, glow) */
.btn-dock-start-answer {
  height: 52px;
  padding: 0 28px;
  background: var(--primary);
  color: #FFFFFF;
  border: none;
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 18px color-mix(in srgb, var(--primary) 35%, transparent);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  white-space: nowrap;
}

.btn-dock-start-answer:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 22px color-mix(in srgb, var(--primary) 45%, transparent);
}

/* State A Recording: Stop Answer */
.btn-dock-stop-answer {
  height: 52px;
  padding: 0 28px;
  background: var(--danger);
  color: #FFFFFF;
  border: none;
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 18px color-mix(in srgb, var(--danger) 35%, transparent);
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-dock-stop-answer:hover {
  transform: translateY(-1px);
}

.stop-icon-square {
  width: 12px;
  height: 12px;
  border-radius: 2px;
  background: #FFFFFF;
}

/* State B: Secondary Re-record button */
.btn-dock-secondary {
  height: 44px;
  padding: 0 20px;
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-dock-secondary:hover {
  background: var(--surface-2);
}

/* State B: Primary Next Question button */
.btn-dock-primary {
  height: 48px;
  padding: 0 24px;
  background: var(--primary);
  color: #FFFFFF;
  border: none;
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 16px color-mix(in srgb, var(--primary) 30%, transparent);
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-dock-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px color-mix(in srgb, var(--primary) 40%, transparent);
}

.processing-dock-chip {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 18px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
}

.ibb-right {
  display: flex;
  align-items: center;
  gap: 14px;
}

/* Answer Timer Chip (UI Font, Tabular Numeral) */
.bottom-timer-chip {
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  white-space: nowrap;
}

.atb-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--muted);
}

.atb-time {
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}

.ibb-util-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 40px Round Icon Buttons */
.btn-circle-util {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-circle-util:hover {
  background: var(--surface);
  transform: translateY(-1px);
}

.btn-circle-util[aria-pressed="false"],
.btn-circle-util.is-off {
  background: color-mix(in srgb, var(--danger) 12%, var(--surface));
  border-color: color-mix(in srgb, var(--danger) 30%, transparent);
  color: var(--danger);
}

/* End Interview Danger Ghost Button */
.btn-ghost-danger-end {
  height: 40px;
  padding: 0 16px;
  background: transparent;
  border: 1px solid transparent;
  color: var(--danger);
  font-family: var(--font-body);
  font-size: 14px;
  font-weight: 600;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-ghost-danger-end:hover {
  background: color-mix(in srgb, var(--danger) 8%, var(--surface));
  border-color: color-mix(in srgb, var(--danger) 25%, transparent);
}

/* 8. CONFIRMATION MODALS (EXIT & END INTERVIEW) */
.interview-modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(13, 15, 31, 0.65);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.interview-modal-card {
  max-width: 420px;
  width: 100%;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 12px;
  animation: modalScaleUp 0.2s ease-out;
}

@keyframes modalScaleUp {
  0% { transform: scale(0.94); opacity: 0; }
  100% { transform: scale(1); opacity: 1; }
}

.imc-icon-wrap {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 4px;
}

.imc-icon-wrap.warn {
  background: color-mix(in srgb, var(--warning) 12%, var(--surface));
  color: var(--warning);
}

.imc-icon-wrap.danger {
  background: color-mix(in srgb, var(--danger) 12%, var(--surface));
  color: var(--danger);
}

.imc-title {
  font-family: var(--font-heading);
  font-size: 20px;
  font-weight: 700;
  color: var(--text);
  margin: 0;
}

.imc-desc {
  font-size: 14px;
  line-height: 1.5;
  color: var(--muted);
  margin: 0 0 8px 0;
}

.imc-actions {
  display: flex;
  gap: 12px;
  width: 100%;
}

.imc-actions .btn {
  flex: 1;
  height: 44px;
  border-radius: 999px;
  font-weight: 600;
  justify-content: center;
}

/* 9. RESPONSIVE BREAKPOINTS (1024PX, 768PX, 360PX) */

/* Laptop / iPad Landscape (<= 1024px) */
@media (max-width: 1024px) {
  .interview-main-stage {
    grid-template-columns: 1fr;
    gap: 18px;
  }
  .interview-cam-col {
    order: -1; /* Camera moves to top */
  }
  .webcam-monitor-card {
    position: relative;
    top: 0;
  }
  .camera-viewport-container {
    aspect-ratio: 16/9;
    max-height: 280px;
  }
}

/* Tablet Portrait (<= 900px) */
@media (max-width: 900px) {
  .topbar-track-name,
  .iph-track-chip-sm {
    display: none !important;
  }
}

/* Mobile Devices (<= 768px) */
@media (max-width: 768px) {
  .interview-workspace-wrapper {
    padding: 10px 14px 100px;
  }
  .interview-progress-header {
    height: 52px;
    min-height: 52px;
    padding: 0 14px;
  }
  .iph-quiet-label {
    display: none !important;
  }
  .iph-divider-dot {
    display: none !important;
  }
  .topbar-segment-bar {
    max-width: 180px;
  }
  .interview-bottombar {
    height: auto;
    min-height: auto;
    border-radius: 20px;
    padding: 12px 16px;
    flex-direction: column;
    gap: 10px;
    bottom: 8px;
  }
  .ibb-center {
    width: 100%;
    order: -1;
  }
  .btn-dock-start-answer,
  .btn-dock-stop-answer,
  .btn-dock-primary,
  .action-btn-group {
    width: 100%;
    justify-content: center;
  }
  .ibb-left {
    display: none; /* Hide status label to save vertical space */
  }
  .ibb-right {
    width: 100%;
    justify-content: space-between;
  }
  .atb-label {
    display: none;
  }
  .feedback-columns-grid,
  .qrc-concepts-grid,
  .comm-tiles-grid {
    grid-template-columns: 1fr;
  }
}

/* Ultra-Compact Mobile (<= 480px / 360px) */
@media (max-width: 480px) {
  .btn-ghost-exit span {
    display: none;
  }
  .iph-timer-label {
    display: none;
  }
  .btn-ghost-danger-end span {
    font-size: 12px;
  }
}

"""

# Replace in content
new_full_content = content[:start_pos] + new_css + "\n" + content[end_pos:]
with open(path, "w", encoding="utf-8") as f:
    f.write(new_full_content)

print("Updated style.css successfully! New length:", len(new_full_content))
