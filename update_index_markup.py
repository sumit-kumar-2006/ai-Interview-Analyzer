import os

path = "d:/AI-Interview-Analyzer/frontend/index.html"
with open(path, "r", encoding="utf-8") as f:
    lines = f.readlines()

start_idx = None
end_idx = None

for i, line in enumerate(lines):
    if '<!-- QUESTION PROGRESS HEADER -->' in line:
        start_idx = i
    if '</footer>' in line and start_idx is not None and i > start_idx and '<!-- HIDDEN BACKWARD-COMPATIBLE CARDS' in lines[i+2]:
        end_idx = i
        break

print(f"Found start: {start_idx}, end: {end_idx}")

new_content = """        <!-- QUESTION PROGRESS HEADER (STICKY 60PX CARD/PILL) -->
        <header class="interview-progress-header" id="interview-progress-header">
          <div class="iph-left">
            <button class="btn-ghost-exit" id="btn-interview-back-questions" type="button" aria-label="Exit to Setup" title="Exit interview and return to setup">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M19 12H5M12 19l-7-7 7-7"/>
              </svg>
              <span>Exit to setup</span>
            </button>
            <div class="iph-divider-dot" aria-hidden="true"></div>
            <span class="iph-quiet-label">AI technical interview</span>
          </div>

          <div class="iph-center">
            <div class="iph-progress-meta">
              <span class="iph-counter-text" id="topbar-q-counter">Question 1 of 5</span>
              <span class="iph-track-chip-sm" id="itb-track-label">Technical Track</span>
            </div>
            <!-- 5-segment progress bar -->
            <div class="topbar-segment-bar" id="topbar-segment-bar" role="progressbar" aria-valuenow="1" aria-valuemin="1" aria-valuemax="5" aria-label="Interview progress">
              <div class="segment-pill active" data-index="0"></div>
              <div class="segment-pill" data-index="1"></div>
              <div class="segment-pill" data-index="2"></div>
              <div class="segment-pill" data-index="3"></div>
              <div class="segment-pill" data-index="4"></div>
            </div>
            <!-- Preserved hidden fill for backward compatibility -->
            <div class="iph-progress-track hidden" aria-hidden="true">
              <div class="iph-progress-fill" id="topbar-progress-fill" style="width: 20%;"></div>
            </div>
          </div>

          <div class="iph-right">
            <div class="iph-status-pill status-ready" id="chip-live-status">
              <span class="status-dot-pulse" id="live-pulsing-dot"></span>
              <span id="live-chip-text">Ready</span>
            </div>
            <div class="iph-timer-chip" title="Session Elapsed Time">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>
              <span class="iph-timer-label">Session</span>
              <span class="iph-timer-val" id="topbar-session-timer">00:00</span>
            </div>
            <button type="button" class="btn-theme-toggle-topbar" id="btn-topbar-theme-toggle" aria-label="Toggle color theme" title="Toggle color theme">
              <svg class="theme-icon-light" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>
              <svg class="theme-icon-dark" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>
            </button>
          </div>
        </header>

        <!-- DISMISSIBLE HEADPHONES RECOMMENDATION TIP BANNER -->
        <div class="interview-headphones-tip" id="interview-headphones-tip-banner" role="status">
          <div class="iht-content">
            <svg class="iht-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 18v-6a9 9 0 0 1 18 0v6"></path>
              <path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3zM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"></path>
            </svg>
            <span>Headphones recommended for best voice clarity and acoustic echo prevention.</span>
          </div>
          <button type="button" class="btn-dismiss-iht" id="btn-dismiss-headphones-tip" aria-label="Dismiss headphones suggestion">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        </div>

        <!-- MAIN TWO-COLUMN STAGE (12-COLUMN GRID: 7fr Left, 5fr Right) -->
        <div class="interview-main-stage" id="interview-main-stage">

          <!-- LEFT COLUMN: AI QUESTION CARD & LIVE TRANSCRIPTION CARD (OR EVALUATION REPORT) -->
          <section class="interview-qa-col">

            <!-- QUESTION CARD (STATE A) -->
            <div class="card question-card" id="question-card">
              <!-- Header Row: AI Avatar + Quiet Difficulty & Track Chips -->
              <div class="question-header">
                <div class="qh-left">
                  <div class="interviewer-tag">
                    <span class="interviewer-avatar-circle" aria-hidden="true">AI</span>
                    <span class="interviewer-label">AI Interviewer</span>
                  </div>
                </div>
                <div class="qh-meta-right">
                  <span class="q-quiet-chip chip-diff" id="question-difficulty">Medium</span>
                  <span class="q-quiet-chip chip-track" id="qh-track-chip">Technical Track</span>
                  <!-- Preserved hidden legacy tags -->
                  <span class="hidden" id="question-number-badge"></span>
                  <span class="hidden" id="question-category"></span>
                  <span class="hidden" id="question-ans-state"></span>
                </div>
              </div>

              <!-- Question Body: Bold Heading + Clean Subhint (No stray icons) -->
              <div class="question-body-row">
                <div class="question-text-wrap">
                  <h1 class="question-title-text" id="question-text">
                    "Explain what a generator function is in JavaScript."
                  </h1>
                  <p class="question-subhint" id="question-subhint">
                    Take your time. Explain clearly and give examples where relevant.
                  </p>
                </div>
              </div>

              <!-- LIVE REAL-TIME TRANSCRIPT CARD (STATE A) -->
              <div class="live-transcript-panel" id="live-transcript-panel" aria-live="polite" aria-label="Live transcript">
                <div class="ltp-header">
                  <div class="ltp-title-group">
                    <div class="ltp-icon-tile">
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                        <path d="M19 10v1a7 7 0 0 1-14 0v-1"></path>
                        <line x1="12" y1="19" x2="12" y2="23"></line>
                        <line x1="8" y1="23" x2="16" y2="23"></line>
                      </svg>
                    </div>
                    <span class="ltp-title">Your answer</span>
                  </div>
                  <!-- Dynamic Live Status Chip -->
                  <div class="ltp-status-pill status-waiting" id="ltp-live-status">
                    <span class="ltp-status-indicator" id="ltp-pulse-dot">
                      <span class="waveform-bar bar-1"></span>
                      <span class="waveform-bar bar-2"></span>
                      <span class="waveform-bar bar-3"></span>
                      <span class="waveform-bar bar-4"></span>
                      <span class="waveform-bar bar-5"></span>
                    </span>
                    <span id="ltp-status-text">Waiting to start</span>
                  </div>
                </div>

                <div class="ltp-body-row">
                  <!-- Hidden canvas kept for AudioContext analyzer -->
                  <div class="live-audio-waveform-bars hidden" id="live-waveform-bars" aria-hidden="true">
                    <canvas id="transcription-waveform-canvas" width="80" height="42" class="transcription-canvas"></canvas>
                  </div>
                  <!-- Editable textarea styled with theme tokens -->
                  <div class="ltp-scroll-box" id="live-transcript-box">
                    <textarea id="live-answer-input" class="live-answer-textarea" placeholder="Select Start answer, then speak. Your words will appear here." rows="4"></textarea>
                    <p class="ltp-placeholder hidden" id="ltp-placeholder"></p>
                    <p class="ltp-content hidden" id="ltp-text"></p>
                  </div>
                </div>

                <div class="ltp-footer-row">
                  <span class="ltp-word-count" id="ltp-word-count">0 words</span>
                  <span class="ltp-edit-tip">You can edit the text before you submit</span>
                </div>
              </div>
            </div>

            <!-- TRANSCRIPT REVIEW & RETRY CARD (LEGACY FALLBACK) -->
            <div class="card transcript-review-card hidden" id="transcript-review-card">
              <div class="trc-header">
                <div class="trc-title-block">
                  <h3 class="trc-title">Audio Playback &amp; Spoken Transcript</h3>
                </div>
                <div class="trc-audio-wrap">
                  <audio id="audio-playback-preview" controls class="audio-playback-player"></audio>
                  <span id="recorded-duration-text" class="recorded-duration-chip">Duration: 00:00</span>
                </div>
              </div>

              <div class="trc-body">
                <div class="trc-editor-area">
                  <div class="trc-editor-header">
                    <label for="transcript-edit-input" class="trc-editor-label">Recognized Answer (Editable):</label>
                    <span class="trc-word-count" id="trc-word-count">0 words</span>
                  </div>
                  <textarea id="transcript-edit-input" class="form-textarea trc-textarea" rows="4" placeholder="Your transcribed answer will appear here for review..."></textarea>
                </div>

                <div class="trc-telemetry-row">
                  <div class="telemetry-badges-group" id="trc-telemetry-badges">
                    <span class="badge-telemetry" id="trc-badge-wpm">Pace: -- WPM</span>
                    <span class="badge-telemetry" id="trc-badge-fillers">Fillers: 0</span>
                    <span class="badge-telemetry" id="trc-badge-fluency">Fluency: --</span>
                  </div>
                </div>
              </div>

              <div class="trc-actions-footer">
                <button type="button" class="btn btn-secondary btn-lg" id="btn-review-rerecord">
                  <span>Re-record Answer</span>
                </button>
                <button type="button" class="btn btn-outline btn-lg" id="btn-review-edit">
                  <span>Edit Transcript</span>
                </button>
                <button type="button" class="btn btn-primary btn-lg" id="btn-review-submit">
                  <span>Submit Answer</span>
                </button>
              </div>
            </div>

            <!-- IN-STAGE AI EVALUATION PROCESSING & LOADING CARD -->
            <div class="card interview-eval-loading-card hidden" id="interview-eval-loading-card">
              <div class="iel-header">
                <div class="iel-badge-wrap">
                  <span class="iel-pulse-dot"></span>
                  <span class="badge badge-primary-subtle">Evaluating answer</span>
                </div>
                <h3 class="iel-title">Analyzing your response</h3>
                <p class="iel-subtitle">Evaluating technical explanation against rubric requirements.</p>
              </div>

              <div class="iel-progress-track">
                <div class="iel-progress-fill" id="iel-progress-fill"></div>
              </div>

              <div class="iel-steps-checklist">
                <div class="iel-step-item active" id="iel-step-1">
                  <div class="iel-step-icon">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v1a7 7 0 0 1-14 0v-1"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>
                  </div>
                  <div class="iel-step-content">
                    <strong class="iel-step-name">Audio &amp; speech delivery</strong>
                    <span class="iel-step-desc">Analyzing pacing, clarity, fillers, and acoustic fluency</span>
                  </div>
                  <div class="iel-step-status" id="iel-status-1">Processing</div>
                </div>

                <div class="iel-step-item" id="iel-step-2">
                  <div class="iel-step-icon">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M12 16v-4M12 8h.01"></path></svg>
                  </div>
                  <div class="iel-step-content">
                    <strong class="iel-step-name">Semantic analysis</strong>
                    <span class="iel-step-desc">Extracting technical concept coverage</span>
                  </div>
                  <div class="iel-step-status" id="iel-status-2">Pending</div>
                </div>

                <div class="iel-step-item" id="iel-step-3">
                  <div class="iel-step-icon">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>
                  </div>
                  <div class="iel-step-content">
                    <strong class="iel-step-name">Scoring model</strong>
                    <span class="iel-step-desc">Computing multi-rubric score</span>
                  </div>
                  <div class="iel-step-status" id="iel-status-3">Pending</div>
                </div>

                <div class="iel-step-item" id="iel-step-4">
                  <div class="iel-step-icon">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                  </div>
                  <div class="iel-step-content">
                    <strong class="iel-step-name">Actionable feedback</strong>
                    <span class="iel-step-desc">Synthesizing mastered concepts and coaching recommendations</span>
                  </div>
                  <div class="iel-step-status" id="iel-status-4">Pending</div>
                </div>
              </div>

              <div class="iel-footer-status">
                <span class="iel-status-pill" id="iel-status-pill">Evaluating answer against benchmark reference...</span>
              </div>
            </div>

            <!-- PER-QUESTION EVALUATION RESULT CARD (STATE B) -->
            <div class="card question-complete-card hidden" id="question-result-card">
              <!-- Evaluation Header with Score Ring -->
              <div class="qrc-header">
                <div class="qrc-title-block">
                  <h2 class="qrc-title" id="qrc-heading">Answer evaluation</h2>
                  <span class="qrc-subtitle">Detailed breakdown of technical accuracy and delivery</span>
                </div>
                <div class="qrc-score-ring-container">
                  <div class="score-ring-wrapper">
                    <svg class="score-ring-svg" width="76" height="76" viewBox="0 0 76 76">
                      <circle class="score-ring-bg" cx="38" cy="38" r="32"></circle>
                      <circle class="score-ring-progress" id="score-ring-circle" cx="38" cy="38" r="32" stroke-dasharray="201.06" stroke-dashoffset="201.06"></circle>
                    </svg>
                    <div class="score-ring-content">
                      <span class="score-ring-num" id="per-q-score">0</span>
                    </div>
                  </div>
                  <span class="score-band-label" id="per-q-score-band">Needs work</span>
                </div>
              </div>

              <!-- Low Audio / Hallucination Notice Callout (Section 8d) -->
              <div class="qrc-hallucination-callout hidden" id="per-q-hallucination-warning" role="alert">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="12" cy="12" r="10"></circle>
                  <line x1="12" y1="8" x2="12" y2="12"></line>
                  <line x1="12" y1="16" x2="12.01" y2="16"></line>
                </svg>
                <div class="qhc-text">
                  <strong>Low audio clarity detected:</strong> We couldn't pick up a clear answer. Check your microphone and try again.
                </div>
              </div>

              <div class="qrc-body">
                <!-- Question Context Reference -->
                <div class="qrc-section qrc-question-context">
                  <span class="qrc-sec-title">Your question</span>
                  <blockquote class="qrc-qc-text" id="qrc-question-text">"..."</blockquote>
                </div>

                <!-- Final Submitted Answer with Clamped Quote & Show More -->
                <div class="qrc-section">
                  <span class="qrc-sec-title">Your answer</span>
                  <div class="qrc-transcript-container" id="per-q-transcript-box">
                    <p class="qrc-transcript-text clamped" id="per-q-transcript">"..."</p>
                    <button type="button" class="btn-toggle-clamp" id="btn-qrc-toggle-transcript" aria-expanded="false">
                      <span>Show more</span>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"></polyline></svg>
                    </button>
                  </div>
                </div>

                <!-- Technical Concepts Assessment -->
                <div class="qrc-section" id="per-q-concepts-section">
                  <span class="qrc-sec-title">Technical concepts</span>
                  <div class="qrc-concepts-grid">
                    <div class="concept-group-col covered">
                      <div class="concept-col-header">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
                        <span class="concept-group-title">Covered</span>
                      </div>
                      <div class="concept-chips-wrap" id="per-q-concepts-mastered">
                        <span class="text-muted font-sm">None covered yet</span>
                      </div>
                    </div>
                    <div class="concept-group-col missing">
                      <div class="concept-col-header">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                        <span class="concept-group-title">Missing</span>
                      </div>
                      <div class="concept-chips-wrap" id="per-q-concepts-missing">
                        <span class="text-muted font-sm">None missing</span>
                      </div>
                    </div>
                  </div>

                  <!-- Where answer fell short (Replaces misconceptions, sentence-case) -->
                  <div class="shortcomings-card hidden" id="per-q-shortcomings-card">
                    <div class="shortcomings-header">
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
                      <span class="shortcomings-title">Where your answer fell short</span>
                    </div>
                    <div class="shortcomings-body" id="per-q-shortcomings-text"></div>
                    <details class="tech-details-disclosure" id="per-q-misconceptions-wrap">
                      <summary>Show technical details</summary>
                      <div class="tech-details-content" id="per-q-misconceptions-list"></div>
                    </details>
                  </div>
                </div>

                <!-- Explanation & Rubric Analysis -->
                <div class="qrc-section">
                  <span class="qrc-sec-title">Explanation &amp; rubric analysis</span>
                  <p class="qrc-explanation-text" id="per-q-explanation">
                    Answer evaluated against technical rubric.
                  </p>
                </div>

                <!-- Strengths & Actionable Improvements (2 Columns) -->
                <div class="qrc-section">
                  <div class="feedback-columns-grid">
                    <div class="fb-column fb-col-strengths">
                      <span class="qrc-sec-title">What worked</span>
                      <ul class="qrc-feedback-list" id="per-q-strengths-list"></ul>
                    </div>
                    <div class="fb-column fb-col-improvements">
                      <span class="qrc-sec-title">What to improve</span>
                      <ul class="qrc-feedback-list" id="per-q-improvements-list"></ul>
                      <div class="concepts-to-study-wrap hidden" id="per-q-concepts-to-study-row">
                        <span class="cts-label">Concepts to study:</span>
                        <div class="cts-chips" id="per-q-concepts-to-study"></div>
                      </div>
                    </div>
                  </div>
                  <!-- Preserved hidden feedback list for backward compatibility -->
                  <ul class="hidden" id="per-q-feedback-list" aria-hidden="true"></ul>
                </div>

                <!-- Communication Fluency (3 Stat Tiles) -->
                <div class="qrc-section qrc-comm-section">
                  <span class="qrc-sec-title">Communication</span>
                  <div class="comm-tiles-grid">
                    <div class="comm-stat-tile">
                      <span class="cst-label">Pace</span>
                      <span class="cst-val" id="per-q-comm-wpm">-- wpm</span>
                      <span class="cst-sub" id="per-q-comm-pace-badge">Target: 120-150</span>
                    </div>
                    <div class="comm-stat-tile">
                      <span class="cst-label">Filler words</span>
                      <span class="cst-val" id="per-q-comm-fillers">0</span>
                      <span class="cst-sub">Low count</span>
                    </div>
                    <div class="comm-stat-tile">
                      <span class="cst-label">Fluency</span>
                      <span class="cst-val" id="per-q-comm-fluency">--%</span>
                      <div class="cst-bar-wrap">
                        <div class="cst-bar-fill" id="per-q-comm-fluency-bar" style="width: 85%;"></div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Preserved hidden buttons inside card (bottom bar handles user actions) -->
              <div class="qrc-footer-proxy hidden" aria-hidden="true">
                <button id="btn-per-q-retry" type="button"></button>
                <button id="btn-per-q-next" type="button"></button>
              </div>
            </div>

          </section>

          <!-- RIGHT COLUMN: LIVE WEBCAM & ATTENTION ANALYSIS (STICKY CARD) -->
          <section class="interview-cam-col">
            <div class="webcam-monitor-card" id="webcam-monitor-card">

              <!-- Top Bar inside Camera Card (Theme Tokens, NOT Black) -->
              <div class="webcam-card-topbar">
                <div class="wct-left">
                  <div class="cam-badge cam-badge-live" id="cam-badge-live">
                    <span class="cam-dot-red"></span>
                    <span class="cam-badge-text">Live</span>
                  </div>
                </div>
                <div class="wct-right">
                  <label for="interview-camera-dropdown" class="cam-switch-label" title="Camera input device">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
                      <circle cx="12" cy="13" r="4"></circle>
                    </svg>
                  </label>
                  <select id="interview-camera-dropdown" class="cam-select-input-sm" aria-label="Select camera device">
                    <option value="">Camera</option>
                  </select>
                </div>
              </div>

              <!-- Camera Viewport Container (4:3 in State A, 16:9 in State B) -->
              <div class="camera-viewport-container">
                <video id="live-camera-video" autoplay playsinline muted class="camera-stream-video"></video>
                <canvas id="live-face-overlay-canvas" class="face-overlay-canvas"></canvas>

                <!-- Floating Center Attention Alert Banner -->
                <div class="face-detection-alert-banner hidden" id="face-alert-banner">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
                  <span class="alert-msg">Look at the screen</span>
                </div>

                <!-- Bottom Telemetry HUD Overlays (Anchored Bottom-Left, Inset 16px) -->
                <div class="camera-status-pill-group" id="video-telemetry-hud" aria-live="polite">
                  <div class="hud-pill hud-face" id="video-face-tag">
                    <span class="hud-dot-green" id="video-face-dot"></span>
                    <span id="video-face-text">Face detected · Looking at screen</span>
                  </div>
                  <div class="hud-pill hud-pose" id="video-pose-tag">
                    <span class="hud-dot-green" id="video-pose-dot"></span>
                    <span id="video-pose-text">Head: center</span>
                  </div>
                </div>

                <!-- Camera Off Placeholder -->
                <div class="camera-off-placeholder hidden" id="camera-off-placeholder">
                  <div class="cam-off-icon-circle">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <line x1="1" y1="1" x2="23" y2="23"></line>
                      <path d="M21 21H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h3m3-3h6l2 3h4a2 2 0 0 1 2 2v9.34m-7.72-2.06a4 4 0 1 1-5.56-5.56"></path>
                    </svg>
                  </div>
                  <span class="cam-off-title">Camera is off</span>
                </div>

                <!-- Camera Error Overlay -->
                <div class="camera-error-overlay hidden" id="camera-error-overlay">
                  <div class="error-icon">
                    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
                  </div>
                  <h4 class="error-title">Camera access required</h4>
                  <p class="error-msg" id="camera-error-msg">Camera access is required for live presence analysis.</p>
                  <button class="btn btn-primary btn-sm btn-enable-cam" id="btn-enable-camera">Enable camera</button>
                </div>
              </div>

            </div>
          </section>

        </div>

        <!-- FLOATING BOTTOM INTERVIEW CONTROL BAR (CONTAINER WIDTH, FIXED, GLASS BLUR) -->
        <footer class="interview-bottombar" id="interview-bottombar">
          <!-- Left: State Status Indicator -->
          <div class="ibb-left">
            <div class="answer-state-bubble" id="answer-state-indicator" aria-live="polite">
              <span class="asi-live-dot"></span>
              <span class="asi-label" id="asi-state-text">Ready to answer</span>
            </div>
          </div>

          <!-- Center: Dynamic Single Action Group (Context-Aware) -->
          <div class="ibb-center">
            <!-- State A: Idle -->
            <div class="action-btn-group" id="ctrl-state-idle">
              <button class="btn-dock-start-answer" id="btn-start-record-action" type="button">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                  <path d="M19 10v1a7 7 0 0 1-14 0v-1"></path>
                  <line x1="12" y1="19" x2="12" y2="23"></line>
                  <line x1="8" y1="23" x2="16" y2="23"></line>
                </svg>
                <span>Start answer</span>
              </button>
              <button class="hidden" id="btn-submit-direct-typed" type="button"></button>
              <button class="hidden" id="btn-start-mic" type="button"></button>
            </div>

            <!-- State A: Recording -->
            <div class="action-btn-group hidden" id="ctrl-state-recording">
              <button class="btn-dock-stop-answer" id="btn-stop-record-action" type="button">
                <span class="stop-icon-square"></span>
                <span>Stop answer</span>
              </button>
            </div>

            <!-- State: Processing / Transcribing -->
            <div class="action-btn-group hidden" id="ctrl-state-processing">
              <div class="processing-dock-chip">
                <div class="spinner-ring sm"></div>
                <span class="pib-title">Evaluating your answer...</span>
              </div>
            </div>

            <!-- State: Review (if active) -->
            <div class="action-btn-group hidden" id="ctrl-state-review">
              <button class="btn btn-secondary btn-dock-action" id="btn-ctrl-review-rerecord" type="button">
                <span>Re-record</span>
              </button>
              <button class="btn-dock-start-answer" id="btn-ctrl-review-submit" type="button">
                <span>Submit answer</span>
              </button>
            </div>

            <!-- State B: Answer Evaluated -->
            <div class="action-btn-group hidden" id="ctrl-state-saved">
              <button class="btn-dock-secondary" id="btn-ctrl-saved-rerecord" type="button">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
                <span>Re-record answer</span>
              </button>
              <button class="btn-dock-primary" id="btn-next-question-action" type="button">
                <span>Next question (2 of 5)</span>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="9 18 15 12 9 6"></polyline></svg>
              </button>
            </div>

            <!-- State: Error -->
            <div class="action-btn-group hidden" id="ctrl-state-error">
              <span class="text-danger font-sm" id="ctrl-error-text">No speech detected.</span>
              <button class="btn btn-secondary btn-sm" id="btn-ctrl-retry" type="button">Try again</button>
            </div>
          </div>

          <!-- Right: Timer, 3 Round Icon Buttons, End Interview -->
          <div class="ibb-right">
            <div class="bottom-timer-chip" id="answer-timer-box">
              <span class="atb-label">Answer</span>
              <span class="atb-time" id="recording-timer">00:00</span>
            </div>

            <div class="ibb-util-group">
              <button class="btn-circle-util" id="btn-toggle-cam" title="Toggle camera" type="button" aria-label="Toggle camera" aria-pressed="true">
                <svg class="icon-cam-on" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <polygon points="23 7 16 12 23 17 23 7"></polygon>
                  <rect x="1" y="5" width="15" height="14" rx="2" ry="2"></rect>
                </svg>
                <svg class="icon-cam-off hidden" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <line x1="1" y1="1" x2="23" y2="23"></line>
                  <path d="M21 21H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h3m3-3h6l2 3h4a2 2 0 0 1 2 2v9.34m-7.72-2.06a4 4 0 1 1-5.56-5.56"></path>
                </svg>
              </button>
              <button class="btn-circle-util" id="btn-toggle-mic" title="Toggle microphone" type="button" aria-label="Toggle microphone" aria-pressed="true">
                <svg class="icon-mic-on" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                  <path d="M19 10v1a7 7 0 0 1-14 0v-1"></path>
                  <line x1="12" y1="19" x2="12" y2="23"></line>
                  <line x1="8" y1="23" x2="16" y2="23"></line>
                </svg>
                <svg class="icon-mic-off hidden" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <line x1="1" y1="1" x2="23" y2="23"></line>
                  <path d="M9 9v3a3 3 0 0 0 5.12 2.12M15 9.34V4a3 3 0 0 0-5.94-.6"></path>
                  <path d="M17 16.95A7 7 0 0 1 5 12v-2m14 0v2a7 7 0 0 1-.11 1.23"></path>
                  <line x1="12" y1="19" x2="12" y2="23"></line>
                  <line x1="8" y1="23" x2="16" y2="23"></line>
                </svg>
              </button>
              <button class="btn-circle-util" id="btn-toggle-fullscreen" title="Toggle fullscreen" type="button" aria-label="Toggle fullscreen" aria-pressed="false">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"></path>
                </svg>
              </button>
              <button class="btn-ghost-danger-end" id="btn-exit-interview" title="End interview" type="button">
                <span>End interview</span>
              </button>
            </div>
          </div>
        </footer>

        <!-- CONFIRMATION MODAL: EXIT TO SETUP -->
        <div class="interview-modal-backdrop hidden" id="interview-exit-modal" role="dialog" aria-modal="true" aria-labelledby="exit-modal-title">
          <div class="interview-modal-card">
            <div class="imc-icon-wrap warn">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            </div>
            <h3 class="imc-title" id="exit-modal-title">Leave this interview?</h3>
            <p class="imc-desc">Your progress in this session may be lost.</p>
            <div class="imc-actions">
              <button type="button" class="btn btn-secondary" id="btn-exit-modal-stay">Stay</button>
              <button type="button" class="btn btn-danger" id="btn-exit-modal-leave">Leave</button>
            </div>
          </div>
        </div>

        <!-- CONFIRMATION MODAL: END INTERVIEW -->
        <div class="interview-modal-backdrop hidden" id="interview-end-modal" role="dialog" aria-modal="true" aria-labelledby="end-modal-title">
          <div class="interview-modal-card">
            <div class="imc-icon-wrap danger">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"></polygon><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            </div>
            <h3 class="imc-title" id="end-modal-title">End this interview now?</h3>
            <p class="imc-desc">Your answers so far will be saved and used to generate your interview evaluation.</p>
            <div class="imc-actions">
              <button type="button" class="btn btn-secondary" id="btn-end-modal-cancel">Cancel</button>
              <button type="button" class="btn btn-danger" id="btn-end-modal-confirm">End interview</button>
            </div>
          </div>
        </div>
"""

# Replace lines[start_idx:end_idx+1]
new_lines = lines[:start_idx] + [new_content + "\n"] + lines[end_idx+1:]
with open(path, "w", encoding="utf-8") as f:
    f.writelines(new_lines)

print("Updated index.html successfully! New total lines:", len(new_lines))
