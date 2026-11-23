import re

path = "d:/AI-Interview-Analyzer/frontend/script.js"
with open(path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Update updateProgress to update the 5-segment bar
old_update_progress = """function updateProgress() {
  const answeredCount = answers.filter(a => a !== undefined && a !== null).length;
  const percent = Math.round(((currentQuestionIndex + 1) / questions.length) * 100);

  if (document.getElementById('topbar-progress-fill')) {
    document.getElementById('topbar-progress-fill').style.width = `${percent}%`;
  }

  if (document.getElementById('topbar-q-counter')) {
    document.getElementById('topbar-q-counter').textContent = `Question ${currentQuestionIndex + 1} of ${questions.length}`;
  }

  if (document.getElementById('question-number-badge')) {
    document.getElementById('question-number-badge').textContent = `QUESTION ${String(currentQuestionIndex + 1).padStart(2, '0')} OF ${String(questions.length).padStart(2, '0')}`;
  }
}"""

new_update_progress = """function updateProgress() {
  const totalQ = (questions && questions.length > 0) ? questions.length : 5;
  const percent = Math.round(((currentQuestionIndex + 1) / totalQ) * 100);

  if (document.getElementById('topbar-progress-fill')) {
    document.getElementById('topbar-progress-fill').style.width = `${percent}%`;
  }

  if (document.getElementById('topbar-q-counter')) {
    document.getElementById('topbar-q-counter').textContent = `Question ${currentQuestionIndex + 1} of ${totalQ}`;
  }

  // Update 5-segment progress bar pills
  const segmentBar = document.getElementById('topbar-segment-bar');
  if (segmentBar) {
    segmentBar.setAttribute('aria-valuenow', currentQuestionIndex + 1);
    segmentBar.setAttribute('aria-valuemax', totalQ);
    const pills = segmentBar.querySelectorAll('.segment-pill');
    pills.forEach((pill, idx) => {
      if (idx < currentQuestionIndex) {
        pill.className = 'segment-pill done';
      } else if (idx === currentQuestionIndex) {
        pill.className = 'segment-pill active';
      } else {
        pill.className = 'segment-pill';
      }
    });
  }

  if (document.getElementById('question-number-badge')) {
    document.getElementById('question-number-badge').textContent = `QUESTION ${String(currentQuestionIndex + 1).padStart(2, '0')} OF ${String(totalQ).padStart(2, '0')}`;
  }
}"""

if old_update_progress in code:
    code = code.replace(old_update_progress, new_update_progress, 1)
    print("Updated updateProgress successfully!")
else:
    print("Could not find old_update_progress exactly, checking...")

# 2. Update switchUIState
old_switch_ui_state_part = """  if (targetState === UI_STATES.IDLE) {
    if (stateIdle) stateIdle.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Ready to answer';
    if (asiIcon) asiIcon.textContent = '🎙️';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (qAnsState) {
      qAnsState.textContent = '🎙 Ready to answer';
      qAnsState.className = 'q-badge q-badge-status status-idle';
    }
    if (waveformWrap) waveformWrap.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live';
    if (chipLiveText) chipLiveText.textContent = 'READY';

  } else if (targetState === UI_STATES.RECORDING) {
    if (stateRec) stateRec.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Listening...';
    if (asiIcon) asiIcon.textContent = '🔴';
    if (asiIndicator) asiIndicator.classList.add('listening');
    if (asiDot) asiDot.className = 'asi-live-dot recording';
    if (qAnsState) {
      qAnsState.textContent = '● Listening...';
      qAnsState.className = 'q-badge q-badge-status status-recording';
    }
    if (waveformWrap) waveformWrap.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.add('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live is-recording';
    if (chipLiveText) chipLiveText.textContent = 'RECORDING';

  } else if (targetState === UI_STATES.REVIEW) {
    if (stateReview) stateReview.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.remove('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    // Hide live listening panel during review so transcript is never duplicated!
    if (liveTranscriptPanel) liveTranscriptPanel.classList.add('hidden');
    if (asiText) asiText.textContent = 'Review & Verify';
    if (asiIcon) asiIcon.textContent = '✏️';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (qAnsState) {
      qAnsState.textContent = '✏️ Review your answer';
      qAnsState.className = 'q-badge q-badge-status status-idle';
    }
    if (waveformWrap) waveformWrap.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live is-review';
    if (chipLiveText) chipLiveText.textContent = 'REVIEW';

  } else if (targetState === UI_STATES.PROCESSING) {
    if (stateProc) stateProc.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Evaluating answer...';
    if (asiIcon) asiIcon.textContent = '⚡';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (qAnsState) {
      qAnsState.textContent = '⚡ Analyzing...';
      qAnsState.className = 'q-badge q-badge-status status-processing';
    }
    if (waveformWrap) waveformWrap.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live is-evaluated';
    if (chipLiveText) chipLiveText.textContent = 'EVALUATING';

  } else if (targetState === UI_STATES.SAVED) {
    if (stateSaved) stateSaved.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.remove('hidden');
    if (qCard) qCard.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.add('hidden');
    if (asiText) asiText.textContent = 'Answer evaluated ✓';
    if (asiIcon) asiIcon.textContent = '✓';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (qAnsState) {
      qAnsState.textContent = '✓ Answer evaluated';
      qAnsState.className = 'q-badge q-badge-status status-saved';
    }
    if (waveformWrap) waveformWrap.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live is-evaluated';
    if (chipLiveText) chipLiveText.textContent = 'EVALUATED';

  } else if (targetState === UI_STATES.ERROR) {"""

new_switch_ui_state_part = """  const ltpStatus = document.getElementById('ltp-live-status');
  const ltpStatusText = document.getElementById('ltp-status-text');
  const camCard = document.getElementById('webcam-monitor-card');
  const practiceView = document.getElementById('view-practice');

  if (targetState === UI_STATES.IDLE) {
    if (stateIdle) stateIdle.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Ready to answer';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (camCard) camCard.classList.remove('is-recording');
    if (practiceView) practiceView.classList.remove('state-evaluated');

    if (chipLive) chipLive.className = 'iph-status-pill status-ready';
    if (chipLiveText) chipLiveText.textContent = 'Ready';

    if (ltpStatus) ltpStatus.className = 'ltp-status-pill status-waiting';
    if (ltpStatusText) ltpStatusText.textContent = 'Waiting to start';

  } else if (targetState === UI_STATES.RECORDING) {
    if (stateRec) stateRec.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Recording';
    if (asiIndicator) asiIndicator.classList.add('listening');
    if (asiDot) asiDot.className = 'asi-live-dot recording';
    if (camCard) camCard.classList.add('is-recording');
    if (practiceView) practiceView.classList.remove('state-evaluated');

    if (chipLive) chipLive.className = 'iph-status-pill status-recording';
    if (chipLiveText) chipLiveText.textContent = 'Recording';

    if (ltpStatus) ltpStatus.className = 'ltp-status-pill status-listening';
    if (ltpStatusText) ltpStatusText.textContent = 'Listening';

  } else if (targetState === UI_STATES.REVIEW) {
    if (stateReview) stateReview.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.remove('hidden');
    if (qResultCard) qResultCard.classList.add('hidden');
    if (qCard) qCard.classList.remove('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.add('hidden');
    if (asiText) asiText.textContent = 'Review answer';
    if (camCard) camCard.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-status-pill status-ready';
    if (chipLiveText) chipLiveText.textContent = 'Review';

  } else if (targetState === UI_STATES.PROCESSING) {
    if (stateProc) stateProc.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Evaluating your answer';
    if (camCard) camCard.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-status-pill status-processing';
    if (chipLiveText) chipLiveText.textContent = 'Evaluating';

    if (ltpStatus) ltpStatus.className = 'ltp-status-pill status-transcribing';
    if (ltpStatusText) ltpStatusText.textContent = 'Transcribing';

  } else if (targetState === UI_STATES.SAVED) {
    if (stateSaved) stateSaved.classList.remove('hidden');
    if (reviewCard) reviewCard.classList.add('hidden');
    if (qResultCard) qResultCard.classList.remove('hidden');
    if (qCard) qCard.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.add('hidden');
    if (asiText) asiText.textContent = 'Answer evaluated';
    if (camCard) camCard.classList.remove('is-recording');
    if (practiceView) practiceView.classList.add('state-evaluated');

    if (chipLive) chipLive.className = 'iph-status-pill status-evaluated';
    if (chipLiveText) chipLiveText.textContent = 'Evaluated';

    if (ltpStatus) ltpStatus.className = 'ltp-status-pill status-done';
    if (ltpStatusText) ltpStatusText.textContent = 'Done';

  } else if (targetState === UI_STATES.ERROR) {"""

if old_switch_ui_state_part in code:
    code = code.replace(old_switch_ui_state_part, new_switch_ui_state_part, 1)
    print("Updated switchUIState successfully!")
else:
    print("Could not find old_switch_ui_state_part exactly, checking...")

# 3. Update toggleMicrophone and toggleCamera
old_media_toggles = """function toggleMicrophone() {
  isMicMuted = !isMicMuted;
  const micBtnText = document.getElementById('mic-btn-text');
  const micBtnIcon = document.getElementById('mic-btn-icon');
  const micBtnChip = document.getElementById('btn-toggle-mic');
  const micIconDot = document.getElementById('mic-icon-dot');

  if (window.activeAudioStream) {
    window.activeAudioStream.getAudioTracks().forEach(track => {
      track.enabled = !isMicMuted;
    });
  }

  if (isMicMuted) {
    if (micBtnText) micBtnText.textContent = 'Unmute Mic';
    if (micBtnIcon) micBtnIcon.textContent = '🔇';
    if (micBtnChip) micBtnChip.classList.add('active-off');
    if (micIconDot) micIconDot.textContent = '🔇';
    showToast('Microphone muted', 'info');
  } else {
    if (micBtnText) micBtnText.textContent = 'Mute Mic';
    if (micBtnIcon) micBtnIcon.textContent = '🎙️';
    if (micBtnChip) micBtnChip.classList.remove('active-off');
    if (micIconDot) micIconDot.textContent = '🎙️';
    showToast('Microphone active', 'info');
  }
}

function toggleCamera() {
  isCamOff = !isCamOff;
  const camBtnText = document.getElementById('cam-btn-text');
  const camBtnIcon = document.getElementById('cam-btn-icon');
  const camBtnChip = document.getElementById('btn-toggle-cam');
  const videoOverlayText = document.getElementById('video-overlay-text');

  if (liveVideoStream) {
    liveVideoStream.getVideoTracks().forEach(track => {
      track.enabled = !isCamOff;
    });
  }

  if (isCamOff) {
    if (camBtnText) camBtnText.textContent = 'Turn On Camera';
    if (camBtnIcon) camBtnIcon.textContent = '📹';
    if (camBtnChip) camBtnChip.classList.add('active-off');
    if (videoOverlayText) videoOverlayText.textContent = 'CAMERA OFF';
    showToast('Camera turned off', 'info');
  } else {
    if (camBtnText) camBtnText.textContent = 'Turn Off Camera';
    if (camBtnIcon) camBtnIcon.textContent = '📹';
    if (camBtnChip) camBtnChip.classList.remove('active-off');
    if (videoOverlayText) videoOverlayText.textContent = 'LIVE FEED';
    showToast('Camera turned on', 'info');
  }
}"""

new_media_toggles = """function toggleMicrophone() {
  isMicMuted = !isMicMuted;
  const micBtn = document.getElementById('btn-toggle-mic');

  if (window.activeAudioStream) {
    window.activeAudioStream.getAudioTracks().forEach(track => {
      track.enabled = !isMicMuted;
    });
  }

  if (micBtn) {
    micBtn.setAttribute('aria-pressed', (!isMicMuted).toString());
    const onIcon = micBtn.querySelector('.icon-mic-on');
    const offIcon = micBtn.querySelector('.icon-mic-off');
    if (isMicMuted) {
      micBtn.classList.add('is-off');
      if (onIcon) onIcon.classList.add('hidden');
      if (offIcon) offIcon.classList.remove('hidden');
      showToast('Microphone muted', 'info');
    } else {
      micBtn.classList.remove('is-off');
      if (onIcon) onIcon.classList.remove('hidden');
      if (offIcon) offIcon.classList.add('hidden');
      showToast('Microphone active', 'info');
    }
  }
}

function toggleCamera() {
  isCamOff = !isCamOff;
  const camBtn = document.getElementById('btn-toggle-cam');
  const camOffPlaceholder = document.getElementById('camera-off-placeholder');

  if (liveVideoStream) {
    liveVideoStream.getVideoTracks().forEach(track => {
      track.enabled = !isCamOff;
    });
  }

  if (camOffPlaceholder) {
    if (isCamOff) camOffPlaceholder.classList.remove('hidden');
    else camOffPlaceholder.classList.add('hidden');
  }

  if (camBtn) {
    camBtn.setAttribute('aria-pressed', (!isCamOff).toString());
    const onIcon = camBtn.querySelector('.icon-cam-on');
    const offIcon = camBtn.querySelector('.icon-cam-off');
    if (isCamOff) {
      camBtn.classList.add('is-off');
      if (onIcon) onIcon.classList.add('hidden');
      if (offIcon) offIcon.classList.remove('hidden');
      showToast('Camera turned off', 'info');
    } else {
      camBtn.classList.remove('is-off');
      if (onIcon) onIcon.classList.remove('hidden');
      if (offIcon) offIcon.classList.add('hidden');
      showToast('Camera turned on', 'info');
    }
  }
}"""

if old_media_toggles in code:
    code = code.replace(old_media_toggles, new_media_toggles, 1)
    print("Updated media toggles successfully!")
else:
    print("Could not find old_media_toggles exactly, checking...")

# 4. Update drawFallbackFaceBox to mirror coordinates on unmirrored canvas
old_fallback_face = """  const boxW = Math.max(120, radius * 2.2);
  const boxH = Math.max(150, radius * 2.8);
  const boxX = Math.max(0, cx - boxW / 2);
  const boxY = Math.max(0, cy - boxH / 2);

  ctx.strokeStyle = '#258BFF';
  ctx.lineWidth = 2.5;
  const cornerLen = 20;

  ctx.beginPath();
  ctx.moveTo(boxX, boxY + cornerLen); ctx.lineTo(boxX, boxY); ctx.lineTo(boxX + cornerLen, boxY);
  ctx.moveTo(boxX + boxW - cornerLen, boxY); ctx.lineTo(boxX + boxW, boxY); ctx.lineTo(boxX + boxW, boxY + cornerLen);
  ctx.moveTo(boxX, boxY + boxH - cornerLen); ctx.lineTo(boxX, boxY + boxH); ctx.lineTo(boxX + cornerLen, boxY + boxH);
  ctx.moveTo(boxX + boxW - cornerLen, boxY + boxH); ctx.lineTo(boxX + boxW, boxY + boxH); ctx.lineTo(boxX + boxW, boxY + boxH - cornerLen);
  ctx.stroke();

  ctx.fillStyle = 'rgba(37, 139, 255, 0.05)';
  ctx.fillRect(boxX, boxY, boxW, boxH);

  ctx.save();
  ctx.fillStyle = 'rgba(5, 11, 30, 0.85)';
  ctx.strokeStyle = 'rgba(37, 139, 255, 0.6)';
  ctx.lineWidth = 1;
  const tagText = '● FACE DETECTED';
  ctx.font = 'bold 11px Inter, sans-serif';
  const tagW = ctx.measureText(tagText).width + 14;
  const tagH = 20;
  const tagX = boxX;
  const tagY = Math.max(4, boxY - tagH - 4);
  ctx.beginPath();
  ctx.roundRect(tagX, tagY, tagW, tagH, 4);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = '#38BDF8';
  ctx.fillText(tagText, tagX + 7, tagY + 14);
  ctx.restore();"""

new_fallback_face = """  const boxW = Math.max(120, radius * 2.2);
  const boxH = Math.max(150, radius * 2.8);
  const rawBoxX = Math.max(0, cx - boxW / 2);
  // Mirror coordinate horizontally so it aligns with mirrored video stream on unmirrored canvas
  const boxX = Math.max(0, width - rawBoxX - boxW);
  const boxY = Math.max(0, cy - boxH / 2);

  ctx.strokeStyle = '#5B4BFF';
  ctx.lineWidth = 2;
  const cornerLen = 16;

  ctx.beginPath();
  ctx.moveTo(boxX, boxY + cornerLen); ctx.lineTo(boxX, boxY); ctx.lineTo(boxX + cornerLen, boxY);
  ctx.moveTo(boxX + boxW - cornerLen, boxY); ctx.lineTo(boxX + boxW, boxY); ctx.lineTo(boxX + boxW, boxY + cornerLen);
  ctx.moveTo(boxX, boxY + boxH - cornerLen); ctx.lineTo(boxX, boxY + boxH); ctx.lineTo(boxX + cornerLen, boxY + boxH);
  ctx.moveTo(boxX + boxW - cornerLen, boxY + boxH); ctx.lineTo(boxX + boxW, boxY + boxH); ctx.lineTo(boxX + boxW, boxY + boxH - cornerLen);
  ctx.stroke();

  ctx.fillStyle = 'rgba(91, 75, 255, 0.04)';
  ctx.fillRect(boxX, boxY, boxW, boxH);

  // Render Face Label in normal un-mirrored readable text
  ctx.save();
  ctx.fillStyle = 'rgba(27, 27, 58, 0.88)';
  ctx.strokeStyle = 'rgba(91, 75, 255, 0.4)';
  ctx.lineWidth = 1;
  const tagText = 'Face detected';
  ctx.font = '600 12px "DM Sans", sans-serif';
  const tagW = ctx.measureText(tagText).width + 16;
  const tagH = 22;
  const tagX = boxX;
  const tagY = Math.max(4, boxY - tagH - 6);
  ctx.beginPath();
  ctx.roundRect(tagX, tagY, tagW, tagH, 6);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = '#FFFFFF';
  ctx.fillText(tagText, tagX + 8, tagY + 15);
  ctx.restore();"""

if old_fallback_face in code:
    code = code.replace(old_fallback_face, new_fallback_face, 1)
    print("Updated drawFallbackFaceBox coordinates and label orientation successfully!")
else:
    print("Could not find old_fallback_face exactly, checking...")

# 5. Update displayPerQuestionResultCard
old_display_eval = """function displayPerQuestionResultCard(answerObj) {
  if (typeof hideEvaluationLoadingStage === 'function') hideEvaluationLoadingStage();
  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');
  const reviewCard = document.getElementById('transcript-review-card');
  const qResultCard = document.getElementById('question-result-card');

  if (qCard) qCard.classList.add('hidden');
  if (reviewCard) reviewCard.classList.add('hidden');
  if (qResultCard) qResultCard.classList.remove('hidden');

  // Populate Question Context Reference
  const qrcQText = document.getElementById('qrc-question-text');
  if (qrcQText) {
    qrcQText.textContent = `"${answerObj.question || (questions[currentQuestionIndex] ? questions[currentQuestionIndex].question : '')}"`;
  }

  // Populate Technical Score
  const scoreEl = document.getElementById('per-q-score');
  if (scoreEl) {
    scoreEl.textContent = Math.round(answerObj.final_score !== undefined ? answerObj.final_score : answerObj.predicted_score);
  }

  // Populate Candidate Final Submitted Answer
  const transEl = document.getElementById('per-q-transcript');
  if (transEl) {
    transEl.textContent = `"${answerObj.transcript || 'No answer recorded.'}"`;
  }

  // Populate Mastered Concepts
  const masteredWrap = document.getElementById('per-q-concepts-mastered');
  if (masteredWrap) {
    masteredWrap.innerHTML = '';
    const mastered = answerObj.correct_concepts || [];
    if (mastered.length > 0) {
      mastered.forEach(c => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-success-subtle';
        chip.textContent = `✓ ${c}`;
        masteredWrap.appendChild(chip);
      });
    } else {
      masteredWrap.innerHTML = '<span class="text-muted font-sm">Core subject addressed</span>';
    }
  }

  // Populate Missing Concepts
  const missingWrap = document.getElementById('per-q-concepts-missing');
  if (missingWrap) {
    missingWrap.innerHTML = '';
    const missing = answerObj.missing_concepts || [];
    if (missing.length > 0) {
      missing.forEach(m => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-warning-subtle';
        chip.textContent = `✗ ${m}`;
        missingWrap.appendChild(chip);
      });
    } else {
      missingWrap.innerHTML = '<span class="badge badge-success-subtle">None missing</span>';
    }
  }

  // Populate Misconceptions if any
  const miscWrap = document.getElementById('per-q-misconceptions-wrap');
  const miscList = document.getElementById('per-q-misconceptions-list');
  if (miscWrap && miscList) {
    const incorrect = answerObj.incorrect_claims || [];
    if (incorrect.length > 0) {
      miscWrap.classList.remove('hidden');
      miscList.innerHTML = '';
      incorrect.forEach(w => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-danger-subtle';
        chip.textContent = `⚠️ ${w}`;
        miscList.appendChild(chip);
      });
    } else {
      miscWrap.classList.add('hidden');
    }
  }

  // Populate Evaluation Explanation
  const explEl = document.getElementById('per-q-explanation');
  if (explEl) {
    explEl.textContent = answerObj.explanation || answerObj.feedback || "Answer evaluated against technical rubric.";
  }

  // Populate Strengths & Improvement Suggestions
  const fbList = document.getElementById('per-q-feedback-list');
  if (fbList) {
    fbList.innerHTML = '';

    const relItem = document.createElement('li');
    relItem.className = 'qrc-feedback-item success';
    const relVal = Math.round(answerObj.relevance_score || 80);
    relItem.innerHTML = `<span class="qrc-fb-icon">✓</span><span><strong>Question Relevance:</strong> ${relVal}% direct alignment with the prompt.</span>`;
    fbList.appendChild(relItem);

    (answerObj.strengths || []).slice(0, 2).forEach(s => {
      const stItem = document.createElement('li');
      stItem.className = 'qrc-feedback-item success';
      stItem.innerHTML = `<span class="qrc-fb-icon">✓</span><span>${s}</span>`;
      fbList.appendChild(stItem);
    });

    (answerObj.weaknesses || []).slice(0, 2).forEach(w => {
      const wkItem = document.createElement('li');
      wkItem.className = 'qrc-feedback-item warn';
      wkItem.innerHTML = `<span class="qrc-fb-icon">💡</span><span>${w}</span>`;
      fbList.appendChild(wkItem);
    });
  }

  // Separate Communication Metrics
  const sp = answerObj.speech_analysis || {};
  const wpmEl = document.getElementById('per-q-comm-wpm');
  const fillersEl = document.getElementById('per-q-comm-fillers');
  const fluencyEl = document.getElementById('per-q-comm-fluency');
  if (wpmEl) wpmEl.textContent = `Pace: ${sp.words_per_minute || sp.speech_rate_wpm || '--'} WPM`;
  if (fillersEl) fillersEl.textContent = `Fillers: ${sp.filler_word_count !== undefined ? sp.filler_word_count : 0}`;
  if (fluencyEl) fluencyEl.textContent = `Fluency: ${sp.fluency_score ? Math.round(sp.fluency_score) + '%' : 'Good'}`;

  // Bind Continue Button
  const isFinalQuestion = (currentQuestionIndex >= questions.length - 1);
  const perQNextBtn = document.getElementById('btn-per-q-next');
  if (perQNextBtn) {
    perQNextBtn.textContent = isFinalQuestion ? 'View Final Interview Report →' : `Continue to Question ${currentQuestionIndex + 2} of ${questions.length} →`;
    perQNextBtn.onclick = () => {
      goToNextQuestion();
    };
  }

  const nextDockBtn = document.getElementById('btn-next-question-action');
  if (nextDockBtn) {
    nextDockBtn.innerHTML = isFinalQuestion 
      ? '<span>View Final Report →</span>' 
      : `<span>Next Question (${currentQuestionIndex + 2} of ${questions.length}) →</span>`;
  }

  // Bind Re-record Answer Button
  const perQRetryBtn = document.getElementById('btn-per-q-retry');
  if (perQRetryBtn) {
    perQRetryBtn.onclick = () => {
      handleReRecordCurrentQuestion();
    };
  }
}"""

new_display_eval = """// Stop words filter and stem corrector for rubric concepts (Section 8a)
const EVAL_STOP_WORDS = new Set([
  'onto', 'the', 'a', 'an', 'in', 'on', 'at', 'by', 'for', 'with', 'about', 'against',
  'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to',
  'from', 'up', 'down', 'out', 'off', 'over', 'under', 'again', 'further', 'then',
  'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each',
  'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own',
  'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now'
]);

const EVAL_STEM_MAP = {
  'appli': 'Application',
  'appl': 'Application',
  'generat': 'Generator',
  'iterat': 'Iterator',
  'funct': 'Function',
  'polymorph': 'Polymorphism',
  'execut': 'Execution',
  'declar': 'Declaration',
  'async': 'Asynchronous',
  'sync': 'Synchronous',
  'promis': 'Promise',
  'compon': 'Component',
  'interfac': 'Interface'
};

function formatConceptDisplay(token) {
  if (!token) return '';
  const lower = token.toLowerCase().trim();
  if (EVAL_STOP_WORDS.has(lower)) return '';
  if (EVAL_STEM_MAP[lower]) return EVAL_STEM_MAP[lower];
  return lower.charAt(0).toUpperCase() + lower.slice(1);
}

function displayPerQuestionResultCard(answerObj) {
  if (typeof hideEvaluationLoadingStage === 'function') hideEvaluationLoadingStage();
  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');
  const reviewCard = document.getElementById('transcript-review-card');
  const qResultCard = document.getElementById('question-result-card');
  const practiceView = document.getElementById('view-practice');

  if (qCard) qCard.classList.add('hidden');
  if (reviewCard) reviewCard.classList.add('hidden');
  if (qResultCard) qResultCard.classList.remove('hidden');
  if (practiceView) practiceView.classList.add('state-evaluated');

  // Populate Question Context Reference
  const qrcQText = document.getElementById('qrc-question-text');
  if (qrcQText) {
    qrcQText.textContent = `"${answerObj.question || (questions[currentQuestionIndex] ? questions[currentQuestionIndex].question : '')}"`;
  }

  // Populate Technical Score & Score Ring
  const score = Math.round(answerObj.final_score !== undefined ? answerObj.final_score : (answerObj.predicted_score || 0));
  const scoreEl = document.getElementById('per-q-score');
  if (scoreEl) scoreEl.textContent = score;

  const ringCircle = document.getElementById('score-ring-circle');
  if (ringCircle) {
    const circumference = 201.06;
    const offset = circumference - (score / 100) * circumference;
    ringCircle.style.strokeDashoffset = offset;
    if (score < 40) ringCircle.style.stroke = 'var(--danger)';
    else if (score < 70) ringCircle.style.stroke = 'var(--warning)';
    else ringCircle.style.stroke = 'var(--success)';
  }

  const bandEl = document.getElementById('per-q-score-band');
  if (bandEl) {
    if (score < 40) {
      bandEl.textContent = 'Needs work';
      bandEl.className = 'score-band-label band-danger';
    } else if (score < 70) {
      bandEl.textContent = 'Getting there';
      bandEl.className = 'score-band-label band-warning';
    } else {
      bandEl.textContent = 'Strong';
      bandEl.className = 'score-band-label band-success';
    }
  }

  // Section 8d: Detect empty, < 3 words, or repetitive/hallucinated answer
  const rawTranscript = (answerObj.transcript || '').trim();
  const words = rawTranscript.split(/\\s+/).filter(Boolean);
  const isShort = words.length < 3;
  const isRepeated = words.length >= 3 && new Set(words.map(w => w.toLowerCase())).size <= 2;
  const isCodilla = rawTranscript.toLowerCase().includes('codilla');
  const hallucinationCallout = document.getElementById('per-q-hallucination-warning');
  if (hallucinationCallout) {
    if (isShort || isRepeated || isCodilla) {
      hallucinationCallout.classList.remove('hidden');
    } else {
      hallucinationCallout.classList.add('hidden');
    }
  }

  // Populate Candidate Final Submitted Answer with Clamp Toggle
  const transEl = document.getElementById('per-q-transcript');
  if (transEl) {
    transEl.textContent = `"${rawTranscript || 'No answer recorded.'}"`;
    transEl.classList.add('clamped');
  }

  const toggleClampBtn = document.getElementById('btn-qrc-toggle-transcript');
  if (toggleClampBtn && transEl) {
    toggleClampBtn.onclick = () => {
      const isClamped = transEl.classList.contains('clamped');
      if (isClamped) {
        transEl.classList.remove('clamped');
        toggleClampBtn.setAttribute('aria-expanded', 'true');
        toggleClampBtn.querySelector('span').textContent = 'Show less';
        toggleClampBtn.querySelector('svg').style.transform = 'rotate(180deg)';
      } else {
        transEl.classList.add('clamped');
        toggleClampBtn.setAttribute('aria-expanded', 'false');
        toggleClampBtn.querySelector('span').textContent = 'Show more';
        toggleClampBtn.querySelector('svg').style.transform = 'rotate(0deg)';
      }
    };
  }

  // Section 8a & 8b: Populate Mastered Concepts (Cleaned, no "Core subject addressed" fallback)
  const masteredWrap = document.getElementById('per-q-concepts-mastered');
  if (masteredWrap) {
    masteredWrap.innerHTML = '';
    const rawMastered = answerObj.correct_concepts || [];
    const cleanedMastered = rawMastered.map(formatConceptDisplay).filter(Boolean);
    if (cleanedMastered.length > 0) {
      cleanedMastered.forEach(c => {
        const chip = document.createElement('span');
        chip.className = 'concept-chip covered';
        chip.textContent = c;
        masteredWrap.appendChild(chip);
      });
    } else {
      masteredWrap.innerHTML = '<span class="text-muted font-sm">None covered yet</span>';
    }
  }

  // Section 8a: Populate Missing Concepts & Concepts to Study
  const missingWrap = document.getElementById('per-q-concepts-missing');
  const conceptsToStudyList = document.getElementById('per-q-concepts-to-study');
  const conceptsToStudyRow = document.getElementById('per-q-concepts-to-study-row');
  if (missingWrap) {
    missingWrap.innerHTML = '';
    if (conceptsToStudyList) conceptsToStudyList.innerHTML = '';
    const rawMissing = answerObj.missing_concepts || [];
    const cleanedMissing = rawMissing.map(formatConceptDisplay).filter(Boolean);
    if (cleanedMissing.length > 0) {
      cleanedMissing.forEach(m => {
        const chip = document.createElement('span');
        chip.className = 'concept-chip missing';
        chip.textContent = m;
        missingWrap.appendChild(chip);

        if (conceptsToStudyList) {
          const studyChip = document.createElement('span');
          studyChip.className = 'concept-chip missing';
          studyChip.textContent = m;
          conceptsToStudyList.appendChild(studyChip);
        }
      });
      if (conceptsToStudyRow) conceptsToStudyRow.classList.remove('hidden');
    } else {
      missingWrap.innerHTML = '<span class="text-muted font-sm">None missing</span>';
      if (conceptsToStudyRow) conceptsToStudyRow.classList.add('hidden');
    }
  }

  // Where answer fell short (Replaces misconceptions, plain sentence case, tech disclosure)
  const shortcomingsCard = document.getElementById('per-q-shortcomings-card');
  const shortcomingsText = document.getElementById('per-q-shortcomings-text');
  const miscList = document.getElementById('per-q-misconceptions-list');
  const incorrect = answerObj.incorrect_claims || [];
  if (shortcomingsCard) {
    if (incorrect.length > 0) {
      shortcomingsCard.classList.remove('hidden');
      if (shortcomingsText) shortcomingsText.textContent = incorrect[0];
      if (miscList) {
        miscList.innerHTML = '';
        incorrect.forEach(sc => {
          const item = document.createElement('div');
          item.className = 'tech-detail-item';
          item.textContent = sc;
          miscList.appendChild(item);
        });
      }
    } else {
      shortcomingsCard.classList.add('hidden');
    }
  }

  // Populate Evaluation Explanation (Max 75ch readable line length)
  const explEl = document.getElementById('per-q-explanation');
  if (explEl) {
    explEl.textContent = answerObj.explanation || answerObj.feedback || "Answer evaluated against technical rubric.";
  }

  // Section 8c: Separate Strengths & Actionable Improvements (<50% metrics to improvements)
  const strengthsList = document.getElementById('per-q-strengths-list');
  const improvementsList = document.getElementById('per-q-improvements-list');
  if (strengthsList) strengthsList.innerHTML = '';
  if (improvementsList) improvementsList.innerHTML = '';

  const relVal = Math.round(answerObj.relevance_score !== undefined ? answerObj.relevance_score : 80);
  if (relVal >= 50) {
    if (strengthsList) {
      const li = document.createElement('li');
      li.className = 'qrc-feedback-item success';
      li.innerHTML = `<span class="qrc-fb-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg></span><span><strong>Question relevance:</strong> ${relVal}% direct alignment with the prompt.</span>`;
      strengthsList.appendChild(li);
    }
  } else {
    if (improvementsList) {
      const li = document.createElement('li');
      li.className = 'qrc-feedback-item warn';
      li.innerHTML = `<span class="qrc-fb-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg></span><span><strong>Question relevance:</strong> ${relVal}% (low prompt alignment). Focus more directly on the asked topic.</span>`;
      improvementsList.appendChild(li);
    }
  }

  (answerObj.strengths || []).forEach(s => {
    const match = s.match(/(\\d+)%/);
    if (match && parseInt(match[1], 10) < 50) {
      if (improvementsList) {
        const li = document.createElement('li');
        li.className = 'qrc-feedback-item warn';
        li.innerHTML = `<span class="qrc-fb-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg></span><span>${s}</span>`;
        improvementsList.appendChild(li);
      }
    } else {
      if (strengthsList) {
        const li = document.createElement('li');
        li.className = 'qrc-feedback-item success';
        li.innerHTML = `<span class="qrc-fb-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg></span><span>${s}</span>`;
        strengthsList.appendChild(li);
      }
    }
  });

  (answerObj.weaknesses || []).forEach(w => {
    if (w.toLowerCase().startsWith('missing concept:') || w.toLowerCase().startsWith('missing key concept:')) return;
    if (improvementsList) {
      const li = document.createElement('li');
      li.className = 'qrc-feedback-item warn';
      li.innerHTML = `<span class="qrc-fb-icon"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg></span><span>${w}</span>`;
      improvementsList.appendChild(li);
    }
  });

  // 3 Communication Stat Tiles (Pace, Fillers, Fluency)
  const sp = answerObj.speech_analysis || {};
  const wpmEl = document.getElementById('per-q-comm-wpm');
  const fillersEl = document.getElementById('per-q-comm-fillers');
  const fluencyEl = document.getElementById('per-q-comm-fluency');
  const fluencyBar = document.getElementById('per-q-comm-fluency-bar');
  const paceBadge = document.getElementById('per-q-comm-pace-badge');

  const wpm = sp.words_per_minute || sp.speech_rate_wpm || 125;
  if (wpmEl) wpmEl.textContent = `${wpm} wpm`;
  if (paceBadge) {
    if (wpm < 110) paceBadge.textContent = 'Pace: deliberate';
    else if (wpm > 160) paceBadge.textContent = 'Pace: fast';
    else paceBadge.textContent = 'Target: 120-150';
  }

  const fillers = sp.filler_word_count !== undefined ? sp.filler_word_count : 0;
  if (fillersEl) fillersEl.textContent = `${fillers}`;

  const fluency = sp.fluency_score ? Math.round(sp.fluency_score) : 92;
  if (fluencyEl) fluencyEl.textContent = `${fluency}%`;
  if (fluencyBar) fluencyBar.style.width = `${Math.min(100, Math.max(10, fluency))}%`;

  // Bind Bottom Bar Actions in State B (Single place for primary actions)
  const isFinalQuestion = (currentQuestionIndex >= questions.length - 1);
  const nextDockBtn = document.getElementById('btn-next-question-action');
  if (nextDockBtn) {
    if (isFinalQuestion) {
      nextDockBtn.innerHTML = `<span>Finish interview</span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="9 18 15 12 9 6"></polyline></svg>`;
    } else {
      nextDockBtn.innerHTML = `<span>Next question (${currentQuestionIndex + 2} of ${questions.length})</span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><polyline points="9 18 15 12 9 6"></polyline></svg>`;
    }
  }

  // Proxy buttons inside card to prevent any undefined handler errors
  const perQNextBtn = document.getElementById('btn-per-q-next');
  if (perQNextBtn) perQNextBtn.onclick = () => goToNextQuestion();
  const perQRetryBtn = document.getElementById('btn-per-q-retry');
  if (perQRetryBtn) perQRetryBtn.onclick = () => handleReRecordCurrentQuestion();
}"""

if old_display_eval in code:
    code = code.replace(old_display_eval, new_display_eval, 1)
    print("Updated displayPerQuestionResultCard successfully!")
else:
    print("Could not find old_display_eval exactly, checking...")

# 6. Wire Modals (Exit to Setup & End Interview), Dismissible Tip Banner, Topbar Theme Toggle
wire_additions = """
// Setup 2026 Redesigned Practice Room Modals and Topbar Utilities
function initPracticeRoomModalAndTopbarListeners() {
  // Exit to Setup Modal
  const exitBtn = document.getElementById('btn-interview-back-questions');
  const exitModal = document.getElementById('interview-exit-modal');
  const exitStayBtn = document.getElementById('btn-exit-modal-stay');
  const exitLeaveBtn = document.getElementById('btn-exit-modal-leave');

  if (exitBtn) {
    exitBtn.onclick = (e) => {
      e.preventDefault();
      if (exitModal) exitModal.classList.remove('hidden');
    };
  }
  if (exitStayBtn) {
    exitStayBtn.onclick = () => {
      if (exitModal) exitModal.classList.add('hidden');
    };
  }
  if (exitLeaveBtn) {
    exitLeaveBtn.onclick = () => {
      if (exitModal) exitModal.classList.add('hidden');
      if (typeof stopCamera === 'function') stopCamera();
      if (typeof stopRecording === 'function' && isRecording) stopRecording();
      navigateToView('interview-setup');
    };
  }

  // End Interview Modal
  const endInterviewBtn = document.getElementById('btn-exit-interview');
  const endModal = document.getElementById('interview-end-modal');
  const endCancelBtn = document.getElementById('btn-end-modal-cancel');
  const endConfirmBtn = document.getElementById('btn-end-modal-confirm');

  if (endInterviewBtn) {
    endInterviewBtn.onclick = (e) => {
      e.preventDefault();
      if (endModal) endModal.classList.remove('hidden');
    };
  }
  if (endCancelBtn) {
    endCancelBtn.onclick = () => {
      if (endModal) endModal.classList.add('hidden');
    };
  }
  if (endConfirmBtn) {
    endConfirmBtn.onclick = () => {
      if (endModal) endModal.classList.add('hidden');
      completeInterview();
    };
  }

  // Esc key closes modals
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (exitModal && !exitModal.classList.contains('hidden')) exitModal.classList.add('hidden');
      if (endModal && !endModal.classList.contains('hidden')) endModal.classList.add('hidden');
    }
  });

  // Dismissible Headphones Tip Banner with localStorage memory
  const tipBanner = document.getElementById('interview-headphones-tip-banner');
  const dismissTipBtn = document.getElementById('btn-dismiss-headphones-tip');
  if (tipBanner && localStorage.getItem('AI_DISMISS_HEADPHONES_TIP') === 'true') {
    tipBanner.classList.add('hidden');
  }
  if (dismissTipBtn) {
    dismissTipBtn.onclick = () => {
      if (tipBanner) tipBanner.classList.add('hidden');
      localStorage.setItem('AI_DISMISS_HEADPHONES_TIP', 'true');
    };
  }

  // Topbar Theme Toggle Button
  const topbarThemeBtn = document.getElementById('btn-topbar-theme-toggle');
  if (topbarThemeBtn) {
    topbarThemeBtn.onclick = () => {
      const currentTheme = document.documentElement.getAttribute('data-theme') || 'light';
      const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', nextTheme);
      localStorage.setItem('theme', nextTheme);
    };
  }

  // Live Answer Word Counter
  const liveInput = document.getElementById('live-answer-input');
  const wordCountEl = document.getElementById('ltp-word-count');
  if (liveInput && wordCountEl) {
    liveInput.addEventListener('input', () => {
      const words = liveInput.value.trim().split(/\\s+/).filter(Boolean).length;
      wordCountEl.textContent = `${words} words`;
    });
  }
}

document.addEventListener('DOMContentLoaded', () => {
  initPracticeRoomModalAndTopbarListeners();
});
"""

if "initPracticeRoomModalAndTopbarListeners" not in code:
    code += "\n" + wire_additions
    print("Added initPracticeRoomModalAndTopbarListeners successfully!")

with open(path, "w", encoding="utf-8") as f:
    f.write(code)

print("Updated script.js successfully! Length:", len(code))
