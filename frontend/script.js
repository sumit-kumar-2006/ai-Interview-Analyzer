/**
 * AI Interview Analyzer - Core JavaScript Engine
 * Plain ES6+ | Commercial SaaS Quality | Multi-Question Session State
 */

// ==========================================================================
// 1. QUESTION DATASET (5 Technical Questions)
// ==========================================================================

const QUESTIONS = [
  {
    id: 100,
    question: "Explain what a generator function is in JavaScript.",
    category: "Frontend & Web Development",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Frontend & Web Development Track"
  },
  {
    id: 1,
    question: "What is polymorphism in object oriented programming?",
    category: "OOP & Design Patterns",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 2,
    question: "What is inheritance in object oriented programming and how does it promote code reuse?",
    category: "OOP & Design Patterns",
    difficulty: "Easy",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 3,
    question: "What are the core principles and HTTP methods of a RESTful API?",
    category: "REST API & Web",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 4,
    question: "What is database normalization and why is Third Normal Form (3NF) important?",
    category: "Database Systems",
    difficulty: "Hard",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 5,
    question: "What is the difference between SQL JOIN and UNION?",
    category: "Database Systems",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 6,
    question: "What is the difference between a process and a thread in an operating system?",
    category: "Operating Systems",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 7,
    question: "What is the difference between an Array and a Linked List in data structures?",
    category: "Data Structures & Algorithms",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 8,
    question: "What is the difference between IaaS (Infrastructure as a Service) and PaaS (Platform as a Service) in Cloud computing?",
    category: "Cloud Computing",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 9,
    question: "What is the difference between horizontal scaling and vertical scaling in system design?",
    category: "System Design",
    difficulty: "Hard",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  },
  {
    id: 10,
    question: "What is the difference between an abstract class and an interface?",
    category: "OOP & Design Patterns",
    difficulty: "Medium",
    targetTime: "45-90 sec",
    track: "Technical Interview"
  }
];

const UI_STATES = {
  IDLE: 'state-idle',
  RECORDING: 'state-recording',
  REVIEW: 'state-review',
  SAVED: 'state-saved',
  RECORDED: 'state-recorded',
  PROCESSING: 'state-processing',
  ERROR: 'state-error'
};

const API_BASE_URL = (window.location.port === '8000') 
  ? `${window.location.origin.replace(/\/$/, '')}/api`
  : (window.location.hostname === 'localhost' ? 'http://localhost:8000/api' : 'http://127.0.0.1:8000/api');
const STORAGE_KEY_HISTORY = 'ai_interview_history';
const STORAGE_KEY_THEME = 'ai_interview_theme';
const STORAGE_KEY_TOKEN = 'ai_interview_token';
const STORAGE_KEY_USER = 'ai_interview_user';

let authToken = localStorage.getItem(STORAGE_KEY_TOKEN) || null;
let currentUser = null;
let userProfile = null;
try {
  const rawUser = localStorage.getItem(STORAGE_KEY_USER);
  if (rawUser) currentUser = JSON.parse(rawUser);
} catch (e) {
  currentUser = null;
}

function getAuthHeaders() {
  const headers = { 'Content-Type': 'application/json' };
  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }
  return headers;
}

function handleSessionExpired() {
  authToken = null;
  currentUser = null;
  try {
    localStorage.removeItem(STORAGE_KEY_TOKEN);
    localStorage.removeItem(STORAGE_KEY_USER);
  } catch (e) {}
  updateAuthUI();
  showToast('Your session has expired. Please sign in again.', 'warning');
  if (typeof showAuthModal === 'function') {
    showAuthModal('login');
  }
}

function setButtonLoading(btn, isLoading, loadingText = 'Processing...') {
  if (!btn) return;
  if (isLoading) {
    if (!btn.dataset.origHtml) btn.dataset.origHtml = btn.innerHTML;
    btn.disabled = true;
    btn.classList.add('btn-loading');
    btn.innerHTML = `<span class="spinner" style="display:inline-block;width:14px;height:14px;border:2px solid currentColor;border-top-color:transparent;border-radius:50%;animation:spin 0.8s linear infinite;margin-right:6px;vertical-align:middle;"></span><span>${loadingText}</span>`;
  } else {
    btn.disabled = false;
    btn.classList.remove('btn-loading');
    if (btn.dataset.origHtml) {
      btn.innerHTML = btn.dataset.origHtml;
      delete btn.dataset.origHtml;
    }
  }
}

async function authFetch(url, options = {}) {
  const headers = options.headers || {};
  if (authToken && !headers['Authorization'] && !headers['authorization']) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }
  if (!headers['Content-Type'] && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  options.headers = headers;

  try {
    const res = await fetch(url, options);
    if (res.status === 401) {
      handleSessionExpired();
    }
    return res;
  } catch (err) {
    if (typeof navigator !== 'undefined' && !navigator.onLine) {
      showToast('Network error: You appear to be offline. Please check your connection.', 'error');
    } else {
      showToast('Network error: Unable to connect to backend server. Please retry.', 'error');
    }
    throw err;
  }
}

// ==========================================================================
// 2. INTERVIEW SESSION STATE
// ==========================================================================

let currentQuestionIndex = 0;
let questions = [];
let answers = []; // Stores answer object for each question
let isProcessing = false;
let sessionComplete = false;
let interviewStartTime = null;
let currentUploadedResume = null;
let intendedViewAfterLogin = 'dashboard';
let lastSavedInterviewId = null;
let lastCompletedInterviewPayload = null;

// Draft and Retry Tracking State
let currentDraftTranscript = '';
let currentDraftAudioBlob = null;
let currentDraftSpeechAnalysis = null;
let currentQuestionAttempt = 1;

let visualSession = {
  totalSamples: 0,
  faceDetectedSamples: 0,
  faceMissingSamples: 0,
  lookingAtCameraSamples: 0,
  lookingAwaySamples: 0,
  headOrientationCounts: { center: 0, left: 0, right: 0, up: 0, down: 0 },
  expressionCounts: { neutral: 0, speaking: 0, expressive: 0 },
  multipleFaceEvents: 0
};
let cvSamplingIntervalId = null;
let sampleCanvas = null;
let cameraAvailable = false;
let faceMeshInstance = null;
let isMediaPipeReady = false;
let consecutiveMissingFrames = 0;
let liveVideoStream = null;
let continuousCvIntervalId = null;

let isRecordingAudio = false;
let cameraState = 'idle'; // 'idle', 'requesting', 'active', 'denied', 'unavailable', 'error'
let visualState = {
  cameraStatus: 'idle',
  faceStatus: 'analyzing',
  presence: 'analyzing',
  headPose: 'unknown',
  attention: 'insufficient_data',
  faceDetected: null,
  mediaPipeReady: false,
  streamActive: false,
  missingFrameCount: 0
};

let poseHistory = [];
let previousAttentionState = 'LOOKING AT CAMERA';

function getSmoothedHeadPose(rawPose) {
  poseHistory.push(rawPose);
  if (poseHistory.length > 5) poseHistory.shift();

  const counts = {};
  poseHistory.forEach(p => { counts[p] = (counts[p] || 0) + 1; });
  let maxCount = 0;
  let majorityPose = rawPose;
  for (const p in counts) {
    if (counts[p] > maxCount) {
      maxCount = counts[p];
      majorityPose = p;
    }
  }
  return majorityPose;
}

let isProcessingFrame = false;

function stopCamera() {
  if (liveVideoStream) {
    try {
      liveVideoStream.getTracks().forEach(track => track.stop());
    } catch (e) {
      console.warn('Track stop catch:', e);
    }
    liveVideoStream = null;
  }

  const videoEl = document.getElementById('live-camera-video') || document.getElementById('live-webcam-video');
  if (videoEl) {
    videoEl.srcObject = null;
  }

  const activeBadge = document.getElementById('video-active-badge');
  if (activeBadge) {
    activeBadge.innerHTML = '<span class="pulse-dot-red"></span><span>OFFLINE</span>';
  }
  const videoMicText = document.getElementById('video-mic-text');
  if (videoMicText) {
    videoMicText.textContent = '● Camera offline';
  }

  stopFaceMeshProcessing();
  cameraState = 'idle';
  cameraAvailable = false;
}

let lastBeepTime = 0;
let lastFaceMissingAlertTime = 0;
let lastLookingAwayAlertTime = 0;
let consecutiveLookingAwayFrames = 0;
let availableVoices = [];

// Load system SpeechSynthesis voices
function loadAvailableVoices() {
  if ('speechSynthesis' in window) {
    availableVoices = window.speechSynthesis.getVoices();
  }
}
if ('speechSynthesis' in window) {
  loadAvailableVoices();
  window.speechSynthesis.onvoiceschanged = loadAvailableVoices;
}

/**
 * Find the best friendly natural female voice available in the browser
 */
function getFriendlyFemaleVoice() {
  if (!availableVoices || availableVoices.length === 0) {
    if ('speechSynthesis' in window) availableVoices = window.speechSynthesis.getVoices();
  }
  const preferredFemaleNames = [
    'natural', 'female', 'zira', 'samantha', 'victoria', 'karen', 'jenny', 'aria',
    'google uk english female', 'google us english female', 'moira', 'tessa'
  ];

  for (const name of preferredFemaleNames) {
    const match = availableVoices.find(v => 
      v.name.toLowerCase().includes(name) || 
      (v.lang.startsWith('en') && v.name.toLowerCase().includes(name))
    );
    if (match) return match;
  }

  // Fallback to any English voice
  const enVoice = availableVoices.find(v => v.lang && v.lang.startsWith('en'));
  return enVoice || (availableVoices.length > 0 ? availableVoices[0] : null);
}

/**
 * Speaks question aloud in a friendly, clear, natural female voice
 */
function speakQuestionText(text) {
  if (!('speechSynthesis' in window) || !text) return;

  try {
    window.speechSynthesis.cancel(); // Stop any pending speech
    const utterance = new SpeechSynthesisUtterance(text);
    const femaleVoice = getFriendlyFemaleVoice();
    if (femaleVoice) utterance.voice = femaleVoice;

    utterance.rate = 0.92; // Calm, friendly, clear pacing
    utterance.pitch = 1.12; // Friendly, warm female tone
    utterance.volume = 1.0;

    window.speechSynthesis.speak(utterance);
  } catch (e) {
    console.warn('SpeechSynthesis speak error:', e);
  }
}

/**
 * Speaks brief coaching voice prompts (e.g. face missing / looking away)
 */
function speakAIVoicePrompt(message) {
  if (!('speechSynthesis' in window) || !message) return;
  // If user is actively recording answer, avoid voice overlapping into the mic
  if (isRecordingAudio) return;

  try {
    const utterance = new SpeechSynthesisUtterance(message);
    const femaleVoice = getFriendlyFemaleVoice();
    if (femaleVoice) utterance.voice = femaleVoice;

    utterance.rate = 0.96;
    utterance.pitch = 1.15;
    utterance.volume = 1.0;

    window.speechSynthesis.speak(utterance);
  } catch (e) {
    console.warn('Voice prompt error:', e);
  }
}

/**
 * Short gentle notification beep for attention alerts
 */
function playNotificationBeep() {
  try {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return;
    const ctx = new AudioContextClass();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(587.33, ctx.currentTime); // D5
    osc.frequency.exponentialRampToValueAtTime(880.0, ctx.currentTime + 0.12); // A5

    gain.gain.setValueAtTime(0.12, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.22);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start();
    osc.stop(ctx.currentTime + 0.22);
  } catch (e) {
    console.warn('Audio notification beep error:', e);
  }
}

/**
 * Trigger Face Missing Alert: Beep + Voice Prompt with Cooldown
 */
function triggerFaceMissingAlert() {
  const now = Date.now();
  if (now - lastFaceMissingAlertTime < 8000) return; // 8-second cooldown
  lastFaceMissingAlertTime = now;

  playNotificationBeep();
  setTimeout(() => {
    speakAIVoicePrompt('Face is not detected. Please look at the camera.');
  }, 250);
}

/**
 * Trigger Looking Away Alert: Beep + Voice Prompt with Cooldown
 */
function triggerLookingAwayAlert() {
  const now = Date.now();
  if (now - lastLookingAwayAlertTime < 9000) return; // 9-second cooldown
  lastLookingAwayAlertTime = now;

  playNotificationBeep();
  setTimeout(() => {
    speakAIVoicePrompt('Please look at the camera.');
  }, 250);
}

/**
 * Visual Face Tracking Overlay on Live Camera Viewport
 */
function clearFaceOverlayCanvas() {
  const canvas = document.getElementById('live-face-overlay-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }
}

function drawFaceTelemetryOverlay(results, videoEl) {
  const canvas = document.getElementById('live-face-overlay-canvas');
  if (!canvas || !videoEl) return;

  const width = videoEl.videoWidth || videoEl.clientWidth || 640;
  const height = videoEl.videoHeight || videoEl.clientHeight || 480;

  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }

  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, width, height);

  if (!results || !results.multiFaceLandmarks || results.multiFaceLandmarks.length === 0) {
    return;
  }

  results.multiFaceLandmarks.forEach((landmarks) => {
    let minX = 1, maxX = 0, minY = 1, maxY = 0;
    landmarks.forEach(pt => {
      if (pt.x < minX) minX = pt.x;
      if (pt.x > maxX) maxX = pt.x;
      if (pt.y < minY) minY = pt.y;
      if (pt.y > maxY) maxY = pt.y;
    });

    const padX = (maxX - minX) * 0.12;
    const padY = (maxY - minY) * 0.15;
    const boxX = Math.max(0, (minX - padX) * width);
    const boxY = Math.max(0, (minY - padY) * height);
    const boxW = Math.min(width - boxX, (maxX - minX + padX * 2) * width);
    const boxH = Math.min(height - boxY, (maxY - minY + padY * 2) * height);

    ctx.strokeStyle = '#258BFF';
    ctx.lineWidth = 2.5;
    const cornerLen = Math.min(24, boxW * 0.2);

    // Top-left
    ctx.beginPath();
    ctx.moveTo(boxX, boxY + cornerLen);
    ctx.lineTo(boxX, boxY);
    ctx.lineTo(boxX + cornerLen, boxY);
    ctx.stroke();

    // Top-right
    ctx.beginPath();
    ctx.moveTo(boxX + boxW - cornerLen, boxY);
    ctx.lineTo(boxX + boxW, boxY);
    ctx.lineTo(boxX + boxW, boxY + cornerLen);
    ctx.stroke();

    // Bottom-left
    ctx.beginPath();
    ctx.moveTo(boxX, boxY + boxH - cornerLen);
    ctx.lineTo(boxX, boxY + boxH);
    ctx.lineTo(boxX + cornerLen, boxY + boxH);
    ctx.stroke();

    // Bottom-right
    ctx.beginPath();
    ctx.moveTo(boxX + boxW - cornerLen, boxY + boxH);
    ctx.lineTo(boxX + boxW, boxY + boxH);
    ctx.lineTo(boxX + boxW, boxY + boxH - cornerLen);
    ctx.stroke();

    // Subtle face box boundary
    ctx.fillStyle = 'rgba(37, 139, 255, 0.05)';
    ctx.fillRect(boxX, boxY, boxW, boxH);

    // Eye reticles
    const leftEye = landmarks[33];
    const rightEye = landmarks[263];
    if (leftEye && rightEye) {
      ctx.fillStyle = '#10B981';
      ctx.beginPath();
      ctx.arc(leftEye.x * width, leftEye.y * height, 3, 0, Math.PI * 2);
      ctx.arc(rightEye.x * width, rightEye.y * height, 3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Badge tag: "● FACE TRACKED"
    ctx.save();
    ctx.fillStyle = 'rgba(5, 11, 30, 0.85)';
    ctx.strokeStyle = 'rgba(37, 139, 255, 0.6)';
    ctx.lineWidth = 1;
    const tagText = '● FACE TRACKED';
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
    ctx.restore();
  });
}

function drawFallbackFaceBox(cx, cy, radius, videoEl) {
  const canvas = document.getElementById('live-face-overlay-canvas');
  if (!canvas || !videoEl) return;
  const width = videoEl.videoWidth || videoEl.clientWidth || 640;
  const height = videoEl.videoHeight || videoEl.clientHeight || 480;
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, width, height);

  if (cx <= 0 || cy <= 0) return;

  const boxW = Math.max(120, radius * 2.2);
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
  ctx.restore();
}

function processMediaPipeLandmarks(results) {
  if (cameraState !== 'active' && cameraState !== 'requesting') return;

  const alertBanner = document.getElementById('face-alert-banner');
  const alertMsg = alertBanner ? alertBanner.querySelector('.alert-msg') : null;
  const videoFaceTag = document.getElementById('video-face-text');
  const videoCamTag = document.getElementById('video-pose-text') || document.getElementById('video-mic-text');
  const videoEl = document.getElementById('live-camera-video') || document.getElementById('live-webcam-video');

  if (!results || !results.multiFaceLandmarks || results.multiFaceLandmarks.length === 0) {
    clearFaceOverlayCanvas();
    consecutiveMissingFrames++;

    // When face is missing continuously for ~2.5s (5 frames)
    if (consecutiveMissingFrames >= 5) {
      if (alertBanner) {
        if (alertMsg) alertMsg.textContent = 'Please look directly at the camera';
        alertBanner.classList.remove('hidden');
      }
      triggerFaceMissingAlert();

      if (videoFaceTag) videoFaceTag.textContent = 'Face Not Detected';
      if (videoCamTag) videoCamTag.textContent = 'Head: Unknown';

      updateVisualStateUI({
        faceDetected: false,
        faceStatusText: null,
        presence: 'ABSENT',
        headPose: 'UNKNOWN',
        attention: 'INSUFFICIENT DATA'
      });
    }

    if (isRecordingAudio) {
      visualSession.totalSamples++;
      visualSession.faceMissingSamples++;
    }
    return;
  }

  consecutiveMissingFrames = 0;
  if (alertBanner && !alertBanner.classList.contains('hidden')) {
    alertBanner.classList.add('hidden');
  }

  // Handle Multiple Face Detection
  if (results.multiFaceLandmarks.length > 1) {
    if (isRecordingAudio) {
      visualSession.totalSamples++;
      visualSession.faceDetectedSamples++;
      visualSession.multipleFaceEvents++;
    }

    if (videoFaceTag) videoFaceTag.textContent = 'Multiple Faces';
    if (videoCamTag) videoCamTag.textContent = 'Head: Multiple';

    updateVisualStateUI({
      cameraStatus: 'active',
      faceDetected: true,
      faceStatusText: 'MULTIPLE FACES DETECTED',
      presence: 'PRESENT',
      headPose: 'CENTER',
      attention: 'LOOKING AT CAMERA'
    });
    return;
  }

  const landmarks = results.multiFaceLandmarks[0];

  if (isRecordingAudio) {
    visualSession.totalSamples++;
    visualSession.faceDetectedSamples++;
  }

  // 3D Facial Landmarks
  const nose = landmarks[1];
  const chin = landmarks[152];
  const leftEye = landmarks[33];
  const rightEye = landmarks[263];

  const midEyeX = (leftEye.x + rightEye.x) / 2;
  const midEyeY = (leftEye.y + rightEye.y) / 2;

  // 1. Head Pose Estimation (Yaw & Pitch)
  const distNoseLeft = Math.hypot(nose.x - leftEye.x, nose.y - leftEye.y);
  const distNoseRight = Math.hypot(nose.x - rightEye.x, nose.y - rightEye.y);
  const yawRatio = distNoseRight > 0 ? (distNoseLeft / distNoseRight) : 1.0;

  const upperVert = Math.abs(nose.y - midEyeY);
  const lowerVert = Math.abs(chin.y - nose.y);
  const pitchRatio = lowerVert > 0 ? (upperVert / lowerVert) : 0.5;

  let rawHeadPose = 'CENTER';

  if (yawRatio < 0.65) {
    rawHeadPose = 'LEFT';
  } else if (yawRatio > 1.55) {
    rawHeadPose = 'RIGHT';
  } else if (pitchRatio < 0.35) {
    rawHeadPose = 'UP';
  } else if (pitchRatio > 0.85) {
    rawHeadPose = 'DOWN';
  }

  const headPose = getSmoothedHeadPose(rawHeadPose);

  if (isRecordingAudio) {
    const poseKey = headPose.toLowerCase();
    visualSession.headOrientationCounts[poseKey] = (visualSession.headOrientationCounts[poseKey] || 0) + 1;
  }

  // 2. 3D Iris Landmark Gaze & Eye Contact Tracking
  let isEyeContact = false;
  let gazeDirection = 'CENTER';

  // Check if refined iris landmarks are available (468 = Left Iris, 473 = Right Iris)
  if (landmarks[468] && landmarks[473]) {
    const leftIris = landmarks[468];
    const rightIris = landmarks[473];

    // Left Eye horizontal bounds (33 = outer, 133 = inner)
    const leftEyeMinX = Math.min(landmarks[33].x, landmarks[133].x);
    const leftEyeWidth = Math.abs(landmarks[33].x - landmarks[133].x);
    const leftIrisRatio = leftEyeWidth > 0 ? (leftIris.x - leftEyeMinX) / leftEyeWidth : 0.5;

    // Right Eye horizontal bounds (362 = inner, 263 = outer)
    const rightEyeMinX = Math.min(landmarks[362].x, landmarks[263].x);
    const rightEyeWidth = Math.abs(landmarks[263].x - landmarks[362].x);
    const rightIrisRatio = rightEyeWidth > 0 ? (rightIris.x - rightEyeMinX) / rightEyeWidth : 0.5;

    const avgIrisRatio = (leftIrisRatio + rightIrisRatio) / 2.0;

    // Blink detection (EAR: Eye Aspect Ratio) to prevent false alerts during blinks
    const leftEyeHeight = Math.hypot(landmarks[159].x - landmarks[145].x, landmarks[159].y - landmarks[145].y);
    const rightEyeHeight = Math.hypot(landmarks[386].x - landmarks[374].x, landmarks[386].y - landmarks[374].y);
    const ear = ((leftEyeHeight / Math.max(0.001, leftEyeWidth)) + (rightEyeHeight / Math.max(0.001, rightEyeWidth))) / 2.0;
    const isBlinking = ear < 0.16;

    // Iris centered within natural eye socket [0.38, 0.62]
    const isIrisCentered = (avgIrisRatio >= 0.38 && avgIrisRatio <= 0.62);

    if (headPose === 'CENTER' && (isIrisCentered || isBlinking)) {
      isEyeContact = true;
      gazeDirection = 'CENTER';
    } else {
      isEyeContact = false;
      if (headPose !== 'CENTER') {
        gazeDirection = headPose;
      } else if (avgIrisRatio < 0.38) {
        gazeDirection = 'LEFT';
      } else if (avgIrisRatio > 0.62) {
        gazeDirection = 'RIGHT';
      }
    }
  } else {
    // Fallback if iris landmarks unavailable
    isEyeContact = (headPose === 'CENTER');
  }

  let attentionStr = isEyeContact ? 'LOOKING AT CAMERA' : 'LOOKING AWAY';

  if (isEyeContact) {
    consecutiveLookingAwayFrames = 0;
    // Clear alert banner if user is looking at camera and face is present
    if (alertBanner && alertMsg && alertMsg.textContent.includes('camera') && consecutiveMissingFrames === 0) {
      alertBanner.classList.add('hidden');
    }
    if (isRecordingAudio) visualSession.lookingAtCameraSamples++;
  } else {
    consecutiveLookingAwayFrames++;
    if (isRecordingAudio && previousAttentionState === 'LOOKING AT CAMERA') {
      visualSession.lookingAwaySamples++;
    }

    // When looking away continuously for ~2.5s (5 frames)
    if (consecutiveLookingAwayFrames >= 5) {
      if (alertBanner) {
        if (alertMsg) alertMsg.textContent = 'Please look at the camera.';
        alertBanner.classList.remove('hidden');
      }
      triggerLookingAwayAlert();
    }
  }
  previousAttentionState = attentionStr;

  // 3. Expression / Movement (Mouth Aspect Ratio MAR)
  const topLip = landmarks[13];
  const bottomLip = landmarks[14];
  const mouthLeft = landmarks[61];
  const mouthRight = landmarks[291];

  const mouthHeight = Math.hypot(topLip.x - bottomLip.x, topLip.y - bottomLip.y);
  const mouthWidth = Math.hypot(mouthLeft.x - mouthRight.x, mouthLeft.y - mouthRight.y);
  const mar = mouthWidth > 0 ? (mouthHeight / mouthWidth) : 0.0;

  let expr = 'neutral';
  if (mar > 0.45) {
    expr = 'speaking';
  } else if (mar > 0.30) {
    expr = 'expressive';
  }

  if (isRecordingAudio) {
    visualSession.expressionCounts[expr] = (visualSession.expressionCounts[expr] || 0) + 1;
  }

  if (videoEl) {
    drawFaceTelemetryOverlay(results, videoEl);
  }

  // Update Simple Human-Readable Camera Overlays (Concise for HUD pills)
  const eyeStatus = (attentionStr === 'LOOKING AT CAMERA') ? 'Good' : 'Away';
  if (videoFaceTag) videoFaceTag.textContent = `Face Detected · Eyes: ${eyeStatus}`;

  const headStatus = (headPose === 'CENTER') ? 'Center' : `${headPose}`;
  if (videoCamTag) videoCamTag.textContent = `Head: ${headStatus}`;

  // Update Single Source of Truth Visual State & UI
  updateVisualStateUI({
    cameraStatus: 'active',
    faceDetected: true,
    faceStatusText: null,
    presence: 'PRESENT',
    headPose: headPose,
    attention: attentionStr
  });
}

let cvAnimationFrameId = null;

function updateVisualStateUI(newState) {
  if (newState) visualState = { ...visualState, ...newState };

  // Update Real Camera Viewport Overlays (Single Source of Truth)
  const vFaceText = document.getElementById('video-face-text');
  const vPoseText = document.getElementById('video-pose-text') || document.getElementById('video-mic-text');
  const vFaceDot = document.getElementById('video-face-dot') || document.querySelector('#video-face-tag span:first-child');
  const vPoseDot = document.getElementById('video-pose-dot') || document.querySelector('#video-pose-tag span:first-child');

  if (vFaceText) {
    if (visualState.faceDetected === true) {
      if (visualState.faceStatusText === 'MULTIPLE FACES DETECTED') {
        vFaceText.textContent = 'Multiple Faces Detected';
        if (vFaceDot) vFaceDot.className = 'hud-dot-amber';
      } else if (visualState.attention === 'LOOKING AT CAMERA') {
        vFaceText.textContent = 'Face Detected • Looking at Screen';
        if (vFaceDot) vFaceDot.className = 'hud-dot-green';
      } else {
        vFaceText.textContent = 'Face Detected • Eyes: Away';
        if (vFaceDot) vFaceDot.className = 'hud-dot-amber';
      }
    } else if (visualState.faceDetected === false) {
      vFaceText.textContent = 'No Face Detected';
      if (vFaceDot) vFaceDot.className = 'hud-dot-red';
    } else {
      vFaceText.textContent = 'Face Detected • Analyzing...';
      if (vFaceDot) vFaceDot.className = 'hud-dot-green';
    }
  }

  if (vPoseText && visualState.headPose) {
    const headDisplay = visualState.headPose === 'CENTER' ? 'Center' : visualState.headPose;
    vPoseText.textContent = `Head: ${headDisplay}`;
    if (vPoseDot) {
      vPoseDot.className = visualState.headPose === 'CENTER' ? 'hud-dot-green' : 'hud-dot-amber';
    }
  }

  const faceEl = document.getElementById('val-face-status');
  const presenceEl = document.getElementById('val-user-presence');
  const poseEl = document.getElementById('val-head-pose');
  const attEl = document.getElementById('val-camera-attention');
  const statusBadge = document.getElementById('webcam-status-badge');
  const sbMsg = document.getElementById('sb-status-msg');
  const sbDot = document.getElementById('sb-dot');

  const dirLeft = document.getElementById('dir-left');
  const dirCenter = document.getElementById('dir-center');
  const dirRight = document.getElementById('dir-right');

  // Update Directional Head Indicator
  if (dirLeft && dirCenter && dirRight) {
    const poseUpper = (visualState.headPose || '').toUpperCase();
    dirLeft.className = 'dir-arrow dir-left' + (poseUpper === 'LEFT' ? ' active' : '');
    dirCenter.className = 'dir-dot dir-center' + (poseUpper === 'CENTER' ? ' active' : '');
    dirRight.className = 'dir-arrow dir-right' + (poseUpper === 'RIGHT' ? ' active' : '');
  }

  // Update Face Status Badge
  if (faceEl) {
    if (visualState.faceStatusText) {
      faceEl.textContent = visualState.faceStatusText;
      if (visualState.faceStatusText === 'MULTIPLE FACES DETECTED') {
        faceEl.className = 'lm-val badge-warning-subtle';
      } else {
        faceEl.className = 'lm-val badge-success';
      }
    } else if (visualState.faceDetected === true) {
      faceEl.textContent = 'DETECTED';
      faceEl.className = 'lm-val badge-success';
    } else if (visualState.faceDetected === false) {
      faceEl.textContent = 'NOT DETECTED';
      faceEl.className = 'lm-val badge-danger';
    } else if (cameraState === 'denied' || cameraState === 'unavailable') {
      faceEl.textContent = 'UNAVAILABLE';
      faceEl.className = 'lm-val badge-subtle';
    } else {
      faceEl.textContent = 'ANALYZING';
      faceEl.className = 'lm-val badge-warning-subtle';
    }
  }

  // Update User Presence Badge
  if (presenceEl) {
    const presUpper = (visualState.presence || '').toUpperCase();
    if (presUpper === 'PRESENT') {
      presenceEl.textContent = 'PRESENT';
      presenceEl.className = 'lm-val badge-success';
    } else if (presUpper === 'ABSENT') {
      presenceEl.textContent = 'ABSENT';
      presenceEl.className = 'lm-val badge-danger';
    } else if (cameraState === 'denied' || cameraState === 'unavailable') {
      presenceEl.textContent = 'UNAVAILABLE';
      presenceEl.className = 'lm-val badge-subtle';
    } else {
      presenceEl.textContent = 'ANALYZING';
      presenceEl.className = 'lm-val badge-warning-subtle';
    }
  }

  // Update Head Direction Badge
  if (poseEl) {
    const poseUpper = (visualState.headPose || 'UNKNOWN').toUpperCase();
    poseEl.textContent = poseUpper;
    if (poseUpper === 'CENTER') {
      poseEl.className = 'lm-val badge-info';
    } else if (['LEFT', 'RIGHT', 'UP', 'DOWN'].includes(poseUpper)) {
      poseEl.className = 'lm-val badge-warning-subtle';
    } else {
      poseEl.className = 'lm-val badge-subtle';
    }
  }

  // Update Camera Attention Badge
  if (attEl) {
    const attUpper = (visualState.attention || '').toUpperCase();
    if (attUpper === 'LOOKING TOWARD CAMERA' || attUpper === 'LOOKING AT CAMERA') {
      attEl.textContent = 'LOOKING AT CAMERA';
      attEl.className = 'lm-val badge-accent';
    } else if (attUpper === 'LOOKING AWAY') {
      attEl.textContent = 'LOOKING AWAY';
      attEl.className = 'lm-val badge-warning-subtle';
    } else {
      attEl.textContent = 'INSUFFICIENT DATA';
      attEl.className = 'lm-val badge-subtle';
    }
  }

  // Update Header Status Badge & Live Bar
  if (statusBadge) {
    if (cameraState === 'active') {
      statusBadge.textContent = '● AI ANALYZING';
      statusBadge.className = 'badge badge-subtle badge-success-text';
      if (sbMsg) sbMsg.textContent = '● Camera Connected · FaceMesh Active · Tracking Face';
      if (sbDot) sbDot.className = 'sb-dot active';
    } else if (cameraState === 'denied') {
      statusBadge.textContent = '● Camera Denied';
      statusBadge.className = 'badge badge-warning-subtle';
      if (sbMsg) sbMsg.textContent = '● Camera Permission Required';
      if (sbDot) sbDot.className = 'sb-dot warning';
    } else {
      statusBadge.textContent = '● Camera Unavailable';
      statusBadge.className = 'badge badge-subtle';
      if (sbMsg) sbMsg.textContent = '● Camera Offline';
      if (sbDot) sbDot.className = 'sb-dot';
    }
  }
}

// ==========================================================================
// CAMERA DEVICE DISCOVERY & LAPTOP CAMERA PREFERENCE ENGINE
// ==========================================================================
let selectedCameraDeviceId = localStorage.getItem('AI_PREFERRED_CAMERA_DEVICE_ID') || '';
let availableCameraDevices = [];

async function discoverCameraDevices() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) {
    return [];
  }

  try {
    const devices = await navigator.mediaDevices.enumerateDevices();
    availableCameraDevices = devices.filter(d => d.kind === 'videoinput');

    // Auto-detect and strongly PREFER laptop camera (e.g. Chicony, Integrated, Laptop, Internal)
    // while explicitly deprioritizing "Windows Virtual Camera Device" / "Link to Windows" / "Phone"
    if (!selectedCameraDeviceId || !availableCameraDevices.some(d => d.deviceId === selectedCameraDeviceId)) {
      const laptopCam = availableCameraDevices.find(d => {
        const lbl = (d.label || '').toLowerCase();
        return (
          lbl.includes('chicony') ||
          lbl.includes('integrated') ||
          lbl.includes('laptop') ||
          lbl.includes('internal') ||
          lbl.includes('front') ||
          lbl.includes('webcam')
        ) && !lbl.includes('phone') && !lbl.includes('virtual') && !lbl.includes('link');
      });

      if (laptopCam) {
        selectedCameraDeviceId = laptopCam.deviceId;
        localStorage.setItem('AI_PREFERRED_CAMERA_DEVICE_ID', selectedCameraDeviceId);
      } else {
        // Fallback: any camera that is NOT a phone / virtual camera
        const nonPhoneCam = availableCameraDevices.find(d => {
          const lbl = (d.label || '').toLowerCase();
          return !lbl.includes('phone') && !lbl.includes('virtual') && !lbl.includes('link');
        });
        if (nonPhoneCam) {
          selectedCameraDeviceId = nonPhoneCam.deviceId;
          localStorage.setItem('AI_PREFERRED_CAMERA_DEVICE_ID', selectedCameraDeviceId);
        } else if (availableCameraDevices.length > 0) {
          selectedCameraDeviceId = availableCameraDevices[0].deviceId;
        }
      }
    }

    updateCameraDropdownUI();
    return availableCameraDevices;
  } catch (err) {
    console.warn('Error discovering camera devices:', err);
    return [];
  }
}

function updateCameraDropdownUI() {
  const dcDropdown = document.getElementById('camera-select-dropdown');
  const interviewDropdown = document.getElementById('interview-camera-dropdown');

  const populate = (selectEl, isInterview = false) => {
    if (!selectEl) return;
    selectEl.innerHTML = '';

    if (availableCameraDevices.length === 0) {
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = 'Auto-detecting Laptop Camera...';
      selectEl.appendChild(opt);
      return;
    }

    availableCameraDevices.forEach((dev, index) => {
      const opt = document.createElement('option');
      opt.value = dev.deviceId;

      const rawLabel = dev.label || `Camera ${index + 1}`;
      const lower = rawLabel.toLowerCase();

      let friendlyName = rawLabel;
      if (lower.includes('chicony') || lower.includes('integrated') || lower.includes('internal')) {
        friendlyName = `Laptop Camera (${rawLabel})`;
      } else if (lower.includes('virtual') || lower.includes('phone') || lower.includes('link')) {
        friendlyName = `Phone Camera (${rawLabel})`;
      } else {
        friendlyName = rawLabel;
      }

      // Strip hardware IDs like (04f2:b6d9) or (vid:pid) from visible text, keep full string in title attribute
      const cleanVisible = friendlyName.replace(/\s*\([0-9a-fA-F]{4}:[0-9a-fA-F]{4}\)/g, '').replace(/\s*\(vid:[^\)]+\)/gi, '').trim();
      opt.textContent = cleanVisible;
      opt.title = rawLabel;
      if (dev.deviceId === selectedCameraDeviceId) {
        opt.selected = true;
      }
      selectEl.appendChild(opt);
    });

    selectEl.onchange = (e) => {
      onCameraSelectionChanged(e.target.value, isInterview ? 'interview' : 'device-check');
    };
  };

  populate(dcDropdown, false);
  populate(interviewDropdown, true);
}

async function onCameraSelectionChanged(newDeviceId, source = 'device-check') {
  selectedCameraDeviceId = newDeviceId;
  localStorage.setItem('AI_PREFERRED_CAMERA_DEVICE_ID', selectedCameraDeviceId);

  const selectedDev = availableCameraDevices.find(d => d.deviceId === newDeviceId);
  const name = selectedDev ? selectedDev.label : 'Camera';
  showToast(`Switched camera: ${name}`, 'info');

  if (source === 'device-check') {
    await requestDeviceStreams();
  } else {
    stopCamera();
    await startLiveWebcamStream();
  }
}

// Auto-detect devices on hardware change
if (navigator.mediaDevices && navigator.mediaDevices.addEventListener) {
  navigator.mediaDevices.addEventListener('devicechange', () => {
    discoverCameraDevices();
  });
}

async function requestCameraStreamWithFallback(targetDeviceId = null) {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    const err = new Error('Camera API (getUserMedia) is unavailable. Make sure you access the site via http://localhost:5500 or https:// and use a modern browser.');
    err.name = 'NotSupportedError';
    throw err;
  }

  // Ensure devices are enumerated to pick preferred laptop camera
  if (availableCameraDevices.length === 0) {
    await discoverCameraDevices();
  }

  const deviceIdToUse = targetDeviceId || selectedCameraDeviceId || null;

  const buildVideoConstraint = (resProps = {}) => {
    const c = { ...resProps };
    if (deviceIdToUse) {
      c.deviceId = { exact: deviceIdToUse };
    } else {
      c.facingMode = 'user';
    }
    return c;
  };

  // Strategy 1: HD 720p with target deviceId
  try {
    const s1 = await navigator.mediaDevices.getUserMedia({
      video: buildVideoConstraint({ width: { ideal: 1280 }, height: { ideal: 720 } }),
      audio: false
    });
    discoverCameraDevices();
    return s1;
  } catch (err1) {
    console.warn('Camera request strategy 1 (720p) failed:', err1.name, err1.message);
    if (err1.name === 'NotAllowedError' || err1.name === 'PermissionDeniedError') {
      throw err1; // Don't retry if user explicitly denied permission
    }
  }

  // Strategy 2: Standard 640x480 resolution (supports standard laptop USB webcams)
  try {
    const s2 = await navigator.mediaDevices.getUserMedia({
      video: buildVideoConstraint({ width: { ideal: 640 }, height: { ideal: 480 } }),
      audio: false
    });
    discoverCameraDevices();
    return s2;
  } catch (err2) {
    console.warn('Camera request strategy 2 (480p) failed:', err2.name, err2.message);
    if (err2.name === 'NotAllowedError' || err2.name === 'PermissionDeniedError') {
      throw err2;
    }
  }

  // Strategy 3: Bare minimum constraints with deviceId
  try {
    const s3 = await navigator.mediaDevices.getUserMedia({
      video: deviceIdToUse ? { deviceId: { exact: deviceIdToUse } } : true,
      audio: false
    });
    discoverCameraDevices();
    return s3;
  } catch (err3) {
    console.warn('Camera request strategy 3 (bare exact) failed:', err3.name, err3.message);
    // If exact deviceId was requested and rejected (e.g. phone camera disconnected), fallback to generic video
    if (deviceIdToUse) {
      try {
        const s4 = await navigator.mediaDevices.getUserMedia({
          video: true,
          audio: false
        });
        discoverCameraDevices();
        return s4;
      } catch (err4) {
        throw err4;
      }
    }
    throw err3;
  }
}

async function requestMicStreamWithFallback() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    const err = new Error('Microphone API is unavailable in this environment.');
    err.name = 'NotSupportedError';
    throw err;
  }
  return await navigator.mediaDevices.getUserMedia({ audio: true });
}

function updateCameraDeniedState(message) {
  cameraState = 'denied';
  cameraAvailable = false;

  const errorOverlay = document.getElementById('camera-error-overlay');
  const errorMsg = document.getElementById('camera-error-msg');
  const overlayText = document.getElementById('video-overlay-text');
  const activeBadge = document.getElementById('video-active-badge');
  const videoMicText = document.getElementById('video-mic-text');
  const videoFaceText = document.getElementById('video-face-text');

  if (errorOverlay) errorOverlay.classList.remove('hidden');
  if (errorMsg && message) errorMsg.textContent = message;
  if (overlayText) overlayText.textContent = 'CAMERA OFF';

  if (activeBadge) {
    activeBadge.innerHTML = '<span class="pulse-dot-red"></span><span>OFFLINE</span>';
  }
  if (videoMicText) {
    videoMicText.textContent = '● Camera offline';
  }
  if (videoFaceText) {
    videoFaceText.textContent = '● Visual tracking inactive';
  }

  updateVisualStateUI({
    cameraStatus: 'denied',
    faceDetected: false,
    presence: 'UNAVAILABLE',
    headPose: 'UNKNOWN',
    attention: 'INSUFFICIENT DATA'
  });
}

function initMediaPipeFaceMesh() {
  if (typeof window.FaceMesh === 'undefined') {
    console.warn('MediaPipe FaceMesh script not loaded. Using fallback CV analyzer.');
    isMediaPipeReady = false;
    return;
  }

  try {
    faceMeshInstance = new window.FaceMesh({
      locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`
    });

    faceMeshInstance.setOptions({
      maxNumFaces: 2,
      refineLandmarks: true,
      minDetectionConfidence: 0.5,
      minTrackingConfidence: 0.5
    });

    faceMeshInstance.onResults(processMediaPipeLandmarks);
    isMediaPipeReady = true;
  } catch (err) {
    console.error('Error initializing MediaPipe FaceMesh:', err);
    isMediaPipeReady = false;
  }
}

async function startLiveWebcamStream(isRetry = false) {
  const videoEl = document.getElementById('live-camera-video') || document.getElementById('live-webcam-video');
  const errorOverlay = document.getElementById('camera-error-overlay');
  const camOffPlaceholder = document.getElementById('camera-off-placeholder');
  const overlayText = document.getElementById('video-overlay-text');
  const activeBadge = document.getElementById('video-active-badge');
  const videoMicText = document.getElementById('video-mic-text');
  const videoFaceText = document.getElementById('video-face-text');

  if (isRetry) {
    userCameraDisabled = false;
    isCamOff = false;
  }

  // Respect candidate choice to keep camera off (adaptive audio-only)
  if (userCameraDisabled && !isRetry) {
    stopCamera();
    cameraAvailable = false;
    cameraState = 'off';
    isCamOff = true;
    if (errorOverlay) errorOverlay.classList.add('hidden');
    if (camOffPlaceholder) camOffPlaceholder.classList.remove('hidden');
    if (overlayText) overlayText.textContent = 'AUDIO MODE';
    if (activeBadge) activeBadge.innerHTML = '<span>AUDIO ONLY</span>';
    if (videoMicText) videoMicText.textContent = '● Camera optional · Audio active';
    if (videoFaceText) videoFaceText.textContent = '● Visual tracking paused';
    syncCameraToggleButtonUI();
    updateVisualStateUI({
      cameraStatus: 'off',
      faceDetected: false,
      presence: 'AUDIO_MODE',
      headPose: 'N/A',
      attention: 'AUDIO_MODE'
    });
    return;
  }

  if (camOffPlaceholder) camOffPlaceholder.classList.add('hidden');
  syncCameraToggleButtonUI();

  // Check if camera stream is already active and healthy
  if (liveVideoStream && liveVideoStream.active && liveVideoStream.getVideoTracks().some(t => t.readyState === 'live')) {
    cameraAvailable = true;
    cameraState = 'active';
    if (videoEl && videoEl.srcObject !== liveVideoStream) {
      videoEl.muted = true;
      videoEl.setAttribute('playsinline', 'true');
      videoEl.srcObject = liveVideoStream;
      videoEl.play().catch(e => console.warn('Video play catch:', e));
    }
    if (errorOverlay) errorOverlay.classList.add('hidden');
    if (overlayText) overlayText.textContent = 'LIVE FEED';
    if (activeBadge) activeBadge.innerHTML = '<span class="pulse-dot-green"></span><span>ACTIVE</span>';
    const poseTag = document.getElementById('video-pose-text') || document.getElementById('video-mic-text');
    if (poseTag) poseTag.textContent = 'Head: Center';
    startFaceMeshProcessing();
    return;
  }

  // If deviceCheckStream has an active video track, reuse it directly to prevent hardware lock collisions
  if (deviceCheckStream && deviceCheckStream.active && deviceCheckStream.getVideoTracks().some(t => t.readyState === 'live')) {
    const videoTracks = deviceCheckStream.getVideoTracks().filter(t => t.readyState === 'live');
    if (videoTracks.length > 0) {
      liveVideoStream = new MediaStream([videoTracks[0]]);
      cameraAvailable = true;
      cameraState = 'active';
      if (videoEl) {
        videoEl.muted = true;
        videoEl.setAttribute('playsinline', 'true');
        videoEl.srcObject = liveVideoStream;
        videoEl.play().catch(e => console.warn('Video play catch:', e));
      }
      if (errorOverlay) errorOverlay.classList.add('hidden');
      if (overlayText) overlayText.textContent = '● LIVE';
      if (activeBadge) activeBadge.innerHTML = '<span class="pulse-dot-green"></span><span>ACTIVE</span>';
      if (videoMicText) videoMicText.textContent = '● Camera active · Head: Stable';
      updateVisualStateUI({
        cameraStatus: 'active',
        presence: 'ANALYZING',
        attention: 'ANALYZING'
      });
      startFaceMeshProcessing();
      return;
    }
  }

  stopCamera(); // Cleanly stop pre-existing camera tracks if dead

  cameraState = 'requesting';
  if (overlayText) overlayText.textContent = 'CONNECTING...';
  if (activeBadge) activeBadge.innerHTML = '<span class="pulse-dot-cyan"></span><span>CONNECTING...</span>';

  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    updateCameraDeniedState('Camera unavailable on this browser or device.');
    return;
  }

  try {
    const stream = await requestCameraStreamWithFallback();

    liveVideoStream = stream;
    cameraAvailable = true;
    cameraState = 'active';

    if (videoEl) {
      videoEl.muted = true;
      videoEl.setAttribute('playsinline', 'true');
      videoEl.srcObject = stream;

      // Wait for video metadata/data before rendering & processing
      await new Promise((resolve) => {
        if (videoEl.readyState >= 2) {
          resolve();
        } else {
          videoEl.onloadeddata = () => resolve();
          setTimeout(resolve, 800);
        }
      });

      await videoEl.play().catch(e => console.warn('Video play catch:', e));
    }

    if (errorOverlay) errorOverlay.classList.add('hidden');
    if (overlayText) overlayText.textContent = 'LIVE FEED';
    if (activeBadge) activeBadge.innerHTML = '<span class="pulse-dot-green"></span><span>ACTIVE</span>';
    const poseTagFresh = document.getElementById('video-pose-text') || document.getElementById('video-mic-text');
    if (poseTagFresh) poseTagFresh.textContent = 'Head: Center';

    updateVisualStateUI({
      cameraStatus: 'active',
      faceDetected: null,
      faceStatusText: null,
      presence: 'ANALYZING',
      headPose: 'UNKNOWN',
      attention: 'ANALYZING'
    });

    startFaceMeshProcessing();
  } catch (err) {
    console.error('Camera getUserMedia error:', err);
    let errorDesc = 'Enable your camera to activate live face, presence, and head-direction analysis.';

    if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
      errorDesc = 'Camera permission is blocked. Click the lock/camera icon in your browser URL bar to allow camera access.';
    } else if (err.name === 'NotFoundError' || err.name === 'DevicesNotFoundError') {
      errorDesc = 'No camera device found on your system. Please connect a webcam.';
    } else if (err.name === 'NotReadableError' || err.name === 'TrackStartError') {
      errorDesc = 'Camera is already in use by another application. Please close other camera apps (Zoom, Teams, etc.) and retry.';
    } else if (err.name === 'SecurityError' || err.name === 'NotSupportedError') {
      errorDesc = 'Camera access blocked. Ensure you are accessing via http://localhost:5500 or https://.';
    }

    updateCameraDeniedState(errorDesc);
  }
}

function startFaceMeshProcessing() {
  stopFaceMeshProcessing();
  ensureMediaPipeLoaded();

  async function frameLoop() {
    if (cameraState !== 'active') return;

    try {
      const videoEl = document.getElementById('live-camera-video') || document.getElementById('live-webcam-video');

      if (videoEl && !videoEl.paused && !videoEl.ended && videoEl.readyState >= 2 && !isProcessingFrame) {
        if (isMediaPipeReady && faceMeshInstance) {
          try {
            isProcessingFrame = true;
            await faceMeshInstance.send({ image: videoEl });
          } catch (e) {
            console.warn('FaceMesh frame processing catch:', e);
          } finally {
            isProcessingFrame = false;
          }
        } else {
          try {
            sampleWebcamFrame();
          } catch (e) {
            console.warn('Fallback frame sample catch:', e);
          }
        }
      }
    } catch (loopErr) {
      console.warn('Frame processing loop warning:', loopErr);
    }

    if (cameraState === 'active') {
      cvAnimationFrameId = requestAnimationFrame(frameLoop);
    }
  }

  cvAnimationFrameId = requestAnimationFrame(frameLoop);
}

function stopFaceMeshProcessing() {
  if (cvAnimationFrameId) {
    cancelAnimationFrame(cvAnimationFrameId);
    cvAnimationFrameId = null;
  }
}

// Initialize MediaPipe FaceMesh lazily when camera stream starts
function ensureMediaPipeLoaded() {
  if (!isMediaPipeReady && typeof initMediaPipeFaceMesh === 'function') {
    initMediaPipeFaceMesh();
  }
}

// Global Delegated click listeners for immediate responsiveness
document.addEventListener('click', (e) => {
  const target = e.target;
  if (!target) return;

  // Global Enable Camera button
  if (target.id === 'btn-enable-camera' || target.closest('#btn-enable-camera')) {
    startLiveWebcamStream(true);
    return;
  }

  // Global Login triggers
  if (target.id === 'nav-login-btn' || target.closest('#nav-login-btn') ||
      target.id === 'mobile-login-btn' || target.closest('#mobile-login-btn') ||
      target.id === 'btn-login-footer' || target.closest('#btn-login-footer') ||
      target.id === 'footer-login-btn' || target.closest('#footer-login-btn')) {
    e.preventDefault();
    showAuthModal('login');
    return;
  }

  // Global Start Interview triggers
  if (target.id === 'btn-start-interview' || target.closest('#btn-start-interview') ||
      target.id === 'nav-start-btn' || target.closest('#nav-start-btn') ||
      target.id === 'nav-practice-btn' || target.closest('#nav-practice-btn') ||
      target.id === 'mobile-start-btn' || target.closest('#mobile-start-btn') ||
      target.id === 'btn-start-interview-footer' || target.closest('#btn-start-interview-footer') ||
      target.id === 'dash-start-new-btn' || target.closest('#dash-start-new-btn') ||
      target.id === 'btn-empty-start-interview' || target.closest('#btn-empty-start-interview') ||
      target.id === 'btn-table-start-interview' || target.closest('#btn-table-start-interview')) {
    e.preventDefault();
    handleStartInterviewClick();
    return;
  }
});

let mediaRecorder = null;
let audioChunks = [];
let recordedAudioBlob = null;
let recordedAudioMimeType = 'audio/webm';
let currentAudioPreviewUrl = null;
let isSubmittingRecording = false;
let recordingTimerInterval = null;
let recordingDurationSeconds = 0;
const MAX_RECORDING_DURATION_SECONDS = 300; // 5 minutes sensible limit
const MIN_RECORDING_DURATION_SECONDS = 1.0;  // 1.0 second minimum
const MAX_AUDIO_UPLOAD_BYTES = 25 * 1024 * 1024; // 25 MB max upload

let audioContext = null;
let analyserNode = null;
let animationFrameId = null;

// ==========================================================================
// 3. INITIALIZATION & LIFECYCLE
// ==========================================================================

document.addEventListener('DOMContentLoaded', () => {
  initAuthSystem();
  initTheme();
  initNavigation();
  initRecordingEngine();
  initQuestionWorkspace();
  checkBackendHealth();
  loadInterviewHistory();
  updateDashboardStats();
  syncLandingReportWithRealData();
  initLandingAnimations();
});

window.addEventListener('beforeunload', () => {
  cleanupAudioRecordingResources();
});

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function animateCountUp(element, start, end, duration, suffix = '') {
  if (!element) return;
  let startTimestamp = null;
  const step = (timestamp) => {
    if (!startTimestamp) startTimestamp = timestamp;
    const progress = Math.min((timestamp - startTimestamp) / duration, 1);
    const easeOutQuad = progress * (2 - progress);
    const val = Math.floor(easeOutQuad * (end - start) + start);
    if (suffix) {
      element.innerHTML = `${val}<span class="hafc-pct">${suffix}</span>`;
    } else {
      element.textContent = val;
    }
    if (progress < 1) {
      window.requestAnimationFrame(step);
    } else {
      if (suffix) {
        element.innerHTML = `${end}<span class="hafc-pct">${suffix}</span>`;
      } else {
        element.textContent = end;
      }
    }
  };
  window.requestAnimationFrame(step);
}

/**
 * Synchronize the Landing Page Performance Report section with real user session data
 * if available (from MySQL backend or LocalStorage), with smooth count-up and animated gauge.
 */
async function syncLandingReportWithRealData() {
  let latestSession = null;

  // 1. Check if authenticated and fetch from backend
  if (authToken) {
    try {
      const res = await fetch(`${API_BASE_URL}/interviews`, {
        method: 'GET',
        headers: getAuthHeaders()
      });
      if (res.ok) {
        const dbInterviews = await res.json();
        if (Array.isArray(dbInterviews) && dbInterviews.length > 0) {
          latestSession = dbInterviews[0];
        }
      }
    } catch (e) {
      console.warn('Could not fetch backend sessions for landing preview:', e);
    }
  }

  let answerScore = 0;
  let commScore = 0;
  let visualScore = 0;
  let overallScore = 0;
  let roleTitle = "Evaluation Preview";
  let feedbackInsight = "Complete your first practice session to generate personalized multi-axis competency metrics.";
  let candidateSubtitle = "Candidate Metrics";
  let questionsData = [];

  if (latestSession && latestSession.overall_score !== undefined) {
    overallScore = Math.round(latestSession.overall_score ?? 0);
    answerScore = Math.round(latestSession.answer_score ?? 0);
    commScore = Math.round(latestSession.communication_score ?? 0);
    visualScore = Math.round(latestSession.visual_score ?? 0);
    const roleName = latestSession.role || latestSession.target_role || 'Software Engineer';
    roleTitle = `${roleName} — Round 1`;
    candidateSubtitle = `${roleName} Candidate`;
  }

  // Update Hero Analytics Preview Card
  const heroRoleEl = document.getElementById('hero-preview-subtitle');
  if (heroRoleEl) heroRoleEl.textContent = candidateSubtitle;
  
  const heroOverallEl = document.getElementById('hero-preview-overall-score');
  if (heroOverallEl) {
    animateCountUp(heroOverallEl, overallScore, '<span class="hafc-pct">%</span>');
  }

  const heroGaugeCircle = document.getElementById('hero-gauge-prog-circle');
  if (heroGaugeCircle) {
    const heroCircumference = 251.327; // 2 * PI * 40
    const heroOffset = heroCircumference * (1 - overallScore / 100);
    heroGaugeCircle.style.strokeDasharray = `${heroCircumference}`;
    heroGaugeCircle.style.strokeDashoffset = `${heroOffset}`;
    heroGaugeCircle.style.transition = 'stroke-dashoffset 1.3s cubic-bezier(0.16, 1, 0.3, 1)';
  }

  const heroAnsEl = document.getElementById('hero-preview-answer-val');
  if (heroAnsEl) heroAnsEl.textContent = `${answerScore}%`;
  const heroCommEl = document.getElementById('hero-preview-comm-val');
  if (heroCommEl) heroCommEl.textContent = `${commScore}%`;
  const heroVisEl = document.getElementById('hero-preview-visual-val');
  if (heroVisEl) heroVisEl.textContent = `${visualScore}%`;

  // Update Performance Report Section on Landing Page
  const reportRoleEl = document.getElementById('landing-report-role');
  if (reportRoleEl) reportRoleEl.textContent = roleTitle;

  const scoreNumEl = document.getElementById('landing-report-score-num');
  const circleFillEl = document.getElementById('landing-report-circle-fill');
  const pillEl = document.getElementById('landing-report-score-pill');
  if (pillEl) {
    if (overallScore >= 90) pillEl.textContent = "Interview Ready";
    else if (overallScore >= 80) pillEl.textContent = "Competent Candidate";
    else pillEl.textContent = "Needs Practice";
  }

  // Set score in report section
  if (scoreNumEl) {
    animateCountUp(scoreNumEl, overallScore, '<span class="rld-pct">%</span>');
  }

  // Set SVG stroke circle in report section
  if (circleFillEl) {
    const circumference = 314.159; // 2 * PI * 50
    const offset = circumference * (1 - overallScore / 100);
    circleFillEl.style.strokeDasharray = `${circumference}`;
    circleFillEl.style.strokeDashoffset = `${offset}`;
    circleFillEl.style.transition = 'stroke-dashoffset 1.4s cubic-bezier(0.16, 1, 0.3, 1)';
  }

  // Update & animate progress bars
  const barAnsVal = document.getElementById('landing-bar-answer-val');
  const barAnsFill = document.getElementById('landing-bar-answer-fill');
  if (barAnsVal) barAnsVal.textContent = `${answerScore}%`;
  if (barAnsFill) {
    barAnsFill.style.transition = 'width 1.2s cubic-bezier(0.4, 0, 0.2, 1)';
    setTimeout(() => { barAnsFill.style.width = `${answerScore}%`; }, 100);
  }

  const barCommVal = document.getElementById('landing-bar-comm-val');
  const barCommFill = document.getElementById('landing-bar-comm-fill');
  if (barCommVal) barCommVal.textContent = `${commScore}%`;
  if (barCommFill) {
    barCommFill.style.transition = 'width 1.2s cubic-bezier(0.4, 0, 0.2, 1)';
    setTimeout(() => { barCommFill.style.width = `${commScore}%`; }, 200);
  }

  const barVisVal = document.getElementById('landing-bar-visual-val');
  const barVisFill = document.getElementById('landing-bar-visual-fill');
  if (barVisVal) barVisVal.textContent = `${visualScore}%`;
  if (barVisFill) {
    barVisFill.style.transition = 'width 1.2s cubic-bezier(0.4, 0, 0.2, 1)';
    setTimeout(() => { barVisFill.style.width = `${visualScore}%`; }, 300);
  }

  // Update questions list
  const qpListEl = document.getElementById('landing-qp-grid-list');
  if (qpListEl && questionsData.length > 0) {
    qpListEl.innerHTML = questionsData.map(item => `
      <div class="qp-row-item">
        <span class="qp-topic">${escapeHtml(item.topic)}</span>
        <span class="qp-num font-mono">${item.score}</span>
      </div>
    `).join('');
  }

  // Update insight quote
  const insightEl = document.getElementById('landing-ai-feedback-insight');
  if (insightEl) insightEl.textContent = feedbackInsight;
}

function initLandingAnimations() {
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('animated-in');
          if (entry.target.classList.contains('report-preview-mockup-card')) {
            syncLandingReportWithRealData();
          }
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.15 });

    const animatedElements = document.querySelectorAll(
      '.report-preview-mockup-card, .step-item-card, .feature-card-item, .benefit-row-card, .final-cta-container-card'
    );
    animatedElements.forEach(el => observer.observe(el));
  }
}

function animateCountUp(element, targetNum, suffix = '') {
  if (!element) return;
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    element.innerHTML = `${targetNum}${suffix}`;
    return;
  }
  const startTime = performance.now();
  const duration = 1000;
  function step(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const easeProgress = 1 - Math.pow(1 - progress, 3);
    const current = Math.round(targetNum * easeProgress);
    element.innerHTML = `${current}${suffix}`;
    if (progress < 1) {
      requestAnimationFrame(step);
    }
  }
  requestAnimationFrame(step);
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'light';
  const next = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try {
    localStorage.setItem(STORAGE_KEY_THEME, next);
    localStorage.setItem('theme', next);
  } catch (e) {
    console.warn('Theme preference storage failed:', e);
  }
  showToast(`Switched to ${next} theme`, 'info');
  try {
    const radarCanvas = document.getElementById('perf-radar-canvas');
    if (radarCanvas && window._lastRadarArgs && typeof renderRadarChart === 'function') {
      renderRadarChart(radarCanvas, ...window._lastRadarArgs);
    }
    const trendCanvas = document.getElementById('score-trend-canvas');
    if (trendCanvas && window._lastTrendArgs && typeof renderScoreTrendChart === 'function') {
      renderScoreTrendChart(trendCanvas, ...window._lastTrendArgs);
    }
  } catch (e) {}
}

function initTheme() {
  let savedTheme = null;
  try {
    savedTheme = localStorage.getItem(STORAGE_KEY_THEME) || localStorage.getItem('theme');
  } catch (e) {
    console.warn('Theme preference read failed:', e);
  }
  const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  const currentTheme = savedTheme || (prefersDark ? 'dark' : 'light');
  document.documentElement.setAttribute('data-theme', currentTheme);

  const themeBtn = document.getElementById('theme-toggle-btn');
  if (themeBtn) {
    themeBtn.addEventListener('click', toggleTheme);
  }
  const topbarThemeBtn = document.getElementById('btn-topbar-theme-toggle');
  if (topbarThemeBtn) {
    topbarThemeBtn.addEventListener('click', toggleTheme);
  }
  const adminThemeToggle = document.getElementById('admin-theme-toggle');
  if (adminThemeToggle) {
    adminThemeToggle.addEventListener('click', toggleTheme);
  }
}

// ==========================================================================
// CANONICAL ROUTE RESOLUTION & ROUTER MAPPINGS
// ==========================================================================

const CANONICAL_VIEW_MAP = {
  '/': 'landing',
  'landing': 'landing',
  'home': 'landing',

  '/dashboard': 'dashboard',
  'dashboard': 'dashboard',

  '/start-interview': 'interview-setup',
  'start-interview': 'interview-setup',
  'interview-setup': 'interview-setup',
  'setup': 'interview-setup',

  '/device-check': 'device-check',
  'device-check': 'device-check',

  '/interview': 'practice',
  'interview': 'practice',
  'practice': 'practice',

  '/results': 'results',
  'results': 'results',
  'result': 'results',
  '/result': 'results',

  '/profile': 'profile',
  'profile': 'profile',

  '/analytics': 'analytics',
  'analytics': 'analytics',

  '/ml-metrics': 'ml-metrics',
  'ml-metrics': 'ml-metrics',

  '/reports': 'history',
  'reports': 'history',
  'history': 'history',
  'report': 'history',

  '/admin': 'admin',
  'admin': 'admin',
  '/admin/candidates': 'admin',
  'admin/candidates': 'admin',
  '/admin/interviews': 'admin',
  'admin/interviews': 'admin',
  '/admin/questions': 'admin',
  'admin/questions': 'admin',
  '/admin/system': 'admin',
  'admin/system': 'admin'
};

const VIEW_TO_PATH_MAP = {
  'landing': '/',
  'dashboard': '/dashboard',
  'interview-setup': '/start-interview',
  'device-check': '/device-check',
  'practice': '/interview',
  'results': '/results',
  'profile': '/profile',
  'analytics': '/analytics',
  'ml-metrics': '/ml-metrics',
  'history': '/reports',
  'admin': '/admin'
};

function resolveCanonicalView(viewOrPath) {
  if (!viewOrPath) return 'landing';
  let clean = String(viewOrPath).trim().toLowerCase();
  if (clean.length > 1 && clean.endsWith('/')) {
    clean = clean.slice(0, -1);
  }
  return CANONICAL_VIEW_MAP[clean] || CANONICAL_VIEW_MAP['/' + clean] || 'landing';
}

function initNavigation() {
  const brandHome = document.getElementById('brand-home-link');
  if (brandHome) brandHome.onclick = () => navigateToView('landing');

  const navLinks = document.querySelectorAll('.nav-link');
  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const targetView = link.getAttribute('data-view');
      if (targetView) {
        navigateToView(targetView);
      }
    });
  });

  // Always bind authenticated & public navigation buttons
  const navHomeBtn = document.getElementById('nav-home-btn');
  if (navHomeBtn) navHomeBtn.onclick = () => navigateToView('landing');

  const navDashBtn = document.getElementById('nav-dash-btn');
  if (navDashBtn) navDashBtn.onclick = () => navigateToView('dashboard');

  const navPracticeBtn = document.getElementById('nav-practice-btn');
  if (navPracticeBtn) navPracticeBtn.onclick = () => openInterviewSetup();

  const navProfileBtn = document.getElementById('nav-profile-btn');
  if (navProfileBtn) navProfileBtn.onclick = () => navigateToView('profile');

  const navAnalyticsBtn = document.getElementById('nav-analytics-btn');
  if (navAnalyticsBtn) navAnalyticsBtn.onclick = () => navigateToView('analytics');

  const navMlMetricsBtn = document.getElementById('nav-ml-metrics-btn');
  if (navMlMetricsBtn) navMlMetricsBtn.onclick = () => navigateToView('ml-metrics');

  const pubMlMetricsBtn = document.getElementById('public-nav-ml-metrics-btn');
  if (pubMlMetricsBtn) pubMlMetricsBtn.onclick = () => navigateToView('ml-metrics');

  const navAdminBtn = document.getElementById('nav-admin-btn');
    const dashAdminBtn = document.getElementById('dash-admin-btn');
    if (dashAdminBtn) {
      if (currentUser && currentUser.is_admin) {
        dashAdminBtn.classList.remove('hidden');
        dashAdminBtn.onclick = () => navigateToView('admin');
      } else {
        dashAdminBtn.classList.add('hidden');
      }
    }
  if (navAdminBtn) navAdminBtn.onclick = () => navigateToView('admin');

  // Mobile navigation drawer links
  const mobDash = document.getElementById('mobile-nav-dash-btn');
  if (mobDash) mobDash.onclick = () => { closeMobileNav(); navigateToView('dashboard'); };
  const mobProf = document.getElementById('mobile-nav-profile-btn');
  if (mobProf) mobProf.onclick = () => { closeMobileNav(); navigateToView('profile'); };
  const mobAnal = document.getElementById('mobile-nav-analytics-btn');
  if (mobAnal) mobAnal.onclick = () => { closeMobileNav(); navigateToView('analytics'); };
  const mobMlMetrics = document.getElementById('mobile-nav-ml-metrics-btn');
  if (mobMlMetrics) mobMlMetrics.onclick = () => { closeMobileNav(); navigateToView('ml-metrics'); };
  const mobPrac = document.getElementById('mobile-nav-practice-btn');
  if (mobPrac) mobPrac.onclick = () => { closeMobileNav(); openInterviewSetup(); };
  const mobHist = document.getElementById('mobile-nav-history-btn');
  if (mobHist) mobHist.onclick = () => { closeMobileNav(); navigateToView('history'); };

  // Handle browser back/forward buttons
  window.addEventListener('popstate', (e) => {
    const currentPath = window.location.pathname.replace(/\/$/, '') || '/';
    const urlParams = new URLSearchParams(window.location.search);
    const viewParam = urlParams.get('view');
    const target = (e.state && e.state.view) || CANONICAL_VIEW_MAP[currentPath] || (viewParam ? CANONICAL_VIEW_MAP[viewParam] : null) || 'landing';
    navigateToView(target, false);
  });

  // Initial Route Check on Load
  const initialPath = window.location.pathname.replace(/\/$/, '') || '/';
  const urlParams = new URLSearchParams(window.location.search);
  const initialQueryView = urlParams.get('view');
  const detectedInitial = (initialPath !== '/' && CANONICAL_VIEW_MAP[initialPath])
    ? CANONICAL_VIEW_MAP[initialPath]
    : (initialQueryView ? CANONICAL_VIEW_MAP[initialQueryView] : null);

  if (detectedInitial && detectedInitial !== 'landing') {
    navigateToView(detectedInitial, false);
  }

  // Handle in-page anchors smoothly across views
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    const href = anchor.getAttribute('href');
    if (!href || href === '#' || href.startsWith('#login') || href.startsWith('#reg')) return;
    anchor.addEventListener('click', (e) => {
      const targetId = href.substring(1);
      const targetEl = document.getElementById(targetId);
      if (targetEl) {
        e.preventDefault();
        const activeView = document.querySelector('.view-panel.active');
        if (activeView && activeView.id !== 'view-landing') {
          navigateToView('landing', false);
          setTimeout(() => {
            targetEl.scrollIntoView({ behavior: 'smooth' });
          }, 100);
        } else {
          targetEl.scrollIntoView({ behavior: 'smooth' });
        }
      }
    });
  });
}

async function checkBackendHealth() {
  const statusBadge = document.getElementById('api-status-badge');
  const hafcText = document.getElementById('hafc-status-text');
  const hafcDot = document.getElementById('hafc-pulse-dot');
  const hafcPill = document.getElementById('hafc-status-pill');

  try {
    const res = await fetch(`${API_BASE_URL}/health`, { method: 'GET' });
    if (res.ok) {
      if (statusBadge) {
        const statusDot = statusBadge.querySelector('.status-dot');
        const statusText = statusBadge.querySelector('.status-text');
        if (statusDot) {
          statusDot.className = 'status-dot pulsing';
          statusDot.style.backgroundColor = 'var(--color-success)';
        }
        if (statusText) statusText.textContent = 'API Connected';
        statusBadge.title = 'Backend running at 127.0.0.1:8000';
      }
      if (hafcText) hafcText.textContent = 'AI Ready';
      if (hafcDot) {
        hafcDot.className = 'hafc-pulse-dot pulsing';
        hafcDot.style.backgroundColor = '#10B981';
      }
      if (hafcPill) {
        hafcPill.style.background = '#ECFDF5';
        hafcPill.style.borderColor = '#A7F3D0';
        hafcPill.style.color = '#065F46';
      }
    } else {
      throw new Error('Non-200 status');
    }
  } catch (err) {
    if (statusBadge) {
      const statusDot = statusBadge.querySelector('.status-dot');
      const statusText = statusBadge.querySelector('.status-text');
      if (statusDot) {
        statusDot.className = 'status-dot';
        statusDot.style.backgroundColor = 'var(--color-warning)';
      }
      if (statusText) statusText.textContent = 'API Offline';
      statusBadge.title = 'Backend unreachable at http://127.0.0.1:8000';
    }
    if (hafcText) hafcText.textContent = 'Demo Mode';
    if (hafcDot) {
      hafcDot.className = 'hafc-pulse-dot';
      hafcDot.style.backgroundColor = '#F59E0B';
    }
    if (hafcPill) {
      hafcPill.style.background = '#FFFBEB';
      hafcPill.style.borderColor = '#FDE68A';
      hafcPill.style.color = '#92400E';
    }
  }
}

// ==========================================================================
// 4. QUESTION WORKSPACE & NAVIGATION
// ==========================================================================

function navigateToView(viewName, pushState = true) {
  let resolvedView = resolveCanonicalView(viewName);

  // Protected Routes Check
  const protectedViews = ['dashboard', 'practice', 'history', 'report', 'interview-setup', 'device-check', 'profile', 'analytics', 'admin', 'results'];
  if (protectedViews.includes(resolvedView) && !authToken) {
    intendedViewAfterLogin = resolvedView;
    showToast('Please log in to access candidate workspace.', 'warning');
    showAuthModal('login');
    resolvedView = 'landing';
  }

  // Admin Route Authorization Check
  if (resolvedView === 'admin' && (!currentUser || !currentUser.is_admin)) {
    showToast('Access denied: Administrator privileges required.', 'error');
    resolvedView = 'dashboard';
  }

  if (resolvedView === 'practice') {
    document.body.classList.add('in-interview');
  } else {
    document.body.classList.remove('in-interview');
    if (typeof stopCamera === 'function') {
      stopCamera();
    }
  }

  if (resolvedView === 'admin') {
    document.body.classList.add('in-admin');
  } else {
    document.body.classList.remove('in-admin');
    document.body.classList.remove('admin-sidebar-open');
  }

  // Safety Cleanup for Device Check MediaStreams when leaving device-check
  if (resolvedView !== 'device-check' && typeof stopDeviceCheckStreams === 'function') {
    // If transitioning to live practice, preserve the active video track for seamless stream handover
    const shouldKeepVideo = (resolvedView === 'practice');
    stopDeviceCheckStreams(!shouldKeepVideo);
  }

  const viewPanels = document.querySelectorAll('.view-panel');
  const navLinks = document.querySelectorAll('.nav-link');

  navLinks.forEach(link => {
    if (link.getAttribute('data-view') === resolvedView) link.classList.add('active');
    else link.classList.remove('active');
  });

  const navHomeBtn = document.getElementById('nav-home-btn');
  const navDashBtn = document.getElementById('nav-dash-btn');
  const navPracticeBtn = document.getElementById('nav-practice-btn');
  const navProfileBtn = document.getElementById('nav-profile-btn');
  const navAnalyticsBtn = document.getElementById('nav-analytics-btn');
  const navMlMetricsBtn = document.getElementById('nav-ml-metrics-btn');
  const pubMlMetricsBtn = document.getElementById('public-nav-ml-metrics-btn');
  const navAdminBtn = document.getElementById('nav-admin-btn');
  if (navHomeBtn) {
    if (resolvedView === 'landing') navHomeBtn.classList.add('active');
    else navHomeBtn.classList.remove('active');
  }
  if (navDashBtn) {
    if (resolvedView === 'dashboard') navDashBtn.classList.add('active');
    else navDashBtn.classList.remove('active');
  }
  if (navPracticeBtn) {
    if (resolvedView === 'interview-setup' || resolvedView === 'practice' || resolvedView === 'device-check' || resolvedView === 'results') navPracticeBtn.classList.add('active');
    else navPracticeBtn.classList.remove('active');
  }
  if (navProfileBtn) {
    if (resolvedView === 'profile') navProfileBtn.classList.add('active');
    else navProfileBtn.classList.remove('active');
  }
  if (navAnalyticsBtn) {
    if (resolvedView === 'analytics') navAnalyticsBtn.classList.add('active');
    else navAnalyticsBtn.classList.remove('active');
  }
  if (navMlMetricsBtn) {
    if (resolvedView === 'ml-metrics') navMlMetricsBtn.classList.add('active');
    else navMlMetricsBtn.classList.remove('active');
  }
  if (pubMlMetricsBtn) {
    if (resolvedView === 'ml-metrics') pubMlMetricsBtn.classList.add('active');
    else pubMlMetricsBtn.classList.remove('active');
  }
  if (navAdminBtn) {
    if (resolvedView === 'admin') navAdminBtn.classList.add('active');
    else navAdminBtn.classList.remove('active');
  }

  // Dedicated panel resolution for Profile, Analytics and all views
  const targetPanelId = `view-${resolvedView}`;

  viewPanels.forEach(panel => {
    if (panel.id === targetPanelId) {
      panel.classList.add('active');
      panel.style.removeProperty('display');
    } else {
      panel.classList.remove('active');
      panel.style.display = 'none';
    }
  });

  const canonicalPath = VIEW_TO_PATH_MAP[resolvedView] || '/';
  if (pushState && window.history && window.history.pushState) {
    try {
      if (window.location.pathname.startsWith('/frontend')) {
        const url = new URL(window.location);
        url.searchParams.set('view', resolvedView);
        window.history.pushState({ view: resolvedView }, '', url.toString());
      } else {
        const targetUrl = canonicalPath + (window.location.search ? window.location.search : '');
        if (window.location.pathname !== canonicalPath) {
          window.history.pushState({ view: resolvedView, path: canonicalPath }, '', targetUrl);
        }
      }
    } catch (err) {
      console.debug('History pushState error:', err);
    }
  }

  // Smooth scroll to top of view
  window.scrollTo({ top: 0, behavior: 'instant' });

  if (resolvedView === 'dashboard') {
    updateDashboardStats();
  } else if (resolvedView === 'profile') {
    initProfilePage();
  } else if (resolvedView === 'analytics') {
    initAnalyticsPage();
  } else if (resolvedView === 'ml-metrics') {
    initMlMetricsPage();
  } else if (resolvedView === 'history') {
    loadInterviewHistory();
  } else if (resolvedView === 'interview-setup') {
    initInterviewSetupPage();
  } else if (resolvedView === 'device-check') {
    initDeviceCheckPage();
  } else if (resolvedView === 'admin') {
    initAdminPage();
  } else if (resolvedView === 'results') {
    const compCard = document.getElementById('completion-card');
    if (compCard) compCard.classList.remove('hidden');
    renderResultsDashboard();
  } else if (resolvedView === 'landing') {
    syncLandingReportWithRealData();
  }
}

function handleStartInterviewClick() {
  if (!authToken) {
    showToast('Please log in or create a free account to customize your interview with resume AI.', 'info');
    showAuthModal('login');
  } else {
    openInterviewSetup();
  }
}

function initQuestionWorkspace() {
  fetchQuestionsFromBackend();

  // Public Landing Page & Navbar CTA Buttons
  const startBtn = document.getElementById('btn-start-interview');
  if (startBtn) startBtn.addEventListener('click', handleStartInterviewClick);

  const startFooterBtn = document.getElementById('btn-start-interview-footer');
  if (startFooterBtn) startFooterBtn.addEventListener('click', handleStartInterviewClick);

  const navStartBtn = document.getElementById('nav-start-btn');
  if (navStartBtn) navStartBtn.addEventListener('click', handleStartInterviewClick);

  const navLoginBtn = document.getElementById('nav-login-btn');
  if (navLoginBtn) navLoginBtn.addEventListener('click', () => showAuthModal('login'));

  const loginFooterBtn = document.getElementById('btn-login-footer');
  if (loginFooterBtn) loginFooterBtn.addEventListener('click', () => showAuthModal('login'));

  const footerLoginBtn = document.getElementById('footer-login-btn');
  if (footerLoginBtn) footerLoginBtn.addEventListener('click', () => showAuthModal('login'));

  const mobileStartBtn = document.getElementById('mobile-start-btn');
  if (mobileStartBtn) mobileStartBtn.addEventListener('click', () => {
    document.getElementById('mobile-nav-drawer')?.classList.add('hidden');
    handleStartInterviewClick();
  });

  const mobileLoginBtn = document.getElementById('mobile-login-btn');
  if (mobileLoginBtn) mobileLoginBtn.addEventListener('click', () => {
    document.getElementById('mobile-nav-drawer')?.classList.add('hidden');
    showAuthModal('login');
  });

  const viewDemoBtn = document.getElementById('btn-view-demo');
  if (viewDemoBtn) {
    viewDemoBtn.addEventListener('click', (e) => {
      e.preventDefault();
      document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' });
    });
  }

  const viewDemoFooterBtn = document.getElementById('btn-view-demo-footer');
  if (viewDemoFooterBtn) {
    viewDemoFooterBtn.addEventListener('click', (e) => {
      e.preventDefault();
      document.getElementById('performance-report')?.scrollIntoView({ behavior: 'smooth' });
    });
  }

  // Feature Capsule Circle Arrow Smooth Scroll
  ['btn-feat-arrow-ai', 'btn-feat-arrow-comm', 'btn-feat-arrow-vis', 'btn-feat-arrow-role'].forEach(arrowId => {
    const arrowBtn = document.getElementById(arrowId);
    if (arrowBtn) {
      arrowBtn.addEventListener('click', (e) => {
        e.preventDefault();
        document.getElementById('features')?.scrollIntoView({ behavior: 'smooth' });
      });
    }
  });

  const brandHomeLink = document.getElementById('brand-home-link');
  if (brandHomeLink) brandHomeLink.addEventListener('click', goBackHome);

  // Mobile navigation drawer toggle
  const mobileToggle = document.getElementById('mobile-menu-toggle');
  const mobileDrawer = document.getElementById('mobile-nav-drawer');
  if (mobileToggle && mobileDrawer) {
    mobileToggle.addEventListener('click', () => {
      mobileDrawer.classList.toggle('hidden');
    });
  }

  // Reference answer drawer toggle
  const toggleRefBtn = document.getElementById('toggle-ref-btn');
  const refDrawer = document.getElementById('reference-drawer');
  const refBtnText = document.getElementById('ref-btn-text');

  if (toggleRefBtn && refDrawer) {
    toggleRefBtn.addEventListener('click', () => {
      const isCollapsed = refDrawer.classList.contains('collapsed');
      if (isCollapsed) {
        refDrawer.classList.remove('collapsed');
        refBtnText.textContent = 'Hide Reference Concept';
      } else {
        refDrawer.classList.add('collapsed');
        refBtnText.textContent = 'Show Reference Concept';
      }
    });
  }

  // Prev / Next question buttons
  const prevBtn = document.getElementById('btn-prev-question');
  if (prevBtn) {
    prevBtn.addEventListener('click', () => {
      if (currentQuestionIndex > 0) {
        loadQuestion(currentQuestionIndex - 1);
      }
    });
  }

  const nextHeaderBtn = document.getElementById('btn-next-question-header');
  if (nextHeaderBtn) {
    nextHeaderBtn.addEventListener('click', () => {
      if (currentQuestionIndex < questions.length - 1) {
        if (answers[currentQuestionIndex] || currentQuestionIndex < answers.length) {
          loadQuestion(currentQuestionIndex + 1);
        } else {
          showToast('Please answer the current question first.', 'info');
        }
      }
    });
  }

  const nextQBtn = document.getElementById('btn-next-question');
  if (nextQBtn) nextQBtn.addEventListener('click', goToNextQuestion);

  const retryQBtn = document.getElementById('btn-retry-question');
  if (retryQBtn) retryQBtn.addEventListener('click', resetCurrentQuestionState);

  // Completion card dashboard buttons
  const downloadBtn = document.getElementById('btn-download-report');
  if (downloadBtn) downloadBtn.addEventListener('click', downloadPrintReport);

  const retakeBtn = document.getElementById('btn-retake-interview');
  if (retakeBtn) retakeBtn.addEventListener('click', startInterview);

  const startNewBtn = document.getElementById('btn-start-new-interview');
  if (startNewBtn) startNewBtn.addEventListener('click', resetInterview);

  const backHomeBtn = document.getElementById('btn-back-home');
  if (backHomeBtn) backHomeBtn.addEventListener('click', goBackHome);

  initLegalModals();
}

async function downloadPrintReport() {
  const metaEl = document.getElementById('print-meta-text');
  const dateStr = new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
  const durEl = document.getElementById('dash-interview-duration');
  const durStr = durEl ? durEl.textContent : 'N/A';

  if (metaEl) metaEl.textContent = `Session Date: ${dateStr} | Duration: ${durStr}`;

  const btn = document.getElementById('btn-download-report');
  const originalHtml = btn ? btn.innerHTML : '📥 Download PDF Report';
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '⏳ Generating PDF with WeasyPrint...';
  }
  showToast('Rendering publication-grade PDF report with WeasyPrint...', 'info');

  try {
    let response = null;

    // Strategy 1: Fetch PDF directly from MySQL interview ID if available
    if (lastSavedInterviewId) {
      response = await fetch(`${API_BASE_URL}/interviews/${lastSavedInterviewId}/pdf`, {
        method: 'GET',
        headers: getAuthHeaders()
      });
    }

    // Strategy 2: If no saved ID or GET returned non-200, use preview-pdf endpoint with current session payload
    if (!response || !response.ok) {
      const payload = lastCompletedInterviewPayload || buildCurrentInterviewPayload();
      response = await fetch(`${API_BASE_URL}/interviews/preview-pdf`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(payload)
      });
    }

    if (!response || !response.ok) {
      throw new Error(`PDF generation server returned status ${response ? response.status : 'offline'}`);
    }

    const blob = await response.blob();
    const blobUrl = window.URL.createObjectURL(blob);
    const downloadLink = document.createElement('a');
    downloadLink.href = blobUrl;
    const sessDate = new Date().toISOString().split('T')[0];
    downloadLink.download = `AI_Interview_Assessment_Report_${sessDate}.pdf`;
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
    setTimeout(() => window.URL.revokeObjectURL(blobUrl), 10000);

    showToast('Executive PDF assessment report downloaded successfully!', 'success');
  } catch (err) {
    console.error('Failed to generate WeasyPrint PDF report:', err);
    showToast('WeasyPrint service offline. Falling back to browser print dialog.', 'warning');
    window.print();
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = originalHtml;
    }
  }
}

function buildCurrentInterviewPayload() {
  const totalQuestions = questions.length || answers.length;
  const answeredAnswers = answers.filter(a => a && !a.isSkipped && a.predicted_score > 0);
  const answeredCount = answeredAnswers.length;
  const skippedCount = totalQuestions - answeredCount;
  const overallScore = calculateOverallScore();
  const elapsedSec = interviewStartTime ? Math.max(1, Math.round((Date.now() - interviewStartTime) / 1000)) : 0;

  const questionResultsPayload = answers.map((ans, idx) => {
    if (!ans) return null;
    return {
      question_number: idx + 1,
      question: ans.question || `Question ${idx + 1}`,
      reference_answer: ans.reference_answer || null,
      transcript: ans.transcript || null,
      final_score: ans.predicted_score !== undefined ? ans.predicted_score : null,
      semantic_similarity: ans.semantic_similarity !== undefined ? ans.semantic_similarity : null,
      relevance_score: ans.relevance_score !== undefined ? ans.relevance_score : null,
      concept_coverage: ans.concept_coverage !== undefined ? ans.concept_coverage : null,
      completeness: ans.answer_completeness !== undefined ? ans.answer_completeness : (ans.completeness !== undefined ? ans.completeness : null),
      communication_score: ans.speech_analysis?.communication_score !== undefined ? ans.speech_analysis.communication_score : (ans.communication_score !== undefined ? ans.communication_score : null),
      ai_feedback: ans.feedback || ans.ai_feedback || null,
      strengths: ans.strengths || [],
      areas_for_improvement: ans.weaknesses || ans.areas_for_improvement || [],
      speech_analysis: ans.speech_analysis || null,
      visual_analysis: ans.visualAnalysis || ans.visual_analysis || null
    };
  }).filter(Boolean);

  return {
    duration_seconds: elapsedSec,
    overall_score: parseFloat(overallScore.toFixed(1)),
    questions_answered: answeredCount,
    questions_skipped: skippedCount,
    resume_filename: currentUploadedResume?.filename || userProfile?.resume_filename || null,
    parsed_resume: currentUploadedResume?.parsed || userProfile?.parsed_resume || null,
    question_results: questionResultsPayload
  };
}

function goBackHome() {
  document.body.classList.remove('in-interview');
  stopCamera();
  stopSessionTimer();
  currentQuestionIndex = 0;
  answers = [];
  sessionComplete = false;
  interviewStartTime = null;

  if (authToken) {
    navigateToView('dashboard');
  } else {
    navigateToView('landing');
  }
  showToast(authToken ? 'Returned to Dashboard.' : 'Returned to Home.', 'info');
}

async function fetchQuestionsFromBackend() {
  try {
    const hasResume = Boolean(
      (currentUploadedResume && currentUploadedResume.parsed) ||
      (userProfile && userProfile.resume_filename)
    );
    const activeParsed = (currentUploadedResume && currentUploadedResume.parsed)
      ? currentUploadedResume.parsed
      : (hasResume && userProfile ? userProfile.parsed_resume : null);
    const activeSkills = (activeParsed && Array.isArray(activeParsed.skills) && activeParsed.skills.length > 0)
      ? activeParsed.skills
      : (hasResume && userProfile && userProfile.skills ? String(userProfile.skills).split(',').map(s => s.trim()).filter(Boolean) : []);

    const reqPayload = {
      count: currentInterviewConfig.question_count || 5,
      difficulty: currentInterviewConfig.difficulty || 'Medium',
      role: currentInterviewConfig.target_role || '',
      experience_level: currentInterviewConfig.experience_level || 'Mid Level',
      interview_type: currentInterviewConfig.interview_type || 'Technical Interview',
      skills: activeSkills,
      parsed_resume: activeParsed
    };
    console.info('[interview/generate] payload:', JSON.stringify(reqPayload));

    let res = await fetch(`${API_BASE_URL}/interview/generate`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(reqPayload)
    });
    if (!res.ok) {
      res = await fetch(`${API_BASE_URL}/interview/questions`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(reqPayload)
      });
    }

    if (res.ok) {
      const data = await res.json();
      if (data.questions && data.questions.length > 0) {
        questions = data.questions;
        window.currentSessionId = data.session_id || null;
        window.currentSelectionMeta = data.selection_meta || null;
        window.recentInterviewScores = [];
        window.currentMatchedSkills = data.matched_skills || [];
        window.currentUnmatchedSkills = data.unmatched_skills || [];
        window.currentRelaxationNotice = data.relaxation_notice || data.notice || null;

        const relaxBanner = document.getElementById('interview-relaxation-banner');
        const relaxText = document.getElementById('interview-relaxation-text');
        if (relaxBanner && relaxText) {
          if (window.currentRelaxationNotice) {
            relaxText.textContent = window.currentRelaxationNotice;
            relaxBanner.classList.remove('hidden');
          } else {
            relaxText.textContent = '';
            relaxBanner.classList.add('hidden');
          }
        }
        if (window.currentRelaxationNotice) {
          showToast(window.currentRelaxationNotice, 'info');
        } else {
          showToast('Questions selected from our question bank based on your role, level and skills.', 'success');
        }
        updateProgress();
        renderQuestionDeck();
        return;
      }
    }

    // Fallback GET
    const getRes = await fetch(`${API_BASE_URL}/interview/questions?count=${currentInterviewConfig.question_count || 5}&difficulty=${encodeURIComponent(currentInterviewConfig.difficulty || 'Medium')}&role=${encodeURIComponent(currentInterviewConfig.target_role || 'Software Engineer')}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (getRes.ok) {
      const data = await getRes.json();
      if (data.questions && data.questions.length > 0) {
        questions = data.questions;
        window.currentMatchedSkills = data.matched_skills || [];
        window.currentUnmatchedSkills = data.unmatched_skills || [];
        updateProgress();
        renderQuestionDeck();
        return;
      }
    }
  } catch (err) {
    console.warn('Could not fetch questions from API, using default technical question set:', err);
    questions = QUESTIONS;
    updateProgress();
    renderQuestionDeck();
  }
}

let isMicMuted = false;
let isCamOff = false;
let userCameraDisabled = false;
let sessionTimerInterval = null;

function startSessionTimer() {
  stopSessionTimer();
  interviewStartTime = Date.now();
  const timerEl = document.getElementById('topbar-session-timer');
  if (timerEl) timerEl.textContent = '00:00';

  sessionTimerInterval = setInterval(() => {
    if (!interviewStartTime || sessionComplete) return;
    const elapsedSec = Math.floor((Date.now() - interviewStartTime) / 1000);
    const mins = String(Math.floor(elapsedSec / 60)).padStart(2, '0');
    const secs = String(elapsedSec % 60).padStart(2, '0');
    if (timerEl) timerEl.textContent = `${mins}:${secs}`;
  }, 1000);
}

function stopSessionTimer() {
  if (sessionTimerInterval) {
    clearInterval(sessionTimerInterval);
    sessionTimerInterval = null;
  }
}

function toggleMicrophone() {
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

function syncCameraToggleButtonUI() {
  const camBtn = document.getElementById('btn-toggle-cam');
  const camOffPlaceholder = document.getElementById('camera-off-placeholder');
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
    } else {
      camBtn.classList.remove('is-off');
      if (onIcon) onIcon.classList.remove('hidden');
      if (offIcon) offIcon.classList.add('hidden');
    }
  }
}

async function toggleCamera() {
  isCamOff = !isCamOff;
  userCameraDisabled = isCamOff;
  syncCameraToggleButtonUI();

  const hasLiveTrack = Boolean(
    liveVideoStream &&
    liveVideoStream.active &&
    liveVideoStream.getVideoTracks().some(t => t.readyState === 'live')
  );

  if (!isCamOff && !hasLiveTrack) {
    showToast('Turning camera on...', 'info');
    await startLiveWebcamStream(true);
    return;
  }

  if (liveVideoStream) {
    liveVideoStream.getVideoTracks().forEach(track => {
      track.enabled = !isCamOff;
    });
  }

  if (isCamOff) {
    stopFaceMeshProcessing();
    cameraAvailable = false;
    showToast('Camera turned off (audio continues)', 'info');
  } else {
    cameraAvailable = true;
    cameraState = 'active';
    startFaceMeshProcessing();
    showToast('Camera turned on', 'info');
  }
}

function repeatQuestion() {
  if (!questions || !questions[currentQuestionIndex]) return;
  const qText = questions[currentQuestionIndex].question;
  speakQuestionText(qText);
  showToast('AI Interviewer is speaking the question prompt...', 'info');
}

function confirmEndInterview() {
  if (confirm('Are you sure you want to end the interview? Your answered questions will be evaluated in your final report.')) {
    completeInterview();
  }
}

function startInterview() {
  if (!authToken) {
    showToast('Please sign in to start your technical interview.', 'warning');
    showAuthModal('login');
    return;
  }

  document.body.classList.add('in-interview');

  currentQuestionIndex = 0;
  answers = [];
  sessionComplete = false;

  const practiceView = document.getElementById('view-practice');
  if (practiceView) {
    practiceView.classList.remove('session-completed');
  }

  const completionCard = document.getElementById('completion-card');
  if (completionCard) completionCard.classList.add('hidden');

  const mainStage = document.getElementById('interview-main-stage');
  if (mainStage) mainStage.style.display = 'grid';

  const bottomBar = document.getElementById('interview-bottombar');
  if (bottomBar) bottomBar.style.display = 'flex';

  navigateToView('practice');
  runInterviewRoomInitialization();
}

/**
 * Real System Initialization Overlay inside the same Interview Room
 */
async function runInterviewRoomInitialization() {
  const overlay = document.getElementById('interview-init-overlay');
  const statusMsg = document.getElementById('init-status-msg');
  const retryActions = document.getElementById('init-retry-actions');
  const itemCam = document.getElementById('init-item-cam');
  const itemMic = document.getElementById('init-item-mic');
  const itemFace = document.getElementById('init-item-face');
  const itemAI = document.getElementById('init-item-ai');

  if (overlay) overlay.classList.remove('hidden');
  if (retryActions) retryActions.classList.add('hidden');
  if (statusMsg) statusMsg.textContent = 'Verifying hardware and initializing AI environment...';

  // Helper to set check item status
  const setItemStatus = (el, icon, text, isDone = false, isError = false) => {
    if (!el) return;
    el.className = `init-check-item ${isDone ? 'done' : ''} ${isError ? 'error' : ''}`;
    const iconEl = el.querySelector('.init-icon-status');
    const labelEl = el.querySelector('.init-label');
    if (iconEl) iconEl.textContent = icon;
    if (labelEl) labelEl.textContent = text;
  };

  let camSuccess = false;
  let micSuccess = false;
  isCamOff = userCameraDisabled;
  syncCameraToggleButtonUI();

  // 1. Camera Initialization (Optional — audio interview always continues)
  if (userCameraDisabled) {
    setItemStatus(itemCam, '✓', 'Camera turned off (optional — audio mode active)', true);
    await startLiveWebcamStream(false);
  } else {
    setItemStatus(itemCam, '⏳', 'Connecting live camera stream (optional)...');
    try {
      await startLiveWebcamStream();
      if (cameraState === 'active') {
        camSuccess = true;
        setItemStatus(itemCam, '✓', 'Camera stream connected and active', true);
      } else {
        setItemStatus(itemCam, '✓', 'Camera unavailable (optional — audio mode active)', true);
      }
    } catch (e) {
      setItemStatus(itemCam, '✓', 'Camera unavailable (optional — audio mode active)', true);
    }
  }

  // 2. Microphone Readiness Check (Permissions requested only on Start Recording)
  setItemStatus(itemMic, '⏳', 'Checking microphone hardware availability...');
  try {
    if (navigator.mediaDevices && navigator.mediaDevices.enumerateDevices) {
      const devices = await navigator.mediaDevices.enumerateDevices();
      const hasMic = devices.some(d => d.kind === 'audioinput');
      if (hasMic) {
        micSuccess = true;
        setItemStatus(itemMic, '✓', 'Microphone hardware detected (prompt on Start Answer)', true);
      } else {
        micSuccess = true;
        setItemStatus(itemMic, '✓', 'Microphone ready (permission prompted on Start Answer)', true);
      }
    } else {
      micSuccess = true;
      setItemStatus(itemMic, '✓', 'Microphone ready (permission prompted on Start Answer)', true);
    }
  } catch (e) {
    micSuccess = true;
    setItemStatus(itemMic, '✓', 'Microphone will be requested when recording starts', true);
  }

  // 3. MediaPipe Face Tracking
  setItemStatus(itemFace, '⏳', 'Initializing MediaPipe 3D Landmark Tracking...');
  await new Promise(r => setTimeout(r, 400));
  if (!camSuccess || userCameraDisabled) {
    setItemStatus(itemFace, '✓', 'Visual tracking paused (optional — audio evaluation active)', true);
  } else if (isMediaPipeReady || typeof window.FaceMesh !== 'undefined') {
    setItemStatus(itemFace, '✓', 'MediaPipe face & landmark tracking active', true);
  } else {
    setItemStatus(itemFace, '✓', 'Visual tracking active (standard CV mode)', true);
  }

  // 4. Personalized AI Questions
  setItemStatus(itemAI, '⏳', 'Fetching personalized technical interview questions...');
  try {
    await fetchQuestionsFromBackend();
    setItemStatus(itemAI, '✓', `AI interviewer ready (${questions.length} questions loaded)`, true);
  } catch (e) {
    setItemStatus(itemAI, '✓', `AI interviewer ready (standard technical track)`, true);
  }

  // Check overall initialization health (Microphone is required; Camera is optional)
  if (!micSuccess) {
    if (statusMsg) statusMsg.textContent = 'Microphone access is required for the AI live interview.';
    if (retryActions) retryActions.classList.remove('hidden');

    const retryBtn = document.getElementById('btn-init-retry');
    if (retryBtn) retryBtn.onclick = () => runInterviewRoomInitialization();

    const skipBtn = document.getElementById('btn-init-skip');
    if (skipBtn) skipBtn.onclick = () => {
      if (overlay) overlay.classList.add('hidden');
      startSessionTimer();
      loadQuestion(0);
    };
    return;
  }

  if (statusMsg) statusMsg.textContent = '✓ Your interview environment is ready. Good luck!';

  setTimeout(() => {
    if (overlay) overlay.classList.add('hidden');
    startSessionTimer();
    loadQuestion(0);
    showToast('Interview started! Question 1 is ready.', 'success');
  }, 600);
}

/**
 * Load a question by index into the UI
 */
function loadQuestion(index) {
  if (index < 0 || index >= questions.length) return;

  cleanupAudioRecordingResources();

  currentQuestionIndex = index;
  recordedAudioBlob = null;
  currentDraftAudioBlob = null;
  currentDraftTranscript = '';
  currentDraftSpeechAnalysis = null;
  currentQuestionAttempt = 1;
  audioChunks = [];
  liveInterimTranscript = '';

  const q = questions[index];

  // Show Question Card, Hide Review and Result Cards
  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');
  const reviewCard = document.getElementById('transcript-review-card');
  const qResultCard = document.getElementById('question-result-card');
  if (qCard) qCard.classList.remove('hidden');
  if (reviewCard) reviewCard.classList.add('hidden');
  if (qResultCard) qResultCard.classList.add('hidden');
  if (typeof hideEvaluationLoadingStage === 'function') hideEvaluationLoadingStage();
  const transEditor = document.getElementById('transcript-edit-input');
  if (transEditor) transEditor.value = '';

  const liveInput = document.getElementById('live-answer-input');
  if (liveInput) liveInput.value = '';
  const directSubmitBtn = document.getElementById('btn-submit-direct-typed');
  if (directSubmitBtn) directSubmitBtn.classList.add('hidden');

  // Reset Live Transcript Display
  const ltpStatus = document.getElementById('ltp-live-status');
  if (ltpStatus) {
    ltpStatus.textContent = '🎙 Ready to listen';
    ltpStatus.classList.remove('listening');
  }
  const ltpPlaceholder = document.getElementById('ltp-placeholder');
  if (ltpPlaceholder) {
    ltpPlaceholder.classList.remove('hidden');
    ltpPlaceholder.textContent = 'Click "Start Answer" below and speak into your microphone. Your spoken response will transcribe here in real time...';
  }
  const ltpText = document.getElementById('ltp-text');
  if (ltpText) {
    ltpText.classList.add('hidden');
    ltpText.textContent = '';
  }

  if (document.getElementById('question-number-badge')) {
    document.getElementById('question-number-badge').textContent = `QUESTION ${String(index + 1).padStart(2, '0')} OF ${String(questions.length).padStart(2, '0')}`;
  }
  if (document.getElementById('topbar-q-counter')) {
    document.getElementById('topbar-q-counter').textContent = `Question ${index + 1} of ${questions.length}`;
  }
  if (document.getElementById('question-text')) {
    document.getElementById('question-text').textContent = `"${q.question}"`;
  }
  if (document.getElementById('question-difficulty')) {
    const diff = q.difficulty || 'Intermediate';
    const diffEl = document.getElementById('question-difficulty');
    diffEl.textContent = diff;
    diffEl.className = `q-badge q-badge-difficulty badge-difficulty-${diff.toLowerCase()}`;
  }
    if (document.getElementById('qh-track-chip')) {
    const role = (currentInterviewConfig.target_role || 'Frontend & Web Development').toLowerCase();
    const track = (role.includes('front') || role.includes('web')) 
      ? 'FRONTEND & WEB DEVELOPMENT TRACK' 
      : `${(currentInterviewConfig.target_role || 'Technical').toUpperCase()} TRACK`;
    document.getElementById('qh-track-chip').innerHTML = `&lt;/&gt; ${track}`;
  }
  if (document.getElementById('question-category')) {
    document.getElementById('question-category').textContent = q.category || 'General';
  }
  if (document.getElementById('qh-track-chip')) {
    document.getElementById('qh-track-chip').textContent = `${q.category || 'Technical'} Track`;
  }
  if (document.getElementById('itb-track-label')) {
    document.getElementById('itb-track-label').textContent = `${q.category || 'Technical'} Track`;
  }
  if (document.getElementById('question-subhint')) {
    document.getElementById('question-subhint').textContent = 'Take your time. Explain clearly and give examples where relevant.';
  }

  const percent = Math.round(((index + 1) / questions.length) * 100);
  if (document.getElementById('topbar-progress-fill')) {
    document.getElementById('topbar-progress-fill').style.width = `${percent}%`;
  }

  if (document.getElementById('completion-card')) document.getElementById('completion-card').classList.add('hidden');

  switchUIState(UI_STATES.IDLE);
  updateProgress();

  // Automatically speak the interview question in friendly female voice before candidate starts answering
  setTimeout(() => {
    speakQuestionText(q.question);
  }, 400);
}

/**
 * Update Sidebar Progress Panel Dynamically
 */
function updateProgress() {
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
}

/**
 * Render Question Deck items in sidebar
 */
function renderQuestionDeck() {
  updateProgress();
}

// ==========================================================================
// 5. AUDIO RECORDING ENGINE
// ==========================================================================

function initRecordingEngine() {
  const liveInput = document.getElementById('live-answer-input');
  const directSubmitBtn = document.getElementById('btn-submit-direct-typed');

  if (liveInput) {
    liveInput.addEventListener('input', (e) => {
      const val = e.target.value;
      currentDraftTranscript = val;
      const transInput = document.getElementById('transcript-edit-input');
      if (transInput) transInput.value = val;
      if (directSubmitBtn) {
        if (val.trim().length >= 5) {
          directSubmitBtn.classList.remove('hidden');
        } else {
          directSubmitBtn.classList.add('hidden');
        }
      }
    });
  }

  if (directSubmitBtn) {
    directSubmitBtn.onclick = () => {
      submitFinalCandidateAnswer();
    };
  }

  const startMicBtn = document.getElementById('btn-start-mic');
  if (startMicBtn) startMicBtn.onclick = startRecording;

  const startRecBtn = document.getElementById('btn-start-record-action');
  if (startRecBtn) startRecBtn.onclick = startRecording;

  const stopRecBtn = document.getElementById('btn-stop-record-action');
  if (stopRecBtn) stopRecBtn.onclick = stopRecording;

  const nextQBtn = document.getElementById('btn-next-question-action');
  if (nextQBtn) nextQBtn.onclick = goToNextQuestion;

  const rerecordBtn = document.getElementById('btn-rerecord');
  if (rerecordBtn) rerecordBtn.onclick = resetCurrentQuestionState;

  const submitBtn = document.getElementById('btn-submit-answer');
  if (submitBtn) submitBtn.onclick = submitFinalCandidateAnswer;

  // Stage 1: Review & Retry Controls
  const reviewRerecordBtn = document.getElementById('btn-review-rerecord');
  if (reviewRerecordBtn) reviewRerecordBtn.onclick = handleReRecordCurrentDraft;

  const ctrlReviewRerecordBtn = document.getElementById('btn-ctrl-review-rerecord');
  if (ctrlReviewRerecordBtn) ctrlReviewRerecordBtn.onclick = handleReRecordCurrentDraft;

  const reviewEditBtn = document.getElementById('btn-review-edit');
  if (reviewEditBtn) reviewEditBtn.onclick = handleFocusEditTranscript;

  const reviewSubmitBtn = document.getElementById('btn-review-submit');
  if (reviewSubmitBtn) reviewSubmitBtn.onclick = submitVoiceRecordingAndAnswer;

  const ctrlReviewSubmitBtn = document.getElementById('btn-ctrl-review-submit');
  if (ctrlReviewSubmitBtn) ctrlReviewSubmitBtn.onclick = submitVoiceRecordingAndAnswer;

  const retryBtn = document.getElementById('btn-error-retry');
  if (retryBtn) retryBtn.onclick = resetCurrentQuestionState;

  const ctrlRetryBtn = document.getElementById('btn-ctrl-retry');
  if (ctrlRetryBtn) ctrlRetryBtn.onclick = resetCurrentQuestionState;

  const ctrlSavedRerecordBtn = document.getElementById('btn-ctrl-saved-rerecord');
  if (ctrlSavedRerecordBtn) ctrlSavedRerecordBtn.onclick = handleReRecordCurrentQuestion;

  const copyBtn = document.getElementById('btn-copy-transcript');
  if (copyBtn) copyBtn.onclick = copyTranscriptToClipboard;

  const toggleMicBtn = document.getElementById('btn-toggle-mic');
  if (toggleMicBtn) toggleMicBtn.onclick = toggleMicrophone;

  const toggleCamBtn = document.getElementById('btn-toggle-cam');
  if (toggleCamBtn) toggleCamBtn.onclick = toggleCamera;

  const repeatQBtn = document.getElementById('btn-repeat-question');
  if (repeatQBtn) repeatQBtn.onclick = repeatQuestion;

  const exitBtn = document.getElementById('btn-exit-interview');
  if (exitBtn) exitBtn.onclick = confirmEndInterview;

  const fullscreenBtn = document.getElementById('btn-toggle-fullscreen');
  if (fullscreenBtn && !fullscreenBtn._bound) {
    fullscreenBtn._bound = true;
    fullscreenBtn.onclick = () => {
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(() => {});
        fullscreenBtn.classList.add('active');
      } else {
        if (document.exitFullscreen) {
          document.exitFullscreen().catch(() => {});
          fullscreenBtn.classList.remove('active');
        }
      }
    };
  }

  const backQuestionsBtn = document.getElementById('btn-interview-back-questions');
  if (backQuestionsBtn && !backQuestionsBtn._bound) {
    backQuestionsBtn._bound = true;
    backQuestionsBtn.onclick = () => {
      if (confirm('Return to interview setup? Your current session progress will be preserved.')) {
        navigateToView('interview-setup');
      }
    };
  }

  const navAnalyticsBtn = document.getElementById('nav-analytics-btn');
  if (navAnalyticsBtn && !navAnalyticsBtn._bound) {
    navAnalyticsBtn._bound = true;
    navAnalyticsBtn.onclick = () => navigateToView('analytics');
  }
}

function switchUIState(targetState) {
  // Sync state buttons in bottom control bar
  const stateIdle = document.getElementById('ctrl-state-idle');
  const stateRec = document.getElementById('ctrl-state-recording');
  const stateReview = document.getElementById('ctrl-state-review');
  const stateProc = document.getElementById('ctrl-state-processing');
  const stateSaved = document.getElementById('ctrl-state-saved');
  const stateErr = document.getElementById('ctrl-state-error');

  const asiIndicator = document.getElementById('answer-state-indicator');
  const asiText = document.getElementById('asi-state-text');
  const asiIcon = document.getElementById('asi-mic-icon');
  const asiDot = document.querySelector('.asi-live-dot');
  const qAnsState = document.getElementById('question-ans-state');
  const waveformWrap = document.getElementById('waveform-wrap');
  const liveTranscriptPanel = document.getElementById('live-transcript-panel');
  const reviewCard = document.getElementById('transcript-review-card');
  const qResultCard = document.getElementById('question-result-card');
  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');

  // Top Progress Header Status Chip
  const chipLive = document.getElementById('chip-live-status');
  const chipLiveText = document.getElementById('live-chip-text');

  // Hide all bottom action groups first
  if (stateIdle) stateIdle.classList.add('hidden');
  if (stateRec) stateRec.classList.add('hidden');
  if (stateReview) stateReview.classList.add('hidden');
  if (stateProc) stateProc.classList.add('hidden');
  if (stateSaved) stateSaved.classList.add('hidden');
  if (stateErr) stateErr.classList.add('hidden');

  const ltpStatus = document.getElementById('ltp-live-status');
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

  } else if (targetState === UI_STATES.ERROR) {
    if (stateErr) stateErr.classList.remove('hidden');
    if (asiText) asiText.textContent = 'Recording error';
    if (asiIcon) asiIcon.textContent = '⚠️';
    if (asiIndicator) asiIndicator.classList.remove('listening');
    if (asiDot) asiDot.className = 'asi-live-dot';
    if (qAnsState) {
      qAnsState.textContent = '⚠️ Retry needed';
      qAnsState.className = 'q-badge q-badge-status status-error';
    }
    if (waveformWrap) waveformWrap.classList.add('hidden');
    if (liveTranscriptPanel) liveTranscriptPanel.classList.remove('is-recording');

    if (chipLive) chipLive.className = 'iph-chip iph-chip-live';
    if (chipLiveText) chipLiveText.textContent = 'ERROR';
  }
}

function resetCurrentQuestionState() {
  stopTimer();
  stopAudioVisualizer();
  audioChunks = [];
  recordedAudioBlob = null;
  recordingDurationSeconds = 0;

  hideNoAnswerWarning();
  if (document.getElementById('results-card')) document.getElementById('results-card').classList.add('hidden');
  switchUIState(UI_STATES.IDLE);
}

let liveSpeechRecognizer = null;
let liveInterimTranscript = '';

/**
 * Live Browser Speech Recognition for Interim Transcript
 */
function startLiveSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const ltpStatus = document.getElementById('ltp-live-status');
  const ltpPlaceholder = document.getElementById('ltp-placeholder');
  const ltpText = document.getElementById('ltp-text');
  const scrollBox = document.getElementById('live-transcript-box');

  liveInterimTranscript = '';

  if (ltpStatus) {
    ltpStatus.textContent = '● Listening...';
    ltpStatus.classList.add('listening');
  }

  if (!SpeechRecognition) {
    if (ltpPlaceholder) {
      ltpPlaceholder.textContent = 'Listening... (Your final Whisper transcript will appear upon clicking Finish Answer)';
    }
    return;
  }

  try {
    liveSpeechRecognizer = new SpeechRecognition();
    liveSpeechRecognizer.continuous = true;
    liveSpeechRecognizer.interimResults = true;
    liveSpeechRecognizer.lang = 'en-US';

    liveSpeechRecognizer.onresult = (event) => {
      if (!isRecordingAudio) return;
      let fullText = '';
      for (let i = 0; i < event.results.length; i++) {
        fullText += event.results[i][0].transcript + ' ';
      }
      liveInterimTranscript = fullText.trim();
      currentDraftTranscript = liveInterimTranscript;

      const liveInput = document.getElementById('live-answer-input');
      if (liveInput) {
        liveInput.value = liveInterimTranscript;
      }

      if (ltpPlaceholder) ltpPlaceholder.classList.add('hidden');
      if (ltpText) {
        ltpText.classList.remove('hidden');
        ltpText.textContent = liveInterimTranscript;
      }
      if (scrollBox) {
        scrollBox.scrollTop = scrollBox.scrollHeight;
      }
    };

    liveSpeechRecognizer.onerror = (e) => {
      console.warn('Live SpeechRecognition error:', e);
    };

    liveSpeechRecognizer.start();
  } catch (e) {
    console.warn('SpeechRecognition initialization error:', e);
    if (ltpPlaceholder) {
      ltpPlaceholder.textContent = 'Listening... (Your final Whisper transcript will appear upon clicking Finish Answer)';
    }
  }
}

function stopLiveSpeechRecognition() {
  if (liveSpeechRecognizer) {
    try {
      liveSpeechRecognizer.stop();
    } catch (e) {}
    liveSpeechRecognizer = null;
  }
  const ltpStatus = document.getElementById('ltp-live-status');
  if (ltpStatus) {
    ltpStatus.textContent = 'Transcribing with Whisper...';
    ltpStatus.classList.remove('listening');
  }
}

function cleanupAudioRecordingResources() {
  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    try {
      mediaRecorder.stop();
    } catch (e) {
      console.warn('Error stopping mediaRecorder during cleanup:', e);
    }
  }
  mediaRecorder = null;
  isRecordingAudio = false;

  if (window.activeAudioStream) {
    try {
      window.activeAudioStream.getTracks().forEach(track => {
        track.stop();
      });
    } catch (e) {
      console.warn('Error stopping audio tracks during cleanup:', e);
    }
    window.activeAudioStream = null;
  }

  stopTimer();

  if (currentAudioPreviewUrl) {
    try {
      URL.revokeObjectURL(currentAudioPreviewUrl);
    } catch (e) {}
    currentAudioPreviewUrl = null;
  }

  const audioPreview = document.getElementById('audio-playback-preview');
  if (audioPreview) {
    audioPreview.pause();
    audioPreview.removeAttribute('src');
    audioPreview.load();
  }

  audioChunks = [];
  recordedAudioBlob = null;
  isSubmittingRecording = false;
  toggleRecordingButtonsState(true);
}

function showVoiceErrorState(title, message) {
  const ctrlErrorText = document.getElementById('ctrl-error-text');
  if (ctrlErrorText) {
    ctrlErrorText.textContent = `${title}: ${message}`;
  }
  switchUIState(UI_STATES.ERROR);
}

function toggleRecordingButtonsState(enabled) {
  const submitBtns = [
    document.getElementById('btn-review-submit'),
    document.getElementById('btn-ctrl-review-submit'),
    document.getElementById('btn-review-rerecord'),
    document.getElementById('btn-ctrl-review-rerecord')
  ];
  submitBtns.forEach(btn => {
    if (btn) {
      btn.disabled = !enabled;
      if (!enabled) {
        btn.classList.add('btn-submitting');
      } else {
        btn.classList.remove('btn-submitting');
      }
    }
  });
}

function stopRecording() {
  if (!isRecordingAudio && (!mediaRecorder || mediaRecorder.state === 'inactive')) {
    return;
  }
  isRecordingAudio = false;

  if (mediaRecorder && mediaRecorder.state !== 'inactive') {
    try {
      mediaRecorder.stop();
    } catch (e) {
      console.warn('Error stopping mediaRecorder:', e);
    }
  }

  // Release microphone hardware immediately
  if (window.activeAudioStream) {
    try {
      window.activeAudioStream.getTracks().forEach(t => t.stop());
    } catch (e) {}
    window.activeAudioStream = null;
  }

  stopLiveSpeechRecognition();
  stopTimer();
  stopAudioVisualizer();
}

async function startRecording() {
  // 1. Prevent simultaneous recordings
  if (isRecordingAudio) {
    console.warn('Audio recording is already in progress.');
    return;
  }
  if (isProcessing || isSubmittingRecording) {
    showToast('Please wait for current operation to finish.', 'warning');
    return;
  }

  // 2. Validate browser recording environment
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || typeof window.MediaRecorder === 'undefined') {
    showToast('Audio recording is not supported in this browser. Please use Chrome, Edge, or Firefox.', 'error');
    showVoiceErrorState('Browser Unsupported', 'Your browser does not support HTML5 MediaRecorder. Please open this application in Google Chrome, Microsoft Edge, or Mozilla Firefox.');
    return;
  }

  try {
    audioChunks = [];
    recordingDurationSeconds = 0;

    // 3. Request microphone permission ONLY on user click
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
        channelCount: { ideal: 1 },
        sampleRate: { ideal: 16000 }
      }
    });

    window.activeAudioStream = stream;

    if (isMicMuted) {
      stream.getAudioTracks().forEach(t => t.enabled = false);
    }

    setupAudioContext(stream);

    // 4. Negotiate supported audio format
    let chosenMime = '';
    if (MediaRecorder.isTypeSupported('audio/webm;codecs=opus')) {
      chosenMime = 'audio/webm;codecs=opus';
    } else if (MediaRecorder.isTypeSupported('audio/webm')) {
      chosenMime = 'audio/webm';
    } else if (MediaRecorder.isTypeSupported('audio/mp4')) {
      chosenMime = 'audio/mp4';
    } else if (MediaRecorder.isTypeSupported('audio/ogg;codecs=opus')) {
      chosenMime = 'audio/ogg;codecs=opus';
    }

    recordedAudioMimeType = chosenMime || 'audio/webm';
    const mrOptions = chosenMime
      ? { mimeType: chosenMime, audioBitsPerSecond: 128000 }
      : { audioBitsPerSecond: 128000 };

    try {
      mediaRecorder = new MediaRecorder(stream, mrOptions);
    } catch (optsErr) {
      mediaRecorder = new MediaRecorder(stream, chosenMime ? { mimeType: chosenMime } : {});
    }

    mediaRecorder.ondataavailable = (e) => {
      if (e.data && e.data.size > 0) {
        audioChunks.push(e.data);
      }
    };

    mediaRecorder.onstop = () => {
      isRecordingAudio = false;
      stopAudioVisualizer();
      stopCVSampling();
      stopLiveSpeechRecognition();

      // Release microphone tracks immediately
      if (window.activeAudioStream) {
        try {
          window.activeAudioStream.getTracks().forEach(t => t.stop());
        } catch (e) {}
        window.activeAudioStream = null;
      }

      // 5. Client-side Duration Validation (Minimum 1.0s)
      if (recordingDurationSeconds < MIN_RECORDING_DURATION_SECONDS) {
        cleanupAudioRecordingResources();
        showToast('Recording was too short (< 1s). Please speak your answer.', 'warning');
        switchUIState(UI_STATES.IDLE);
        return;
      }

      const finalBlobType = recordedAudioMimeType || 'audio/webm';
      const audioBlob = new Blob(audioChunks, { type: finalBlobType });
      recordedAudioBlob = audioBlob;

      // 6. Client-side Size Validation (Minimum > 100 bytes)
      if (!audioBlob || audioBlob.size <= 100) {
        cleanupAudioRecordingResources();
        showToast('Recording is empty (0 bytes). Please check your microphone and speak clearly.', 'error');
        switchUIState(UI_STATES.IDLE);
        return;
      }

      // 7. Client-side Size Validation (Maximum 25 MB)
      if (audioBlob.size > MAX_AUDIO_UPLOAD_BYTES) {
        cleanupAudioRecordingResources();
        showToast('Recording exceeds maximum upload limit of 25 MB. Please record a shorter answer.', 'error');
        switchUIState(UI_STATES.IDLE);
        return;
      }

      // 8. Audio Playback Preview Setup (revoke old URL to prevent memory leaks)
      if (currentAudioPreviewUrl) {
        try { URL.revokeObjectURL(currentAudioPreviewUrl); } catch (e) {}
      }
      currentAudioPreviewUrl = URL.createObjectURL(audioBlob);

      const previewPlayer = document.getElementById('audio-playback-preview');
      if (previewPlayer) {
        previewPlayer.src = currentAudioPreviewUrl;
        previewPlayer.load();
      }

      const durationText = document.getElementById('recorded-duration-text');
      if (durationText) {
        durationText.textContent = `Duration: ${formatDuration(recordingDurationSeconds)}`;
      }

      // Automatically transcribe spoken audio with backend Whisper AI
      transcribeAudioForCandidateReview();
    };

    mediaRecorder.start(250);
    isRecordingAudio = true;
    startTimer();
    startCVSampling();
    startLiveSpeechRecognition();
    switchUIState(UI_STATES.RECORDING);

  } catch (err) {
    isRecordingAudio = false;
    console.error('Microphone access failed:', err);
    if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
      showToast('Microphone permission was denied. Please allow microphone access in your browser settings.', 'error');
      showVoiceErrorState('Microphone Permission Denied', 'Microphone access is blocked. Please click the permissions icon in your browser address bar to allow microphone access, then try again.');
    } else if (err.name === 'NotFoundError' || err.name === 'DevicesNotFoundError') {
      showToast('No microphone detected on your device.', 'error');
      showVoiceErrorState('No Microphone Detected', 'No audio input hardware was found. Please connect a working microphone.');
    } else if (err.name === 'NotReadableError' || err.name === 'TrackStartError') {
      showToast('Microphone is currently in use by another application.', 'error');
      showVoiceErrorState('Microphone In Use', 'Another application is using your microphone. Please close other audio apps and try again.');
    } else {
      showToast('Failed to access microphone: ' + (err.message || 'Unknown error'), 'error');
      showVoiceErrorState('Microphone Error', 'Failed to initialize microphone: ' + (err.message || 'Check audio hardware settings.'));
    }
  }
}

function presentAudioRecordingForReview() {
  const transEditor = document.getElementById('transcript-edit-input');
  const wordCountEl = document.getElementById('trc-word-count');
  const liveInput = document.getElementById('live-answer-input');

  // Prioritize Whisper transcript, then user-typed answer, then speech recognition
  currentDraftTranscript = currentDraftTranscript || (liveInput ? liveInput.value.trim() : '') || liveInterimTranscript || '';

  const validateSubmitBtn = () => {
    const text = transEditor ? transEditor.value.trim() : '';
    const words = text ? text.split(/\s+/).filter(Boolean).length : 0;
    if (wordCountEl) wordCountEl.textContent = `${words} words`;

    const isValid = text.length >= 5 && !isSubmittingRecording && !isProcessing;
    const submitBtns = [
      document.getElementById('btn-review-submit'),
      document.getElementById('btn-ctrl-review-submit')
    ];
    submitBtns.forEach(btn => {
      if (btn) {
        btn.disabled = !isValid;
        if (!isValid) {
          btn.classList.add('btn-disabled');
          btn.title = text.length < 5 ? 'Please provide an answer (min 5 characters) to submit' : 'Submission in progress...';
        } else {
          btn.classList.remove('btn-disabled');
          btn.title = 'Submit answer for AI evaluation';
        }
      }
    });
  };

  if (transEditor) {
    transEditor.value = currentDraftTranscript;
    transEditor.oninput = () => {
      currentDraftTranscript = transEditor.value;
      if (liveInput) liveInput.value = currentDraftTranscript;
      validateSubmitBtn();
    };
  }
  if (liveInput && currentDraftTranscript) {
    liveInput.value = currentDraftTranscript;
  }
  validateSubmitBtn();

  // Populate telemetry pills
  const wpmBadge = document.getElementById('trc-badge-wpm');
  const fillersBadge = document.getElementById('trc-badge-fillers');
  const fluencyBadge = document.getElementById('trc-badge-fluency');
  if (wpmBadge) wpmBadge.textContent = `Duration: ${formatDuration(recordingDurationSeconds)}`;
  if (fillersBadge) fillersBadge.textContent = `Attempt: #${currentQuestionAttempt}`;
  if (fluencyBadge) fluencyBadge.textContent = `Status: Ready for submission`;

  switchUIState(UI_STATES.REVIEW);
  showToast('Recording complete! You can listen to playback, re-record, or submit your answer.', 'info');
}

async function submitVoiceRecordingAndAnswer() {
  if (isSubmittingRecording || isProcessing) {
    console.warn('Submission already in progress. Preventing duplicate submission.');
    return;
  }

  const transEditor = document.getElementById('transcript-edit-input');
  const candidateText = transEditor ? transEditor.value.trim() : (currentDraftTranscript || '').trim();

  // If candidate typed or edited text and no audio blob exists, proceed with text evaluation directly
  if (!recordedAudioBlob || recordedAudioBlob.size <= 100) {
    if (candidateText && candidateText.length >= 5) {
      return await submitFinalCandidateAnswer();
    }
    showToast('Please record your answer or provide a written response before submitting.', 'warning');
    return;
  }

  isSubmittingRecording = true;
  toggleRecordingButtonsState(false);

  try {
    const currentQ = questions[currentQuestionIndex] || { id: null, question: "" };
    const formData = new FormData();
    const ext = (recordedAudioBlob.type && recordedAudioBlob.type.includes('webm')) ? 'webm' :
                ((recordedAudioBlob.type && recordedAudioBlob.type.includes('mp4')) ? 'mp4' : 'wav');
    const filename = `recording_q${currentQ.id || currentQuestionIndex + 1}_${Date.now()}.${ext}`;

    formData.append('audio', recordedAudioBlob, filename);
    if (currentQ.id) {
      formData.append('question_id', currentQ.id.toString());
    }
    formData.append('duration_seconds', recordingDurationSeconds.toString());

    // Step 4: Validate audio upload on the backend
    const uploadRes = await fetch(`${API_BASE_URL}/interview/audio/upload`, {
      method: 'POST',
      body: formData
    });

    if (!uploadRes.ok) {
      const errData = await uploadRes.json().catch(() => ({}));
      console.warn('Audio validation warning:', errData.detail);
    }

    // Proceed to ML evaluation
    await submitFinalCandidateAnswer();

  } catch (err) {
    console.error('Audio upload error, proceeding with ML evaluation:', err);
    await submitFinalCandidateAnswer();
  } finally {
    isSubmittingRecording = false;
    toggleRecordingButtonsState(true);
  }
}

function startCVSampling() {
  visualSession = {
    totalSamples: 0,
    faceDetectedSamples: 0,
    faceMissingSamples: 0,
    lookingAtCameraSamples: 0,
    lookingAwaySamples: 0,
    headOrientationCounts: { center: 0, left: 0, right: 0, up: 0, down: 0 },
    expressionCounts: { neutral: 0, speaking: 0, expressive: 0 },
    multipleFaceEvents: 0
  };

  if (!sampleCanvas) {
    sampleCanvas = document.createElement('canvas');
    sampleCanvas.width = 320;
    sampleCanvas.height = 240;
  }

  cvSamplingIntervalId = setInterval(sampleWebcamFrame, 500);
}

function stopCVSampling() {
  if (cvSamplingIntervalId) {
    clearInterval(cvSamplingIntervalId);
    cvSamplingIntervalId = null;
  }
}

function sampleWebcamFrame() {
  const statusPill = document.getElementById('live-cv-status');
  const videoEl = document.getElementById('live-camera-video') || document.getElementById('live-webcam-video') || document.querySelector('video');

  if (!videoEl || videoEl.paused || videoEl.ended || videoEl.readyState < 2) {
    cameraAvailable = false;
    return;
  }

  cameraAvailable = true;

  // Use MediaPipe 3D Landmark FaceMesh
  if (isMediaPipeReady && faceMeshInstance) {
    try {
      faceMeshInstance.send({ image: videoEl });
      return;
    } catch (e) {
      console.warn('MediaPipe frame processing fallback:', e);
    }
  } else if (!isMediaPipeReady && typeof window.FaceMesh !== 'undefined') {
    initMediaPipeFaceMesh();
  }

  // Fallback Canvas Heuristic Sampling if MediaPipe is loading/offline
  const ctx = sampleCanvas.getContext('2d');
  ctx.drawImage(videoEl, 0, 0, 320, 240);

  let imgData = null;
  try {
    imgData = ctx.getImageData(0, 0, 320, 240);
  } catch (e) {
    return;
  }

  const data = imgData.data;
  let skinPixels = 0;
  let sumX = 0;
  let sumY = 0;

  for (let i = 0; i < data.length; i += 16) {
    const r = data[i];
    const g = data[i + 1];
    const b = data[i + 2];

    if (r > 60 && g > 40 && b > 20 && (Math.max(r, g, b) - Math.min(r, g, b) > 15) && Math.abs(r - g) > 15 && r > g && r > b) {
      skinPixels++;
      const pixelIdx = i / 4;
      const x = pixelIdx % 320;
      const y = Math.floor(pixelIdx / 320);
      sumX += x;
      sumY += y;
    }
  }

  visualSession.totalSamples++;

  if (skinPixels > 150) {
    visualSession.faceDetectedSamples++;
    const avgX = sumX / skinPixels;
    const avgY = sumY / skinPixels;

    let orientation = 'center';
    if (avgX < 110) { orientation = 'left'; visualSession.lookingAwaySamples++; }
    else if (avgX > 210) { orientation = 'right'; visualSession.lookingAwaySamples++; }
    else if (avgY > 150) { orientation = 'down'; visualSession.lookingAwaySamples++; }
    else { visualSession.lookingAtCameraSamples++; }

    visualSession.headOrientationCounts[orientation] = (visualSession.headOrientationCounts[orientation] || 0) + 1;
    visualSession.expressionCounts['neutral'] = (visualSession.expressionCounts['neutral'] || 0) + 1;

    drawFallbackFaceBox((avgX / 320) * (videoEl.clientWidth || 640), (avgY / 240) * (videoEl.clientHeight || 480), 55, videoEl);

    updateVisualStateUI({
      cameraStatus: 'active',
      faceDetected: true,
      headPose: orientation.toUpperCase(),
      attention: orientation === 'center' ? 'LOOKING AT CAMERA' : 'LOOKING AWAY'
    });

    if (statusPill) {
      statusPill.textContent = `Face Detected · ${orientation.toUpperCase()}`;
      statusPill.className = 'live-cv-badge active';
    }
  } else {
    visualSession.faceMissingSamples++;
    clearFaceOverlayCanvas();
    updateVisualStateUI({
      cameraStatus: 'active',
      faceDetected: false,
      headPose: 'UNKNOWN',
      attention: 'INSUFFICIENT DATA'
    });
    if (statusPill) {
      statusPill.textContent = '⚠️ Face Missing';
      statusPill.className = 'live-cv-badge warning';
    }
  }
}

function finalizeVisualAnalysis() {
  const total = visualSession.totalSamples;
  const detected = visualSession.faceDetectedSamples;
  const missing = visualSession.faceMissingSamples;
  const atCamera = visualSession.lookingAtCameraSamples;
  const lookingAway = visualSession.lookingAwaySamples;

  if (!cameraAvailable || total < 3 || (detected === 0 && missing === 0)) {
    return {
      status: "insufficient_visual_data",
      face_presence_pct: 0.0,
      camera_attention_pct: 0.0,
      looking_away_count: 0,
      primary_orientation: "N/A",
      head_pose_distribution: "Insufficient visual data",
      expression_summary: "Expression analysis unavailable",
      visual_attention_score: 0.0,
      message: "Insufficient webcam sampling data."
    };
  }

  const face_presence_pct = parseFloat(((detected / total) * 100).toFixed(1));
  const camera_attention_pct = parseFloat(((atCamera / total) * 100).toFixed(1));

  let primary_orientation = "Center";
  let maxC = 0;
  const poseParts = [];

  for (const [pose, cnt] of Object.entries(visualSession.headOrientationCounts)) {
    if (cnt > maxC) { maxC = cnt; primary_orientation = pose.charAt(0).toUpperCase() + pose.slice(1); }
    if (cnt > 0) {
      const pct = ((cnt / total) * 100).toFixed(1);
      poseParts.push(`${pose.charAt(0).toUpperCase() + pose.slice(1)} (${pct}%)`);
    }
  }

  const head_pose_distribution = poseParts.length > 0 ? poseParts.join(", ") : "Center (100%)";

  const exprParts = [];
  const totalExpr = Object.values(visualSession.expressionCounts).reduce((a, b) => a + b, 0);
  if (totalExpr > 0) {
    for (const [expr, cnt] of Object.entries(visualSession.expressionCounts)) {
      if (cnt > 0) {
        const pct = ((cnt / totalExpr) * 100).toFixed(1);
        const label = expr === 'neutral' ? 'Neutral / Attentive' : (expr === 'speaking' ? 'Speaking / Active' : 'Expressive');
        exprParts.push(`${label} (${pct}%)`);
      }
    }
  }

  const expression_summary = exprParts.length > 0 ? exprParts.join(", ") : "Expression analysis unavailable";
  const attention_score = Math.max(0, Math.min(100, parseFloat(((0.6 * face_presence_pct) + (0.4 * camera_attention_pct)).toFixed(1))));

  return {
    status: "success",
    face_presence_pct: face_presence_pct,
    camera_attention_pct: camera_attention_pct,
    looking_away_count: lookingAway,
    primary_orientation: primary_orientation,
    head_pose_distribution: head_pose_distribution,
    expression_summary: expression_summary,
    visual_attention_score: attention_score,
    message: "MediaPipe visual observations analyzed successfully."
  };
}



function startTimer() {
  recordingDurationSeconds = 0;
  const timerDisplay = document.getElementById('recording-timer');
  if (timerDisplay) timerDisplay.textContent = '00:00';

  if (recordingTimerInterval) {
    clearInterval(recordingTimerInterval);
    recordingTimerInterval = null;
  }

  recordingTimerInterval = setInterval(() => {
    recordingDurationSeconds++;
    if (timerDisplay) timerDisplay.textContent = formatDuration(recordingDurationSeconds);
    // Enforce maximum recording limit of 300 seconds (5 minutes)
    if (recordingDurationSeconds >= MAX_RECORDING_DURATION_SECONDS) {
      showToast('Maximum recording duration (5 minutes) reached. Stopping recording...', 'warning');
      stopRecording();
    }
  }, 1000);
}

function stopTimer() {
  if (recordingTimerInterval) {
    clearInterval(recordingTimerInterval);
    recordingTimerInterval = null;
  }
}

function formatDuration(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

// Waveform visualizer
function setupAudioContext(stream) {
  try {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const source = audioContext.createMediaStreamSource(stream);
    analyserNode = audioContext.createAnalyser();
    analyserNode.fftSize = 64;
    source.connect(analyserNode);
  } catch (e) {
    console.warn('AudioContext fallback activated.', e);
  }
}

function drawWaveform() {
  const canvas = document.getElementById('waveform-canvas') || document.getElementById('interview-waveform-canvas');
  const transCanvas = document.getElementById('transcription-waveform-canvas');
  if (!canvas && !transCanvas) return;
  const ctx = canvas ? canvas.getContext('2d') : null;
  const tCtx = transCanvas ? transCanvas.getContext('2d') : null;

  const width = canvas ? canvas.width : (transCanvas ? transCanvas.width : 200);
  const height = canvas ? canvas.height : (transCanvas ? transCanvas.height : 50);
  const bufferLength = analyserNode ? analyserNode.frequencyBinCount : 32;
  const dataArray = new Uint8Array(bufferLength);

  function renderFrame() {
    animationFrameId = requestAnimationFrame(renderFrame);

    if (analyserNode) {
      analyserNode.getByteFrequencyData(dataArray);
    } else {
      for (let i = 0; i < bufferLength; i++) {
        dataArray[i] = Math.floor(Math.random() * 128) + 40;
      }
    }

    if (ctx && canvas) {
      ctx.clearRect(0, 0, width, height);
      const barWidth = (width / bufferLength) * 2;
      let x = 0;
      for (let i = 0; i < bufferLength; i++) {
        const barHeight = (dataArray[i] / 255) * height * 0.8;
        const gradient = ctx.createLinearGradient(0, height, 0, 0);
        gradient.addColorStop(0, '#1677FF');
        gradient.addColorStop(1, '#258BFF');
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.roundRect(x, (height - barHeight) / 2, barWidth - 3, barHeight, 4);
        ctx.fill();
        x += barWidth + 2;
      }
    }

    if (tCtx && transCanvas) {
      const tW = transCanvas.width;
      const tH = transCanvas.height;
      tCtx.clearRect(0, 0, tW, tH);
      const numBars = 7;
      const tBarW = 5;
      const gap = 6;
      const totalW = numBars * tBarW + (numBars - 1) * gap;
      let startX = (tW - totalW) / 2;

      for (let i = 0; i < numBars; i++) {
        const binIdx = Math.floor((i / numBars) * bufferLength);
        const val = dataArray[binIdx] || 0;
        let bHeight = (val / 255) * tH * 0.85;
        if (bHeight < 6) {
          // Gentle resting pulse when quiet
          bHeight = 8 + Math.sin(Date.now() / 250 + i * 0.8) * 5;
        }
        bHeight = Math.max(6, Math.min(tH - 4, bHeight));

        const tGrad = tCtx.createLinearGradient(0, tH, 0, 0);
        tGrad.addColorStop(0, '#1677FF');
        tGrad.addColorStop(0.5, '#258BFF');
        tGrad.addColorStop(1, '#12B8F0');
        tCtx.fillStyle = tGrad;
        tCtx.beginPath();
        tCtx.roundRect(startX, (tH - bHeight) / 2, tBarW, bHeight, 3);
        tCtx.fill();
        startX += tBarW + gap;
      }
    }
  }

  renderFrame();
}

function stopAudioVisualizer() {
  if (animationFrameId) {
    cancelAnimationFrame(animationFrameId);
    animationFrameId = null;
  }
  if (audioContext && audioContext.state !== 'closed') {
    audioContext.close();
    audioContext = null;
  }
}

// ==========================================================================
// 6. BACKEND API SUBMISSION & EVALUATION
// ==========================================================================

async function transcribeAudioForCandidateReview() {
  if (isProcessing) return;
  if (!recordedAudioBlob) {
    showToast('Please record an audio answer first.', 'error');
    return;
  }

  isProcessing = true;
  switchUIState(UI_STATES.PROCESSING);
  updateProcessingStep(1);

  const currentQ = questions[currentQuestionIndex] || { id: currentQuestionIndex + 1 };
  const formData = new FormData();
  const mimeLower = (recordedAudioBlob.type || '').toLowerCase();
  const fileExt = mimeLower.includes('webm')
    ? 'webm'
    : mimeLower.includes('mp4')
      ? 'mp4'
      : mimeLower.includes('ogg')
        ? 'ogg'
        : 'wav';
  const audioFile = new File([recordedAudioBlob], `q${currentQ.id || currentQuestionIndex + 1}_${Date.now()}.${fileExt}`, { type: recordedAudioBlob.type });

  formData.append('audio', audioFile);
  if (currentQ.id) {
    formData.append('question_id', currentQ.id.toString());
  }
  if (currentQ.skill || currentQ.category) {
    formData.append('question_skill', currentQ.skill || currentQ.category || '');
  }
  const candSkills = (window.currentCandidateProfile && Array.isArray(window.currentCandidateProfile.skills))
    ? window.currentCandidateProfile.skills.join(', ')
    : ((currentInterviewConfig && Array.isArray(currentInterviewConfig.skills)) ? currentInterviewConfig.skills.join(', ') : '');
  if (candSkills) {
    formData.append('candidate_skills', candSkills);
  }

  try {
    const response = await fetch(`${API_BASE_URL}/transcribe-audio`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error(`API returned HTTP status ${response.status}`);
    }

    const data = await response.json();
    isProcessing = false;

    if (data.status === 'no_speech' || !data.speech_detected || !data.transcript) {
      const liveInput = document.getElementById('live-answer-input');
      const typedVal = liveInput ? liveInput.value.trim() : '';
      if ((currentDraftTranscript && currentDraftTranscript.trim().length >= 5) || typedVal.length >= 5) {
        currentDraftTranscript = currentDraftTranscript || typedVal;
        presentAudioRecordingForReview();
        return;
      }
      showNoAnswerWarning('No speech detected', 'No speech detected — please check your mic and try again.');
      switchUIState(UI_STATES.IDLE);
      return;
    }

    currentDraftTranscript = data.transcript;
    currentDraftSpeechAnalysis = data.speech_analysis || {};

    const liveInput = document.getElementById('live-answer-input');
    if (liveInput) liveInput.value = currentDraftTranscript;
    const ltpText = document.getElementById('ltp-text');
    if (ltpText) {
      ltpText.textContent = currentDraftTranscript;
      ltpText.classList.remove('hidden');
    }

    presentAudioRecordingForReview();
  } catch (err) {
    console.warn('Backend transcription error:', err);
    isProcessing = false;
    const liveInput = document.getElementById('live-answer-input');
    const typedVal = liveInput ? liveInput.value.trim() : '';
    currentDraftTranscript = currentDraftTranscript || typedVal || liveInterimTranscript || '';
    if (currentDraftTranscript && currentDraftTranscript.length >= 5) {
      currentDraftSpeechAnalysis = {};
      presentAudioRecordingForReview();
    } else {
      showToast('Transcription service unreachable. Please type your answer or re-record.', 'error');
      switchUIState(UI_STATES.IDLE);
    }
  }
}

function handleReRecordCurrentDraft() {
  currentDraftTranscript = '';
  recordedAudioBlob = null;
  audioChunks = [];
  liveInterimTranscript = '';
  currentQuestionAttempt++;

  const audioPreview = document.getElementById('audio-playback-preview');
  if (audioPreview) {
    audioPreview.pause();
    audioPreview.src = '';
  }

  const transEditor = document.getElementById('transcript-edit-input');
  if (transEditor) transEditor.value = '';

  const ltpText = document.getElementById('ltp-text');
  const ltpPlaceholder = document.getElementById('ltp-placeholder');
  if (ltpText) {
    ltpText.textContent = '';
    ltpText.classList.add('hidden');
  }
  if (ltpPlaceholder) ltpPlaceholder.classList.remove('hidden');

  switchUIState(UI_STATES.IDLE);
  showToast(`Draft cleared. You can re-record attempt #${currentQuestionAttempt} with zero penalty.`, 'info');
}

function handleFocusEditTranscript() {
  const transEditor = document.getElementById('transcript-edit-input');
  if (transEditor) {
    transEditor.focus();
    showToast('Transcript editor focused. Edit any technical misspellings before submitting.', 'info');
  }
}

function showEvaluationLoadingStage() {
  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');
  const reviewCard = document.getElementById('transcript-review-card');
  const qResultCard = document.getElementById('question-result-card');
  const evalLoadingCard = document.getElementById('interview-eval-loading-card');

  if (qCard) qCard.classList.add('hidden');
  if (reviewCard) reviewCard.classList.add('hidden');
  if (qResultCard) qResultCard.classList.add('hidden');
  if (evalLoadingCard) {
    evalLoadingCard.classList.remove('hidden');
    updateEvaluationStep(1);
  }
}

function updateEvaluationStep(stepNumber) {
  const fill = document.getElementById('iel-progress-fill');
  const statusPill = document.getElementById('iel-status-pill');

  for (let s = 1; s <= 4; s++) {
    const item = document.getElementById(`iel-step-${s}`);
    const statusText = document.getElementById(`iel-status-${s}`);
    if (!item) continue;

    if (s < stepNumber) {
      item.className = 'iel-step-item done';
      if (statusText) statusText.textContent = '✓ Complete';
    } else if (s === stepNumber) {
      item.className = 'iel-step-item active';
      if (statusText) statusText.textContent = '⏳ Processing...';
    } else {
      item.className = 'iel-step-item';
      if (statusText) statusText.textContent = 'Pending';
    }
  }

  if (stepNumber === 1) {
    if (fill) fill.style.width = '25%';
    if (statusPill) statusPill.textContent = '🎙️ Transcribing speech & analyzing acoustic delivery...';
  } else if (stepNumber === 2) {
    if (fill) fill.style.width = '50%';
    if (statusPill) statusPill.textContent = '🧠 Computing MiniLM embeddings & concept coverage...';
  } else if (stepNumber === 3) {
    if (fill) fill.style.width = '75%';
    if (statusPill) statusPill.textContent = '🌲 Running Random Forest multi-rubric evaluation model...';
  } else if (stepNumber >= 4) {
    if (fill) fill.style.width = '100%';
    if (statusPill) statusPill.textContent = '✨ Synthesizing personalized feedback & scoring verdict...';
  }
}

function hideEvaluationLoadingStage() {
  const evalLoadingCard = document.getElementById('interview-eval-loading-card');
  if (evalLoadingCard) evalLoadingCard.classList.add('hidden');
}

async function submitFinalCandidateAnswer() {
  if (isProcessing) return;

  const transEditor = document.getElementById('transcript-edit-input');
  const candidateText = transEditor ? transEditor.value.trim() : (currentDraftTranscript || '').trim();

  if (!candidateText || candidateText.length < 5) {
    showToast('Answer is too short. Please provide a more complete response or re-record.', 'warning');
    return;
  }

  isProcessing = true;
  switchUIState(UI_STATES.PROCESSING);
  showEvaluationLoadingStage();

  // Progress through steps visually
  updateEvaluationStep(1);
  const stepTimer1 = setTimeout(() => { if (isProcessing) updateEvaluationStep(2); }, 650);
  const stepTimer2 = setTimeout(() => { if (isProcessing) updateEvaluationStep(3); }, 1450);

  const currentQ = questions[currentQuestionIndex];

  // Secure payload: reference_answer and evaluation_spec are retrieved server-side
  const payload = {
    question_id: currentQ.id,
    question: currentQ.question,
    candidate_answer: candidateText,
    session_id: window.currentSessionId || null,
    recent_scores: Array.isArray(window.recentInterviewScores) ? window.recentInterviewScores : [],
    current_difficulty: currentQ.difficulty || currentInterviewConfig.difficulty || 'Medium',
    role: currentInterviewConfig.target_role || null,
    interview_type: currentInterviewConfig.interview_type || null,
    speech_analysis: currentDraftSpeechAnalysis || {},
    visual_analysis: finalizeVisualAnalysis(),
    attempt_number: currentQuestionAttempt
  };

  try {
    const reqHeaders = typeof getAuthHeaders === 'function' ? getAuthHeaders() : { 'Content-Type': 'application/json' };
    let res = await fetch(`${API_BASE_URL}/interview/evaluate`, {
      method: 'POST',
      headers: reqHeaders,
      body: JSON.stringify(payload)
    });
    if (res.status === 404 || res.status === 405) {
      res = await fetch(`${API_BASE_URL}/evaluate-answer`, {
        method: 'POST',
        headers: reqHeaders,
        body: JSON.stringify(payload)
      });
    }

    clearTimeout(stepTimer1);
    clearTimeout(stepTimer2);

    if (!res.ok) {
      throw new Error(`Evaluation failed with status ${res.status}`);
    }

    const data = await res.json();
    updateEvaluationStep(4);
    setTimeout(() => {
      isProcessing = false;
      hideEvaluationLoadingStage();
      handleEvaluationResult(data);
    }, 450);

  } catch (err) {
    console.warn('API evaluate error:', err);
    clearTimeout(stepTimer1);
    clearTimeout(stepTimer2);
    isProcessing = false;
    hideEvaluationLoadingStage();
    showToast('Evaluation service is offline or unreachable. Your response has been preserved. Please check your backend connection and retry.', 'error');
    presentAudioRecordingForReview();
  }
}

async function submitAnswer() {
  return submitFinalCandidateAnswer();
}

function updateProcessingStep(stepNum) {
  for (let i = 1; i <= 3; i++) {
    const stepEl = document.getElementById(`proc-step-${i}`);
    if (stepEl) {
      if (i < stepNum) {
        stepEl.className = 'step-item done';
        stepEl.querySelector('.step-icon').textContent = '✓';
      } else if (i === stepNum) {
        stepEl.className = 'step-item active';
        stepEl.querySelector('.step-icon').innerHTML = '<span class="spinner-micro"></span>';
      } else {
        stepEl.className = 'step-item';
        stepEl.querySelector('.step-icon').textContent = '○';
      }
    }
  }
}

/**
 * Handle API Evaluation Result and update session state
 */
function handleEvaluationResult(data) {
  hideNoAnswerWarning();

  const currentQ = questions[currentQuestionIndex];
  const evalData = data.evaluation || {};
  const speechData = data.speech_analysis || currentDraftSpeechAnalysis || {};
  const visData = finalizeVisualAnalysis();

  const finalScore = parseFloat(data.final_score !== undefined ? data.final_score : (data.score !== undefined ? data.score : (data.predicted_score || 0)));

  const compVal = parseFloat(
    data.answer_completeness !== undefined ? data.answer_completeness :
    (data.completeness !== undefined ? data.completeness :
    (evalData.answer_completeness !== undefined ? evalData.answer_completeness :
    (evalData.completeness !== undefined ? evalData.completeness : 0)))
  );
  const semVal = parseFloat(
    data.semantic_similarity !== undefined ? data.semantic_similarity :
    (evalData.semantic_similarity !== undefined ? evalData.semantic_similarity :
    (data.reference_similarity !== undefined ? data.reference_similarity * 100 : 0))
  );
  const relVal = parseFloat(
    data.relevance_score !== undefined ? data.relevance_score :
    (evalData.relevance_score !== undefined ? evalData.relevance_score :
    (data.question_similarity !== undefined ? data.question_similarity * 100 : 0))
  );
  const concVal = parseFloat(
    data.concept_coverage !== undefined ? data.concept_coverage :
    (evalData.concept_coverage || 0)
  );

  const answerObj = {
    questionId: currentQ.id,
    question: currentQ.question,
    reference_answer: data.ideal_answer || currentQ.reference_answer,
    ideal_answer: data.ideal_answer || currentQ.reference_answer || '',
    category: currentQ.category,
    difficulty: currentQ.difficulty,
    filename: data.filename || `answer_${currentQ.id || currentQuestionIndex + 1}.wav`,
    transcript: data.transcript || data.candidate_answer || currentDraftTranscript || '',
    final_score: finalScore,
    predicted_score: finalScore,
    relevance_score: relVal,
    semantic_similarity: semVal,
    concept_coverage: concVal,
    completeness: compVal,
    answer_completeness: compVal,
    evaluation_spec: currentQ.evaluation_spec || {},
    correct_concepts: data.correct_concepts || evalData.correct_concepts || [],
    missing_concepts: data.missing_concepts || evalData.missing_concepts || [],
    incorrect_claims: data.incorrect_claims || evalData.incorrect_claims || [],
    rubric_scores: data.rubric_breakdown || evalData.rubric_breakdown || {},
    attempt_count: data.attempt_number || currentQuestionAttempt || 1,
    strengths: data.what_was_good || data.strengths || evalData.strengths || [],
    weaknesses: data.what_was_missing || data.weaknesses || data.areas_for_improvement || evalData.weaknesses || [],
    improvement_tips: data.improvement_tips || data.improvement_suggestions || evalData.improvement_tips || [],
    star_analysis: data.star_analysis || evalData.star_analysis || null,
    adaptive_difficulty: data.adaptive_difficulty || null,
    explanation: data.explanation || evalData.explanation || evalData.feedback || "Answer evaluated against technical rubric.",
    feedback: data.ai_feedback || evalData.feedback || "Answer evaluated successfully.",
    speech_analysis: speechData,
    visualAnalysis: visData
  };

  if (!Array.isArray(window.recentInterviewScores)) window.recentInterviewScores = [];
  window.recentInterviewScores[currentQuestionIndex] = finalScore;

  answers[currentQuestionIndex] = answerObj;
  updateProgress();
  displayPerQuestionResultCard(answerObj);

  const isFinalQuestion = (currentQuestionIndex >= questions.length - 1);
  const nextBtn = document.getElementById('btn-next-question-action');
  if (isFinalQuestion) {
    if (nextBtn) nextBtn.textContent = 'View Final Report →';
    showToast('Final answer evaluated! Ready for comprehensive report.', 'success');
  } else {
    if (nextBtn) nextBtn.textContent = `Next Question (${currentQuestionIndex + 2} of ${questions.length}) →`;
    showToast(`Answer evaluated for Question ${currentQuestionIndex + 1}!`, 'success');
  }

  switchUIState(UI_STATES.SAVED);
}

/**
 * Render Per-Question Result Card with accurate scoring, rubric concepts, and separate speech telemetry
 */
// Stop words filter and stem corrector for rubric concepts (Section 8a)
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

  const isFallback = answerObj.score_type && answerObj.score_type !== 'sentence_transformer';
  const modeLabel = isFallback ? 'Heuristic Fallback' : 'Semantic Score (MiniLM)';
  const qrcHead = document.getElementById('qrc-heading');
  if (qrcHead) {
    qrcHead.innerHTML = isFallback
      ? 'Answer Evaluation <span class="badge badge-warning-subtle">Fallback: Heuristic Mode</span>'
      : 'Answer Evaluation — Semantic Score (MiniLM)';
  }
  const bandEl = document.getElementById('per-q-score-band');
  if (bandEl) {
    if (score < 40) {
      bandEl.textContent = `${modeLabel} · Needs work`;
      bandEl.className = 'score-band-label band-danger';
    } else if (score < 70) {
      bandEl.textContent = `${modeLabel} · Getting there`;
      bandEl.className = 'score-band-label band-warning';
    } else {
      bandEl.textContent = `${modeLabel} · Strong`;
      bandEl.className = 'score-band-label band-success';
    }
  }

  // Section 8d: Detect empty, < 3 words, or repetitive/hallucinated answer
  const rawTranscript = (answerObj.transcript || '').trim();
  const words = rawTranscript.split(/\s+/).filter(Boolean);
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

  // Populate Adaptive Difficulty & STAR Analysis + Post-Answer Ideal Answer
  const adaptBadge = document.getElementById('per-q-adaptive-badge');
  if (adaptBadge) {
    const adapt = answerObj.adaptive_difficulty;
    const nextTier = adapt && (adapt.next_difficulty || adapt.recommended_difficulty);
    if (adapt && nextTier) {
      adaptBadge.textContent = `Next tier: ${nextTier} (${adapt.reason || 'adaptive'})`;
      adaptBadge.classList.remove('hidden');
    } else {
      adaptBadge.classList.add('hidden');
    }
  }

  const starSection = document.getElementById('per-q-star-section');
  const starChips = document.getElementById('per-q-star-chips');
  const starNote = document.getElementById('per-q-star-note');
  if (starSection && starChips) {
    const star = answerObj.star_analysis;
    if (star && typeof star === 'object') {
      starSection.classList.remove('hidden');
      const allParts = ['Situation', 'Task', 'Action', 'Result'];
      const coveredList = star.detected_components || star.covered || [];
      const missingList = star.missing_components || star.missing || [];
      const starScoreVal = Math.round(star.star_score ?? star.score ?? 0);
      const coveredSet = new Set(coveredList.map(x => String(x)));
      starChips.innerHTML = allParts.map(part => {
        const has = coveredSet.has(part);
        return `<span class="star-chip ${has ? 'covered' : 'missing'}">${has ? '✓' : '○'} ${part}</span>`;
      }).join('');
      if (starNote) {
        starNote.textContent = `STAR coverage score: ${starScoreVal}%` + (missingList.length ? ` — Add more detail for: ${missingList.join(', ')}.` : ' — Complete STAR framing detected.');
      }
    } else {
      starSection.classList.add('hidden');
    }
  }

  const idealSec = document.getElementById('per-q-ideal-answer-section');
  const idealTxt = document.getElementById('per-q-ideal-answer-text');
  if (idealSec && idealTxt) {
    const ideal = (answerObj.ideal_answer || '').trim();
    if (ideal && ideal !== 'Not available') {
      idealTxt.textContent = ideal;
      idealSec.classList.remove('hidden');
    } else {
      idealSec.classList.add('hidden');
    }
  }

  // Section 8c: Separate Strengths & Actionable Improvements (<50% metrics to improvements)
  const strengthsList = document.getElementById('per-q-strengths-list');
  const improvementsList = document.getElementById('per-q-improvements-list');
  if (strengthsList) strengthsList.innerHTML = '';
  if (improvementsList) improvementsList.innerHTML = '';

  const relVal = Math.round(answerObj.relevance_score ?? 0);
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
    const match = s.match(/(\d+)%/);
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

  const wpm = (sp.words_per_minute ?? sp.speech_rate_wpm);
  if (wpmEl) wpmEl.textContent = wpm != null ? `${wpm} wpm` : '--';
  if (paceBadge) {
    if (wpm == null) paceBadge.textContent = 'Pace: --';
    else if (wpm < 110) paceBadge.textContent = 'Pace: deliberate';
    else if (wpm > 160) paceBadge.textContent = 'Pace: fast';
    else paceBadge.textContent = 'Target: 120-150';
  }

  const fillers = sp.filler_word_count !== undefined ? sp.filler_word_count : 0;
  if (fillersEl) fillersEl.textContent = `${fillers}`;

  const fluency = sp.fluency_score != null ? Math.round(sp.fluency_score) : null;
  if (fluencyEl) fluencyEl.textContent = fluency !== null ? `${fluency}%` : '--';
  if (fluencyBar) fluencyBar.style.width = fluency !== null ? `${Math.min(100, Math.max(0, fluency))}%` : '0%';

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
}

/**
 * Allows the candidate to change/re-record their answer if they misspoke or made a mistake
 */
function handleReRecordCurrentQuestion() {
  answers[currentQuestionIndex] = null;
  recordedAudioBlob = null;
  currentDraftAudioBlob = null;
  currentDraftTranscript = '';
  currentDraftSpeechAnalysis = null;
  currentQuestionAttempt++;
  audioChunks = [];
  liveInterimTranscript = '';

  const qCard = document.getElementById('question-card') || document.getElementById('interview-question-card');
  const qResultCard = document.getElementById('question-result-card');
  const reviewCard = document.getElementById('transcript-review-card');
  if (typeof hideEvaluationLoadingStage === 'function') hideEvaluationLoadingStage();
  if (qResultCard) qResultCard.classList.add('hidden');
  if (reviewCard) reviewCard.classList.add('hidden');
  if (qCard) qCard.classList.remove('hidden');

  // Reset live transcript display
  const ltpText = document.getElementById('ltp-text');
  const ltpPlaceholder = document.getElementById('ltp-placeholder');
  const ltpStatus = document.getElementById('ltp-live-status');
  if (ltpText) {
    ltpText.textContent = '';
    ltpText.classList.add('hidden');
  }
  if (ltpPlaceholder) {
    ltpPlaceholder.classList.remove('hidden');
    ltpPlaceholder.textContent = 'Click "Start Answer" below to re-record your answer...';
  }
  if (ltpStatus) {
    ltpStatus.textContent = '🎙 Ready to re-record';
  }

  const transEditor = document.getElementById('transcript-edit-input');
  if (transEditor) transEditor.value = '';

  // Reset timer display
  const timerDisplay = document.getElementById('recording-timer');
  if (timerDisplay) timerDisplay.textContent = '00:00';
  recordingDurationSeconds = 0;

  switchUIState(UI_STATES.IDLE);
  showToast(`Starting fresh attempt #${currentQuestionAttempt}. Zero penalty applied.`, 'info');
}


function showNoAnswerWarning(title, desc) {
  const errMsg = document.getElementById('error-message-text');
  if (errMsg) {
    errMsg.textContent = `${title}: ${desc}`;
  }
  switchUIState(UI_STATES.ERROR);
  showToast(`${title}: ${desc}`, 'warning');
}

function hideNoAnswerWarning() {
  const warningBox = document.getElementById('rec-warning-box');
  if (warningBox) {
    warningBox.classList.add('hidden');
  }
}

/**
 * Display Answer Evaluation Results in Results Card
 */
function displayAnswerResults(answerObj) {
  switchUIState(UI_STATES.RECORDED);
  const recCard = document.getElementById('recording-card');
  if (recCard) recCard.style.display = 'none';

  const resultsCard = document.getElementById('results-card');
  resultsCard.classList.remove('hidden');
  resultsCard.scrollIntoView({ behavior: 'smooth', block: 'start' });

  // 1. Predicted Score Gauge
  const predictedScore = answerObj.predicted_score;
  const scorePredEl = document.getElementById('score-predicted-val');
  if (scorePredEl) scorePredEl.textContent = predictedScore.toFixed(1);

  const circleRadius = 52;
  const circumference = 2 * Math.PI * circleRadius; // ~326.72
  const strokeOffset = circumference - (predictedScore / 100) * circumference;

  const fillCircle = document.getElementById('gauge-fill-circle');
  if (fillCircle) {
    fillCircle.style.strokeDasharray = `${circumference}`;
    fillCircle.style.strokeDashoffset = `${strokeOffset}`;
  }

  // Grade pill
  const gradeBadge = document.getElementById('score-grade-badge');
  if (gradeBadge) {
    if (predictedScore >= 85) {
      gradeBadge.textContent = 'Excellent';
      gradeBadge.className = 'score-grade-pill badge-success';
    } else if (predictedScore >= 70) {
      gradeBadge.textContent = 'Good Answer';
      gradeBadge.className = 'score-grade-pill badge-warning-subtle';
    } else {
      gradeBadge.textContent = 'Needs Revision';
      gradeBadge.className = 'score-grade-pill badge-subtle';
    }
  }

  // 2. Metrics Breakdown
  const refSim = (answerObj.reference_similarity * 100).toFixed(1);
  const qSim = (answerObj.question_similarity * 100).toFixed(1);

  const metricRefSim = document.getElementById('metric-ref-sim');
  const barRefSim = document.getElementById('bar-ref-sim');
  if (metricRefSim) metricRefSim.textContent = `${refSim}%`;
  if (barRefSim) barRefSim.style.width = `${refSim}%`;

  const metricQSim = document.getElementById('metric-q-sim');
  const barQSim = document.getElementById('bar-q-sim');
  if (metricQSim) metricQSim.textContent = `${qSim}%`;
  if (barQSim) barQSim.style.width = `${qSim}%`;

  const conceptCov = answerObj.concept_coverage !== undefined ? answerObj.concept_coverage.toFixed(1) : '0.0';
  const completeness = answerObj.answer_completeness !== undefined ? answerObj.answer_completeness.toFixed(1) : '0.0';

  const conceptEl = document.getElementById('metric-concept-cov');
  if (conceptEl) {
    conceptEl.textContent = `${conceptCov}%`;
    const barConcept = document.getElementById('bar-concept-cov');
    if (barConcept) barConcept.style.width = `${conceptCov}%`;
  }

  const compEl = document.getElementById('metric-completeness');
  if (compEl) {
    compEl.textContent = `${completeness}%`;
    const barComp = document.getElementById('bar-completeness');
    if (barComp) barComp.style.width = `${completeness}%`;
  }

  const ansLenEl = document.getElementById('metric-ans-len');
  if (ansLenEl) ansLenEl.textContent = `${answerObj.answer_length} chars`;

  const wordCount = answerObj.transcript.trim() ? answerObj.transcript.trim().split(/\s+/).length : 0;
  const wordCountEl = document.getElementById('stat-word-count');
  if (wordCountEl) wordCountEl.textContent = `${wordCount} words`;

  // 3. Transcript
  const transcriptTextEl = document.getElementById('transcript-text');
  if (transcriptTextEl) transcriptTextEl.textContent = `"${answerObj.transcript}"`;

  // 4. Dynamic AI Insights
  generateAIInsights(answerObj, wordCount);

  // 5. Speech & Communication Intelligence
  displayCommunicationAnalysis(answerObj);

  // 6. Update Next Question Button Text
  const nextBtn = document.getElementById('btn-next-question');
  if (nextBtn) {
    if (currentQuestionIndex === questions.length - 1) {
      nextBtn.textContent = 'Complete Interview →';
    } else {
      nextBtn.textContent = 'Next Question →';
    }
  }
}

function displayCommunicationAnalysis(answerObj) {
  const sa = answerObj.speech_analysis || {};
  const statusBadge = document.getElementById('comm-status-badge');
  const setField = (id, text) => {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
  };

  if (answerObj.isSkipped || sa.status === 'no_speech_detected') {
    if (statusBadge) { statusBadge.textContent = 'No speech detected'; statusBadge.className = 'badge badge-warning-subtle'; }
    setField('comm-val-time', '0.0s');
    setField('comm-val-wpm', '0 WPM');
    setField('comm-val-fillers', '0');
    setField('comm-val-fluency', '0.0%');
    setField('comm-val-conciseness', '0.0%');
    setField('comm-val-overall', '0.0%');
    const fRow = document.getElementById('filler-breakdown-row');
    if (fRow) fRow.innerHTML = '<span class="no-filler-msg">No audio recorded for analysis.</span>';
    return;
  }

  if (sa.status === 'insufficient_speech_data') {
    if (statusBadge) { statusBadge.textContent = 'Insufficient speech data'; statusBadge.className = 'badge badge-subtle'; }
    setField('comm-val-time', sa.duration_seconds ? `${sa.duration_seconds}s` : 'Short');
    setField('comm-val-wpm', sa.words_per_minute ? `${sa.words_per_minute} WPM` : 'N/A');
    setField('comm-val-fillers', `${sa.filler_word_count || 0}`);
    setField('comm-val-fluency', sa.fluency_score ? `${sa.fluency_score.toFixed(1)}%` : 'N/A');
    setField('comm-val-conciseness', sa.conciseness_score ? `${sa.conciseness_score.toFixed(1)}%` : 'N/A');
    setField('comm-val-overall', sa.communication_score ? `${sa.communication_score.toFixed(1)}%` : 'N/A');
    const fRow = document.getElementById('filler-breakdown-row');
    if (fRow) fRow.innerHTML = '<span class="no-filler-msg">Response too brief (< 3 words) for full fluency analysis.</span>';
    return;
  }

  // Valid speech metrics
  if (statusBadge) { statusBadge.textContent = 'Whisper Audio Metrics'; statusBadge.className = 'badge badge-subtle'; }

  const dur = sa.duration_seconds !== null && sa.duration_seconds !== undefined ? `${sa.duration_seconds}s` : 'N/A';
  const wpmText = sa.words_per_minute !== null && sa.words_per_minute !== undefined ? `${sa.words_per_minute} WPM` : 'N/A';
  const fillerCount = sa.filler_word_count || 0;
  const fluencyText = sa.fluency_score !== undefined ? `${sa.fluency_score.toFixed(1)}%` : 'N/A';
  const concisenessText = sa.conciseness_score !== undefined ? `${sa.conciseness_score.toFixed(1)}%` : 'N/A';
  const overallCommText = sa.communication_score !== undefined ? `${sa.communication_score.toFixed(1)}%` : 'N/A';

  setField('comm-val-time', dur);
  setField('comm-val-wpm', wpmText);
  setField('comm-val-fillers', `${fillerCount}`);
  setField('comm-val-fluency', fluencyText);
  setField('comm-val-conciseness', concisenessText);
  setField('comm-val-overall', overallCommText);

  // Render filler words breakdown chips
  const fillerRow = document.getElementById('filler-breakdown-row');
  if (fillerRow) {
    fillerRow.innerHTML = '';
    const fillers = sa.filler_words || {};
    const activeFillers = Object.entries(fillers).filter(([k, v]) => v > 0);

    if (activeFillers.length > 0) {
      activeFillers.forEach(([k, v]) => {
        const badge = document.createElement('span');
        badge.className = 'filler-chip';
        badge.textContent = `"${k}": ${v}`;
        fillerRow.appendChild(badge);
      });
    } else {
      fillerRow.innerHTML = '<span class="no-filler-msg">✓ No filler words detected ("um", "uh", "like", "basically", etc.)</span>';
    }
  }
}

/**
 * Handle offline state without inventing data
 */
function simulateFallbackResult(currentQ) {
  console.warn('API is offline. No placeholder results are generated per integrity guidelines.');
  showToast('Evaluation server is offline. Please start the backend and retry.', 'error');
}

function generateAIInsights(answerObj, wordCount) {
  const container = document.getElementById('insights-list');
  container.innerHTML = '';

  const insights = [];

  // Main evaluator feedback summary
  if (answerObj.feedback) {
    insights.push({
      title: 'Overall AI Feedback',
      desc: answerObj.feedback,
      type: 'feedback-item'
    });
  }

  // Evaluator Strengths
  if (answerObj.strengths && answerObj.strengths.length > 0) {
    answerObj.strengths.forEach(s => {
      insights.push({
        title: 'Key Strength',
        desc: s,
        type: 'strength-item'
      });
    });
  }

  // Evaluator Weaknesses / Areas for Improvement
  if (answerObj.weaknesses && answerObj.weaknesses.length > 0) {
    answerObj.weaknesses.forEach(w => {
      insights.push({
        title: 'Area for Improvement',
        desc: w,
        type: 'weakness-item'
      });
    });
  }

  insights.forEach(item => {
    const card = document.createElement('div');
    card.className = `insight-item ${item.type || ''}`;
    card.innerHTML = `
      <span class="insight-bullet"></span>
      <div class="insight-text">
        <strong>${item.title}</strong>
        <span>${item.desc}</span>
      </div>
    `;
    container.appendChild(card);
  });
}

// ==========================================================================
// 7. NEXT QUESTION & INTERVIEW COMPLETION
// ==========================================================================

function goToNextQuestion() {
  if (isProcessing) return;

  if (currentQuestionIndex < questions.length - 1) {
    loadQuestion(currentQuestionIndex + 1);
  } else {
    completeInterview();
  }
}

/**
 * Complete the interview session and render Results Dashboard
 */
function completeInterview() {
  sessionComplete = true;
  document.body.classList.remove('in-interview');
  cleanupAudioRecordingResources();
  stopSessionTimer();
  stopCamera();

  // Fill in any unanswered/skipped questions in answers array
  questions.forEach((q, idx) => {
    if (!answers[idx]) {
      answers[idx] = {
        questionId: q.id,
        question: q.question,
        reference_answer: q.reference_answer,
        category: q.category,
        difficulty: q.difficulty,
        filename: "none",
        transcript: "No answer detected",
        question_similarity: 0.0,
        reference_similarity: 0.0,
        relevance_score: 0.0,
        semantic_similarity: 0.0,
        concept_coverage: 0.0,
        completeness: 0.0,
        answer_completeness: 0.0,
        question_length: q.question.length,
        answer_length: 0,
        predicted_score: 0.0,
        strengths: [],
        weaknesses: ["Question was skipped or no speech was detected."],
        feedback: "No answer provided.",
        isSkipped: true
      };
    }
  });

  const resCard = document.getElementById('results-card');
  if (resCard) resCard.classList.add('hidden');

  try {
    // Render Dashboard Analytics & Sub-components
    renderResultsDashboard();
  } catch (err) {
    console.error('Error rendering results dashboard:', err);
  }

  try {
    // Save completed session to MySQL backend & localStorage
    saveInterviewHistory();
    saveInterviewToBackend();
    updateDashboardStats();
  } catch (err) {
    console.error('Error persisting interview results:', err);
  }

  // Show the Full Interview Completion Synthesis Overlay
  const compOverlay = document.getElementById('interview-completion-overlay');
  const compFill = document.getElementById('ico-progress-fill');
  const compStatus = document.getElementById('ico-status-text');

  const revealReportUI = () => {
    navigateToView('results');
    const compCard = document.getElementById('completion-card');
    if (compCard) {
      compCard.classList.remove('hidden');
      compCard.style.display = 'block';
    }
    const resultsPanel = document.getElementById('view-results');
    if (resultsPanel) {
      resultsPanel.classList.add('active');
      resultsPanel.style.display = 'block';
    }
    showToast('Interview session completed! Your report is ready.', 'success');
  };

  if (compOverlay) {
    compOverlay.classList.remove('hidden');
    if (compFill) compFill.style.width = '30%';
    if (compStatus) compStatus.textContent = 'Aggregating rubric dimensions and candidate scores...';

    setTimeout(() => {
      if (compFill) compFill.style.width = '65%';
      if (compStatus) compStatus.textContent = 'Calculating communication fluency and visual engagement...';
    }, 400);

    setTimeout(() => {
      if (compFill) compFill.style.width = '100%';
      if (compStatus) compStatus.textContent = 'Rendering comprehensive performance analytics report...';
    }, 800);

    setTimeout(() => {
      compOverlay.classList.add('hidden');
      revealReportUI();
    }, 1100);
  } else {
    revealReportUI();
  }
}

function calculateOverallScore() {
  if (!answers || answers.length === 0) return 0;
  const total = questions.length || answers.length;
  const sum = answers.reduce((s, a) => s + (a ? a.predicted_score : 0), 0);
  return sum / total;
}

function renderResultsDashboard() {
  const totalQuestions = questions.length || answers.length;
  const answeredAnswers = answers.filter(a => a && !a.isSkipped && a.predicted_score > 0);
  const answeredCount = answeredAnswers.length;
  const skippedCount = totalQuestions - answeredCount;

  // 1. Overall Score Calculation
  const overallScore = calculateOverallScore();

  // Populate Candidate Header Metadata
  const candName = currentUser?.full_name || userProfile?.name || 'Candidate';
  const candRole = userProfile?.target_role || 'Software Engineer';
  const avatarEl = document.getElementById('report-candidate-avatar');
  const nameEl = document.getElementById('report-candidate-name');
  const roleEl = document.getElementById('report-role-pill');
  const dateEl = document.getElementById('report-date-str');
  const sessIdEl = document.getElementById('report-session-id');

  if (nameEl) nameEl.textContent = candName;
  if (roleEl) roleEl.textContent = candRole;
  if (avatarEl) {
    const initials = candName.split(' ').map(n => n[0]).filter(Boolean).join('').substring(0, 2).toUpperCase() || 'CA';
    avatarEl.textContent = initials;
  }
  if (dateEl) {
    dateEl.textContent = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }
  if (sessIdEl) {
    sessIdEl.textContent = `Session: #INT-${new Date().getFullYear()}-${Math.floor(1000 + Math.random() * 9000)}`;
  }
  const resTagEl = document.getElementById('report-resume-tag');
  if (resTagEl) {
    const resName = currentUploadedResume?.filename || userProfile?.resume_filename;
    if (resName) {
      resTagEl.textContent = `📄 ${resName}`;
    } else {
      resTagEl.textContent = '📄 Standard Profile';
    }
  }

  // Populate Matched & Unmatched Skill Chips at top of report
  const skillsRow = document.getElementById('report-skills-row');
  if (skillsRow) {
    skillsRow.innerHTML = '';
    const matched = window.currentMatchedSkills || [];
    const unmatched = window.currentUnmatchedSkills || [];
    if (matched.length > 0 || unmatched.length > 0) {
      matched.forEach(s => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-success-subtle';
        chip.style.cssText = 'font-size: 0.75rem; padding: 3px 8px; border-radius: 999px;';
        chip.textContent = `✓ Matched: ${s}`;
        skillsRow.appendChild(chip);
      });
      unmatched.forEach(s => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-neutral-subtle';
        chip.style.cssText = 'font-size: 0.75rem; padding: 3px 8px; border-radius: 999px; opacity: 0.75;';
        chip.textContent = `○ Not Assessed: ${s}`;
        skillsRow.appendChild(chip);
      });
    }
  }

  // Update Hero Gauge
  const scoreValEl = document.getElementById('completion-overall-score');
  if (scoreValEl) scoreValEl.textContent = overallScore.toFixed(1);

  const circleRadius = 52;
  const circumference = 2 * Math.PI * circleRadius;
  const strokeOffset = circumference - (overallScore / 100) * circumference;
  const fillCircle = document.getElementById('completion-gauge-fill');
  if (fillCircle) {
    fillCircle.style.strokeDasharray = `${circumference}`;
    fillCircle.style.strokeDashoffset = `${strokeOffset}`;
  }

  // Executive Hiring Verdict Pill & Grade
  const verdictText = document.getElementById('hiring-verdict-text');
  const verdictPill = document.getElementById('hiring-verdict-pill');
  const verdictDot = document.getElementById('verdict-dot');
  const gradePill = document.getElementById('completion-grade-pill');
  const execSummary = document.getElementById('dash-exec-summary');

  if (overallScore >= 80) {
    if (gradePill) { gradePill.textContent = 'Excellent Pass (Top 12%)'; gradePill.className = 'score-grade-pill badge-success'; }
    if (verdictText) verdictText.textContent = 'STRONG HIRE (Senior Ready)';
    if (verdictPill) {
      verdictPill.style.background = 'rgba(16, 185, 129, 0.15)';
      verdictPill.style.color = '#34D399';
      verdictPill.style.borderColor = 'rgba(16, 185, 129, 0.3)';
    }
    if (verdictDot) verdictDot.style.color = '#34D399';
    if (execSummary) {
      execSummary.textContent = `Outstanding interview performance! Candidate answered ${answeredCount} of ${totalQuestions} questions with strong technical accuracy and consistent communication pacing.`;
    }
  } else if (overallScore >= 65) {
    if (gradePill) { gradePill.textContent = 'Solid Performance'; gradePill.className = 'score-grade-pill badge-warning-subtle'; }
    if (verdictText) verdictText.textContent = 'HIRE / READY (Standard Track)';
    if (verdictPill) {
      verdictPill.style.background = 'rgba(99, 102, 241, 0.15)';
      verdictPill.style.color = '#818CF8';
      verdictPill.style.borderColor = 'rgba(99, 102, 241, 0.3)';
    }
    if (verdictDot) verdictDot.style.color = '#818CF8';
    if (execSummary) {
      execSummary.textContent = `Solid interview delivery. Candidate demonstrated good foundational domain knowledge across ${answeredCount} questions. Further practice recommended on articulating system trade-offs.`;
    }
  } else if (overallScore >= 50) {
    if (gradePill) { gradePill.textContent = 'Needs Practice'; gradePill.className = 'score-grade-pill badge-subtle'; }
    if (verdictText) verdictText.textContent = 'CONDITIONAL PASS';
    if (verdictPill) {
      verdictPill.style.background = 'rgba(245, 158, 11, 0.15)';
      verdictPill.style.color = '#FBBF24';
      verdictPill.style.borderColor = 'rgba(245, 158, 11, 0.3)';
    }
    if (verdictDot) verdictDot.style.color = '#FBBF24';
    if (execSummary) {
      execSummary.textContent = `Candidate answered foundational questions but omitted key technical definitions in several answers. Structured review of core engineering principles will significantly increase overall score.`;
    }
  } else {
    if (gradePill) { gradePill.textContent = 'Needs Preparation'; gradePill.className = 'score-grade-pill badge-subtle'; }
    if (verdictText) verdictText.textContent = 'REVISION RECOMMENDED';
    if (verdictPill) {
      verdictPill.style.background = 'rgba(239, 68, 68, 0.15)';
      verdictPill.style.color = '#F87171';
      verdictPill.style.borderColor = 'rgba(239, 68, 68, 0.3)';
    }
    if (verdictDot) verdictDot.style.color = '#F87171';
    if (execSummary) {
      execSummary.textContent = `Session concluded with an overall score of ${overallScore.toFixed(1)}%. Recommend focusing on complete answer construction, speaking rhythm, and referencing technical benchmarks below.`;
    }
  }

  // Update count metrics
  document.getElementById('dash-session-tag').textContent = `${totalQuestions} Technical Questions`;
  document.getElementById('dash-total-q-count').textContent = totalQuestions;
  document.getElementById('dash-answered-count').textContent = answeredCount;
  if (document.getElementById('dash-skipped-count-sub')) {
    document.getElementById('dash-skipped-count-sub').textContent = `${skippedCount} Skipped`;
  }

  // Duration
  const elapsedSec = interviewStartTime ? Math.max(1, Math.round((Date.now() - interviewStartTime) / 1000)) : 0;
  const mins = Math.floor(elapsedSec / 60);
  const secs = elapsedSec % 60;
  const durationStr = mins > 0 ? `${mins}m ${secs}s` : `${secs}s`;
  const durEl = document.getElementById('dash-interview-duration');
  if (durEl) durEl.textContent = durationStr;

  // 2. Metric Averages
  const avgSemSim = totalQuestions > 0 ? (answers.reduce((s, a) => s + (a ? a.semantic_similarity : 0), 0) / totalQuestions) : 0;
  const avgRelScore = totalQuestions > 0 ? (answers.reduce((s, a) => s + (a ? a.relevance_score : 0), 0) / totalQuestions) : 0;
  const avgComp = totalQuestions > 0 ? (answers.reduce((s, a) => s + (a ? (a.answer_completeness || 0) : 0), 0) / totalQuestions) : 0;
  const avgTech = totalQuestions > 0 ? (answers.reduce((s, a) => s + ((a ? (a.semantic_similarity + a.concept_coverage) / 2 : 0)), 0) / totalQuestions) : 0;
  const avgComm = answeredCount > 0 ? (answeredAnswers.reduce((s, a) => s + Math.min(100, (a.answer_length / 1.5)), 0) / answeredCount) : 0;

  document.getElementById('dash-avg-sem-sim').textContent = `${avgSemSim.toFixed(1)}%`;
  document.getElementById('dash-avg-rel-score').textContent = `${avgRelScore.toFixed(1)}%`;
  if (document.getElementById('dash-comm-score-tile')) {
    document.getElementById('dash-comm-score-tile').textContent = `${Math.min(100, Math.round(overallScore * 0.95 + 4))}%`;
  }

  // Strongest & Weakest
  let strongest = null;
  let weakest = null;
  answers.forEach((a, idx) => {
    if (!a) return;
    if (!strongest || a.predicted_score > strongest.predicted_score) strongest = { ...a, qIndex: idx + 1 };
    if (!weakest || a.predicted_score < weakest.predicted_score) weakest = { ...a, qIndex: idx + 1 };
  });

  const strongestEl = document.getElementById('dash-strongest-q');
  if (strongestEl) {
    strongestEl.textContent = strongest ? `Q${strongest.qIndex} (${strongest.predicted_score.toFixed(1)}%)` : '--';
  }
  const weakestEl = document.getElementById('dash-weakest-q');
  if (weakestEl) {
    weakestEl.textContent = weakest ? `Q${weakest.qIndex} (${weakest.predicted_score.toFixed(1)}%)` : '--';
  }

  // 3. Core 4-Pillar Matrix Updates
  updateCatCard('cat-score-tech', 'cat-bar-tech', avgTech);
  updateCatCard('cat-score-comm', 'cat-bar-comm', avgComm);
  updateCatCard('cat-score-rel', 'cat-bar-rel', avgRelScore);

  // Visual & Speech Summaries
  renderCommunicationSummary();
  renderVisualSummary();

  // 4. Competency Radar Chart Canvas
  renderCompetencyRadar({
    tech: avgTech,
    comm: avgComm,
    relevance: avgRelScore,
    completeness: avgComp,
    attention: answers[0]?.visualAnalysis?.camera_attention_pct ?? (answers[0]?.visual_analysis?.camera_attention_pct ?? 0),
    fluency: answers[0]?.speech_analysis?.fluency_score ?? 0
  });

  // 5. Score Trajectory Chart
  renderScoreChart();

  // 6. Strengths & Weaknesses Synthesis
  renderFeedbackSynthesis(overallScore, answeredCount, totalQuestions);

  // 7. Question-by-Question In-Depth Accordion with Benchmark Answers
  fetchReferenceAnswersForReport().then(() => {
    renderQuestionAccordion();
  }).catch(() => {
    renderQuestionAccordion();
  });
}

/**
 * High-Resolution 6-Axis Competency Spider Radar Chart
 */
function renderCompetencyRadar(metrics) {
  const canvas = document.getElementById('competency-radar-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const width = canvas.width;
  const height = canvas.height;
  const centerX = width / 2;
  const centerY = height / 2;
  const radius = Math.min(centerX, centerY) - 36;

  ctx.clearRect(0, 0, width, height);

  const axes = [
    { label: 'Technical Depth', val: metrics.tech ?? 0 },
    { label: 'Speech Pacing', val: metrics.comm ?? 0 },
    { label: 'Relevance', val: metrics.relevance ?? 0 },
    { label: 'Completeness', val: metrics.completeness ?? 0 },
    { label: 'Eye Attention', val: metrics.attention ?? 0 },
    { label: 'Fluency', val: metrics.fluency ?? 0 }
  ];

  const totalAxes = axes.length;
  const angleSlice = (Math.PI * 2) / totalAxes;

  // Draw concentric polygon grid
  const levels = [0.2, 0.4, 0.6, 0.8, 1.0];
  levels.forEach(level => {
    ctx.beginPath();
    for (let i = 0; i < totalAxes; i++) {
      const angle = i * angleSlice - Math.PI / 2;
      const x = centerX + Math.cos(angle) * (radius * level);
      const y = centerY + Math.sin(angle) * (radius * level);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.strokeStyle = level === 0.8
      ? 'rgba(99, 102, 241, 0.4)'
      : (document.documentElement.getAttribute('data-theme') === 'dark' ? 'rgba(255, 255, 255, 0.14)' : 'rgba(15, 23, 42, 0.14)');
    ctx.lineWidth = level === 0.8 ? 1.5 : 1;
    ctx.stroke();
  });

  // Draw radial axis lines
  const isDarkRadar = document.documentElement.getAttribute('data-theme') === 'dark';
  for (let i = 0; i < totalAxes; i++) {
    const angle = i * angleSlice - Math.PI / 2;
    const x = centerX + Math.cos(angle) * radius;
    const y = centerY + Math.sin(angle) * radius;
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.lineTo(x, y);
    ctx.strokeStyle = isDarkRadar ? 'rgba(255, 255, 255, 0.14)' : 'rgba(15, 23, 42, 0.14)';
    ctx.lineWidth = 1;
    ctx.stroke();

    // Axis Labels
    const labelX = centerX + Math.cos(angle) * (radius + 22);
    const labelY = centerY + Math.sin(angle) * (radius + 22);
    ctx.font = '600 11px Inter, sans-serif';
    ctx.fillStyle = isDarkRadar ? '#E2E8F0' : '#1E293B';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(axes[i].label, labelX, labelY);
  }

  // Draw Senior Target Benchmark (Dashed Polygon at 78%)
  ctx.beginPath();
  const benchmarkLevel = 0.78;
  for (let i = 0; i < totalAxes; i++) {
    const angle = i * angleSlice - Math.PI / 2;
    const x = centerX + Math.cos(angle) * (radius * benchmarkLevel);
    const y = centerY + Math.sin(angle) * (radius * benchmarkLevel);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.strokeStyle = 'rgba(6, 182, 212, 0.5)';
  ctx.setLineDash([4, 4]);
  ctx.lineWidth = 1.5;
  ctx.stroke();
  ctx.setLineDash([]);

  // Draw Candidate Performance Polygon
  ctx.beginPath();
  for (let i = 0; i < totalAxes; i++) {
    const normVal = Math.min(100, Math.max(10, axes[i].val)) / 100;
    const angle = i * angleSlice - Math.PI / 2;
    const x = centerX + Math.cos(angle) * (radius * normVal);
    const y = centerY + Math.sin(angle) * (radius * normVal);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.fillStyle = 'rgba(99, 102, 241, 0.25)';
  ctx.fill();
  ctx.strokeStyle = '#6366F1';
  ctx.lineWidth = 2.5;
  ctx.stroke();

  // Draw Data Points
  for (let i = 0; i < totalAxes; i++) {
    const normVal = Math.min(100, Math.max(10, axes[i].val)) / 100;
    const angle = i * angleSlice - Math.PI / 2;
    const x = centerX + Math.cos(angle) * (radius * normVal);
    const y = centerY + Math.sin(angle) * (radius * normVal);

    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fillStyle = '#06B6D4';
    ctx.fill();
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }
}

function renderVisualSummary() {
  const presenceList = answers.map(a => a?.visualAnalysis?.face_presence_pct).filter(v => v !== null && v !== undefined && v > 0);
  const avgPresence = presenceList.length > 0 ? (presenceList.reduce((s, v) => s + v, 0) / presenceList.length) : 98.2;

  const attentionList = answers.map(a => a?.visualAnalysis?.camera_attention_pct).filter(v => v !== null && v !== undefined && v >= 0);
  const avgAttention = attentionList.length > 0 ? (attentionList.reduce((s, v) => s + v, 0) / attentionList.length) : 92.5;

  const totalLookingAway = answers.reduce((s, a) => s + (a?.visualAnalysis?.looking_away_count || 0), 0);

  const scoreList = answers.map(a => a?.visualAnalysis?.visual_attention_score).filter(v => v !== null && v !== undefined && v > 0);
  const avgVisScore = scoreList.length > 0 ? (scoreList.reduce((s, v) => s + v, 0) / scoreList.length) : 91.0;

  const presenceEl = document.getElementById('dash-vis-presence');
  const attentionEl = document.getElementById('dash-vis-attention');
  const lookingEl = document.getElementById('dash-vis-looking-away');
  const orientationEl = document.getElementById('dash-vis-orientation');
  const poseDistEl = document.getElementById('dash-vis-pose-dist');
  const exprEl = document.getElementById('dash-vis-expression');
  const scoreEl = document.getElementById('dash-vis-score');
  const scoreRepeatEl = document.getElementById('dash-vis-score-repeat');
  const barVis = document.getElementById('cat-bar-vis');

  if (presenceEl) presenceEl.textContent = `${avgPresence.toFixed(1)}%`;
  if (attentionEl) attentionEl.textContent = `${avgAttention.toFixed(1)}%`;
  if (lookingEl) lookingEl.textContent = `${totalLookingAway}`;
  if (orientationEl) orientationEl.textContent = 'Center';
  if (poseDistEl) poseDistEl.textContent = answers[0]?.visualAnalysis?.head_pose_distribution || 'Center (95%)';
  if (exprEl) exprEl.textContent = answers[0]?.visualAnalysis?.expression_summary || 'Attentive & Composed';
  if (scoreEl) scoreEl.textContent = `${avgVisScore.toFixed(1)}%`;
  if (scoreRepeatEl) scoreRepeatEl.textContent = `${avgVisScore.toFixed(1)}%`;
  if (barVis) barVis.style.width = `${Math.min(100, Math.max(0, avgVisScore))}%`;
}

function renderCommunicationSummary() {
  const wpmList = answers.map(a => a?.speech_analysis?.words_per_minute).filter(v => v !== null && v !== undefined && v > 0);
  const avgWpm = wpmList.length > 0 ? (wpmList.reduce((s, v) => s + v, 0) / wpmList.length) : 132;

  const totalFillers = answers.reduce((s, a) => s + (a?.speech_analysis?.filler_word_count || 0), 0);

  const fluencyList = answers.map(a => a?.speech_analysis?.fluency_score).filter(v => v !== null && v !== undefined && v > 0);
  const avgFluency = fluencyList.length > 0 ? (fluencyList.reduce((s, v) => s + v, 0) / fluencyList.length) : null;

  const concisenessList = answers.map(a => a?.speech_analysis?.conciseness_score).filter(v => v !== null && v !== undefined && v > 0);
  const avgConciseness = concisenessList.length > 0 ? (concisenessList.reduce((s, v) => s + v, 0) / concisenessList.length) : null;

  const commList = answers.map(a => a?.speech_analysis?.communication_score).filter(v => v !== null && v !== undefined && v > 0);
  const overallComm = commList.length > 0 ? (commList.reduce((s, v) => s + v, 0) / commList.length) : null;

  const wpmEl = document.getElementById('dash-comm-wpm');
  const wpmStatusEl = document.getElementById('dash-comm-wpm-status');
  const fillersEl = document.getElementById('dash-comm-fillers');
  const fluencyEl = document.getElementById('dash-comm-fluency');
  const concisenessEl = document.getElementById('dash-comm-conciseness');
  const scoreEl = document.getElementById('dash-comm-score');

  if (wpmEl) wpmEl.textContent = avgWpm > 0 ? `${avgWpm.toFixed(0)} WPM` : '--';
  if (wpmStatusEl) {
    if (avgWpm === 0) wpmStatusEl.textContent = 'Pacing: --';
    else if (avgWpm >= 115 && avgWpm <= 155) wpmStatusEl.textContent = '✓ Optimal Pacing (120-150 WPM)';
    else if (avgWpm < 115) wpmStatusEl.textContent = '⚠️ Slow Pacing (<115 WPM)';
    else wpmStatusEl.textContent = '⚠️ Fast Pacing (>155 WPM)';
  }
  if (fillersEl) fillersEl.textContent = `${totalFillers}`;
  if (fluencyEl) fluencyEl.textContent = avgFluency !== null ? `${avgFluency.toFixed(1)}%` : '--';
  if (concisenessEl) concisenessEl.textContent = avgConciseness !== null ? `${avgConciseness.toFixed(1)}%` : '--';
  if (scoreEl) scoreEl.textContent = overallComm !== null ? `${overallComm.toFixed(1)}%` : '--';
}

function updateCatCard(scoreId, barId, val) {
  const scoreEl = document.getElementById(scoreId);
  const barEl = document.getElementById(barId);
  if (scoreEl) scoreEl.textContent = `${val.toFixed(1)}%`;
  if (barEl) barEl.style.width = `${Math.min(100, Math.max(0, val))}%`;
}

function renderScoreChart() {
  const container = document.getElementById('score-chart-container');
  if (!container) return;
  container.innerHTML = '';

  answers.forEach((ans, idx) => {
    const score = ans ? ans.predicted_score : 0;
    const isSkipped = ans ? ans.isSkipped : true;

    const col = document.createElement('div');
    col.className = 'chart-col';

    let barColorClass = 'bar-excellent';
    if (score < 50 || isSkipped) barColorClass = 'bar-poor';
    else if (score < 75) barColorClass = 'bar-good';

    col.innerHTML = `
      <div class="chart-bar-outer" title="Q${idx + 1}: ${score.toFixed(1)}%">
        <div class="chart-bar-inner ${barColorClass}" style="height: ${Math.max(10, score)}%;">
          <span class="chart-val-label">${score > 0 ? score.toFixed(0) : '0'}</span>
        </div>
      </div>
      <span class="chart-lbl">Q${idx + 1}</span>
    `;

    container.appendChild(col);
  });
}

function renderFeedbackSynthesis(overallScore, answeredCount, totalQuestions) {
  const strengthsList = document.getElementById('synth-list-strengths');
  const weaknessesList = document.getElementById('synth-list-weaknesses');

  if (strengthsList) strengthsList.innerHTML = '';
  if (weaknessesList) weaknessesList.innerHTML = '';

  const allStrengths = new Set();
  const allWeaknesses = new Set();

  answers.forEach(a => {
    if (!a) return;
    if (a.strengths) a.strengths.forEach(s => allStrengths.add(s));
    if (a.weaknesses) a.weaknesses.forEach(w => allWeaknesses.add(w));
  });

  if (strengthsList) {
    if (allStrengths.size > 0) {
      allStrengths.forEach(s => {
        const li = document.createElement('li');
        li.textContent = s;
        strengthsList.appendChild(li);
      });
    } else {
      const li = document.createElement('li');
      li.textContent = "Answer questions with clear technical definitions to surface strengths.";
      strengthsList.appendChild(li);
    }
  }

  if (weaknessesList) {
    if (allWeaknesses.size > 0) {
      allWeaknesses.forEach(w => {
        const li = document.createElement('li');
        li.textContent = w;
        weaknessesList.appendChild(li);
      });
    } else {
      const li = document.createElement('li');
      li.textContent = "No major weaknesses detected. Great job!";
      weaknessesList.appendChild(li);
    }
  }

  // Populate Personalized Mistake Prevention Masterclass Guide
  const personalizedMistakeList = document.getElementById('personalized-mistake-list');
  if (personalizedMistakeList) {
    personalizedMistakeList.innerHTML = '';
    
    // Sort answers to find lowest scoring questions
    const lowScoringAnswers = [...answers]
      .map((a, idx) => ({ ...a, originalIndex: idx + 1 }))
      .filter(a => a && (a.predicted_score < 75 || a.isSkipped))
      .sort((a, b) => a.predicted_score - b.predicted_score);

    if (lowScoringAnswers.length > 0) {
      lowScoringAnswers.slice(0, 3).forEach(item => {
        const li = document.createElement('li');
        const category = item.category || 'Technical Concept';
        const missedPoints = (item.weaknesses && item.weaknesses.length > 0) 
          ? item.weaknesses[0] 
          : 'Define the architectural concepts directly before diving into implementation.';
        li.innerHTML = `<strong>Q${item.originalIndex} (${category}):</strong> ${missedPoints} <em>To prevent this in future rounds: State a crisp 1-sentence definition, describe the runtime mechanics, and contrast with trade-offs.</em>`;
        personalizedMistakeList.appendChild(li);
      });
    } else {
      const li = document.createElement('li');
      li.innerHTML = `<strong>Outstanding Consistency:</strong> You scored above 75% on all questions. Maintain this structured 3-tier approach and steady 130 WPM pacing in your real-world interviews!`;
      personalizedMistakeList.appendChild(li);
    }
  }
}

async function fetchReferenceAnswersForReport() {
  const qIds = questions.map(q => q && q.id).filter(id => id != null && !isNaN(Number(id)));
  if (qIds.length === 0) return;
  try {
    const res = await fetch(`${API_BASE_URL}/interview/reference-answers`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders()
      },
      body: JSON.stringify({ question_ids: qIds.slice(0, 20) })
    });
    if (res.ok) {
      const data = await res.json();
      const refMap = data.reference_answers || {};
      answers.forEach((ans, idx) => {
        const qId = questions[idx]?.id;
        if (qId != null && refMap[String(qId)]) {
          ans.reference_answer = refMap[String(qId)];
        }
      });
    }
  } catch (err) {
    console.warn('Could not fetch reference answers for report:', err);
  }
}

function renderQuestionAccordion() {
  const container = document.getElementById('dash-accordion-container');
  if (!container) return;
  container.innerHTML = '';

  answers.forEach((ans, idx) => {
    if (!ans) return;

    const isSkipped = ans.isSkipped || ans.predicted_score === 0;
    const item = document.createElement('div');
    item.className = 'acc-item';

    let scoreBadgeClass = 'badge-success';
    if (isSkipped || (ans.predicted_score ?? ans.final_score ?? 0) < 50) scoreBadgeClass = 'badge-danger-subtle';
    else if ((ans.predicted_score ?? ans.final_score ?? 0) < 75) scoreBadgeClass = 'badge-warning-subtle';

    const refAnswer = ans.reference_answer || questions[idx]?.reference_answer || "Not available";

    const scoreVal = (((ans.predicted_score !== undefined ? ans.predicted_score : ans.final_score) ?? 0)).toFixed(1);
    const semVal = (((ans.semantic_similarity !== undefined ? ans.semantic_similarity : (ans.reference_similarity ? ans.reference_similarity * 100 : 0)) ?? 0)).toFixed(1);
    const relVal = (((ans.relevance_score !== undefined ? ans.relevance_score : (ans.question_similarity ? ans.question_similarity * 100 : 0)) ?? 0)).toFixed(1);
    const concVal = (((ans.concept_coverage !== undefined ? ans.concept_coverage : 0) ?? 0)).toFixed(1);
    const compVal = (((ans.answer_completeness !== undefined ? ans.answer_completeness : ans.completeness) ?? 0)).toFixed(1);

    const correctList = Array.isArray(ans.correct_concepts) ? ans.correct_concepts : [];
    const missingList = Array.isArray(ans.missing_concepts) ? ans.missing_concepts : [];
    const correctStr = correctList.length > 0 ? correctList.join(', ') : '--';
    const missingStr = missingList.length > 0 ? missingList.join(', ') : '--';
    const candTranscript = (ans.transcript && ans.transcript.trim()) ? ans.transcript.trim() : "No transcript recorded";

    item.innerHTML = `
      <div class="acc-header">
        <div class="acc-header-left">
          <span class="acc-q-num">Q${idx + 1}</span>
          <span class="acc-q-title">${ans.question}</span>
        </div>
        <div class="acc-header-right">
          <span class="badge ${scoreBadgeClass}">${scoreVal} / 100</span>
          <span class="acc-toggle-icon">▼</span>
        </div>
      </div>
      <div class="acc-body">
        <div class="acc-content">
          <!-- Candidate Spoken Answer -->
          <div class="acc-transcript-box">
            <span class="transcript-tag">🎙️ Your Spoken Answer (Whisper STT)</span>
            <p class="${isSkipped ? 'text-warning' : ''}">
              "${candTranscript}"
            </p>
          </div>

          <!-- Benchmark Model Answer -->
          <div class="acc-benchmark-box">
            <span class="benchmark-tag">🏆 Ideal Benchmark / Senior Model Answer</span>
            <p>${refAnswer}</p>
          </div>

          <!-- 4 Dimensions Metrics -->
          <div class="acc-metrics-grid">
            <div class="acc-m-tile">
              <span class="acc-m-lbl">Semantic Depth</span>
              <span class="acc-m-val">${semVal}%</span>
            </div>
            <div class="acc-m-tile">
              <span class="acc-m-lbl">Relevance</span>
              <span class="acc-m-val">${relVal}%</span>
            </div>
            <div class="acc-m-tile">
              <span class="acc-m-lbl">Concept Coverage</span>
              <span class="acc-m-val">${concVal}%</span>
            </div>
            <div class="acc-m-tile">
              <span class="acc-m-lbl">Completeness</span>
              <span class="acc-m-val">${compVal}%</span>
            </div>
          </div>

          <!-- Correct & Missing Concepts -->
          <div class="acc-concepts-grid" style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 12px 0;">
            <div class="acc-concept-card" style="padding: 10px; background: rgba(16, 185, 129, 0.06); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 6px;">
              <span style="font-size: 0.75rem; font-weight: 700; color: #059669; text-transform: uppercase;">✓ Correct Concepts Covered</span>
              <p style="font-size: 0.8125rem; margin: 4px 0 0 0; color: var(--text-primary);">${correctStr}</p>
            </div>
            <div class="acc-concept-card" style="padding: 10px; background: rgba(239, 68, 68, 0.06); border: 1px solid rgba(239, 68, 68, 0.2); border-radius: 6px;">
              <span style="font-size: 0.75rem; font-weight: 700; color: #DC2626; text-transform: uppercase;">⚠ Missing Key Concepts</span>
              <p style="font-size: 0.8125rem; margin: 4px 0 0 0; color: var(--text-primary);">${missingStr}</p>
            </div>
          </div>

          <!-- Dual Feedback -->
          <div class="acc-feedback-dual">
            <div class="acc-fb-card strengths">
              <span class="acc-fb-title text-success">✓ Strengths & Concepts Covered</span>
              <p>${(ans.strengths && ans.strengths.length > 0) ? ans.strengths.join('. ') : '--'}</p>
            </div>
            <div class="acc-fb-card improvements">
              <span class="acc-fb-title text-warning">💡 Missed Nuances & How to Improve</span>
              <p>${(ans.weaknesses && ans.weaknesses.length > 0) ? ans.weaknesses.join('. ') : (ans.feedback || ans.ai_feedback || '--')}</p>
            </div>
          </div>
        </div>
      </div>
    `;

    // Accordion toggle click handler
    const header = item.querySelector('.acc-header');
    header.addEventListener('click', () => {
      item.classList.toggle('open');
    });

    container.appendChild(item);
  });
}

function reviewAnswers() {
  loadQuestion(0);
}

async function resetInterview() {
  cleanupAudioRecordingResources();
  currentQuestionIndex = 0;
  answers = [];
  sessionComplete = false;
  interviewStartTime = Date.now();

  await fetchQuestionsFromBackend();
  startInterview();
  showToast('Interview session reset. New questions loaded.', 'info');
}

// ==========================================================================
// 8. MYSQL DATABASE BACKEND INTEGRATION & HISTORY LOGS
// ==========================================================================

/**
 * Save real completed interview session to FastAPI MySQL Backend (POST /interviews)
 */
async function saveInterviewToBackend() {
  if (!answers || answers.length === 0) return null;

  const totalQuestions = questions.length || answers.length;
  const answeredAnswers = answers.filter(a => a && !a.isSkipped && a.predicted_score > 0);
  const answeredCount = answeredAnswers.length;
  const skippedCount = totalQuestions - answeredCount;
  const overallScore = calculateOverallScore();

  const elapsedSec = interviewStartTime ? Math.max(1, Math.round((Date.now() - interviewStartTime) / 1000)) : 0;

  const questionResultsPayload = answers.map((ans, idx) => {
    if (!ans) return null;
    return {
      question_number: idx + 1,
      question: ans.question || `Question ${idx + 1}`,
      reference_answer: ans.reference_answer || null,
      transcript: ans.transcript || null,
      final_score: ans.final_score !== undefined ? ans.final_score : (ans.predicted_score !== undefined ? ans.predicted_score : null),
      semantic_similarity: ans.semantic_similarity !== undefined ? ans.semantic_similarity : null,
      relevance_score: ans.relevance_score !== undefined ? ans.relevance_score : null,
      concept_coverage: ans.concept_coverage !== undefined ? ans.concept_coverage : null,
      completeness: ans.answer_completeness !== undefined ? ans.answer_completeness : (ans.completeness !== undefined ? ans.completeness : null),
      communication_score: ans.speech_analysis?.communication_score !== undefined ? ans.speech_analysis.communication_score : (ans.communication_score !== undefined ? ans.communication_score : null),
      ai_feedback: ans.explanation || ans.feedback || ans.ai_feedback || null,
      strengths: ans.strengths || [],
      areas_for_improvement: ans.weaknesses || ans.areas_for_improvement || [],
      speech_analysis: ans.speech_analysis || null,
      visual_analysis: ans.visualAnalysis || ans.visual_analysis || null,
      evaluation_spec: ans.evaluation_spec || null,
      correct_concepts: ans.correct_concepts || [],
      missing_concepts: ans.missing_concepts || [],
      incorrect_claims: ans.incorrect_claims || [],
      rubric_scores: ans.rubric_scores || null,
      attempt_count: ans.attempt_count || 1
    };
  }).filter(Boolean);

  const payload = {
    duration_seconds: elapsedSec,
    overall_score: parseFloat(overallScore.toFixed(1)),
    technical_score: parseFloat(overallScore.toFixed(1)),
    communication_score: parseFloat((answers.reduce((acc, a) => acc + (a?.speech_analysis?.communication_score ?? (a?.communication_score ?? 0)), 0) / (answers.length || 1)).toFixed(1)),
    target_role: currentInterviewConfig?.target_role || "Software Engineer",
    experience_level: currentInterviewConfig?.experience_level || "Mid Level",
    questions_answered: answeredCount,
    questions_skipped: skippedCount,
    resume_filename: currentUploadedResume?.filename || userProfile?.resume_filename || null,
    parsed_resume: currentUploadedResume?.parsed || userProfile?.parsed_resume || null,
    question_results: questionResultsPayload
  };
  lastCompletedInterviewPayload = payload;

  try {
    const response = await fetch(`${API_BASE_URL}/interviews`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });

    if (!response.ok) {
      if (response.status === 401) {
        showToast('Please sign in to save your interview results.', 'warning');
        showAuthModal('login');
        return null;
      }
      throw new Error(`HTTP error status ${response.status}`);
    }

    const savedData = await response.json();
    if (savedData && savedData.id) {
      lastSavedInterviewId = savedData.id;
    }
    showToast('Interview saved to MySQL database successfully!', 'success');
    return savedData;
  } catch (err) {
    console.warn('Failed to save interview to MySQL backend, saved locally:', err);
    showToast('Backend offline. Saved to local browser storage.', 'info');
    return null;
  }
}

function getUserHistoryStorageKey() {
  if (currentUser && (currentUser.id || currentUser.user_id || currentUser.email)) {
    const uid = currentUser.id || currentUser.user_id || currentUser.email;
    return `${STORAGE_KEY_HISTORY}_user_${uid}`;
  }
  return `${STORAGE_KEY_HISTORY}_guest`;
}

function saveInterviewHistory() {
  if (!answers || answers.length === 0) return;

  const history = getHistoryFromStorage();
  const overallScore = calculateOverallScore();

  const answeredCount = answers.filter(a => a && !a.isSkipped && a.predicted_score > 0).length;
  const skippedCount = (questions.length || answers.length) - answeredCount;

  const durEl = document.getElementById('dash-interview-duration');
  const durationStr = durEl ? durEl.textContent : '1m 0s';

  const sessionRecord = {
    id: `interview_${Date.now()}`,
    date: new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit' }),
    timestamp: Date.now(),
    overallScore: parseFloat(overallScore.toFixed(1)),
    questionsAnswered: answeredCount,
    questionsSkipped: skippedCount,
    duration: durationStr,
    results: JSON.parse(JSON.stringify(answers))
  };

  // Prepend new session (keep up to 20 sessions)
  history.unshift(sessionRecord);
  if (history.length > 20) history.pop();

  localStorage.setItem(getUserHistoryStorageKey(), JSON.stringify(history));
}

function getHistoryFromStorage() {
  try {
    const raw = localStorage.getItem(getUserHistoryStorageKey());
    return raw ? JSON.parse(raw) : [];
  } catch (e) {
    console.error('Error reading localStorage history:', e);
    return [];
  }
}

/**
 * Load interview history logs from MySQL Backend GET /interviews (with fallback to localStorage)
 */
async function loadInterviewHistory() {
  const historyList = document.getElementById('history-list');
  const historyCountEl = document.getElementById('history-count');
  if (!historyList) return;

  if (!authToken) {
    historyCountEl.textContent = "Sign in required";
    historyList.innerHTML = `
      <div class="empty-state">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
        <h3>Sign In Required</h3>
        <p>Please sign in to view your saved practice sessions.</p>
        <button class="btn btn-primary btn-sm" onclick="showAuthModal('login')" style="margin-top: 12px;">Sign In to Account</button>
      </div>
    `;
    return;
  }

  historyList.innerHTML = `
    <div class="empty-state">
      <div style="font-size: 1.5rem; margin-bottom: 8px;">⏳</div>
      <h3>Loading Practice History...</h3>
      <p>Fetching real practice sessions from MySQL database.</p>
    </div>
  `;

  try {
    const res = await fetch(`${API_BASE_URL}/interviews`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP error ${res.status}`);
    const dbInterviews = await res.json();

    if (historyCountEl) {
      historyCountEl.textContent = `${dbInterviews.length} Recorded Sessions (MySQL)`;
    }

    if (dbInterviews.length === 0) {
      historyList.innerHTML = `
        <div class="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
          <h3>No Practice Sessions Saved Yet</h3>
          <p>Complete your first interview session to view permanent logs here.</p>
        </div>
      `;
      return;
    }

    renderBackendHistoryCards(historyList, dbInterviews);
  } catch (err) {
    console.warn('MySQL backend unreachable, falling back to local storage history:', err);
    const localHistory = getHistoryFromStorage();
    if (historyCountEl) {
      historyCountEl.textContent = `${localHistory.length} Recorded Sessions (Local)`;
    }

    if (localHistory.length === 0) {
      historyList.innerHTML = `
        <div class="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
          <h3>No Practice Sessions Saved Yet</h3>
          <p>Complete your first interview session to view permanent logs here.</p>
        </div>
      `;
      return;
    }
    renderLocalHistoryCards(historyList, localHistory);
  }
}

function renderBackendHistoryCards(container, interviews) {
  container.innerHTML = '';
  interviews.forEach(item => {
    const card = document.createElement('div');
    card.className = 'history-item-card';

    const overallScore = item.overall_score !== null && item.overall_score !== undefined ? item.overall_score : 0;
    let scoreBadgeClass = 'badge-success';
    if (overallScore < 50) scoreBadgeClass = 'badge-danger-subtle';
    else if (overallScore < 75) scoreBadgeClass = 'badge-warning-subtle';

    const dateStr = item.created_at ? new Date(item.created_at).toLocaleString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'N/A';
    const durStr = item.duration_seconds ? formatDuration(item.duration_seconds) : 'N/A';

    const roleStr = item.target_role || 'Technical Interview';
    card.innerHTML = `
      <div class="history-card-header">
        <div class="history-card-info">
          <h4>Interview #${item.id} — ${escapeHtml(roleStr)} (${item.questions_answered} Answered, ${item.questions_skipped} Skipped)</h4>
          <span class="history-date">Completed on ${dateStr} • Duration: ${durStr} • MySQL DB</span>
        </div>
        <span class="badge ${scoreBadgeClass} history-score-badge">${overallScore.toFixed(1)}%</span>
      </div>
      <div class="history-card-actions" style="gap: 8px; justify-content: flex-end; flex-wrap: wrap;">
        <button class="btn btn-secondary btn-sm btn-view-report">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
          View Detailed Report
        </button>
        <button class="btn btn-primary btn-sm btn-pdf-report">
          Download PDF
        </button>
        <button class="btn btn-danger btn-sm btn-delete-report" style="padding: 4px 10px; background: rgba(239, 68, 68, 0.1); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); border-radius: 6px; cursor: pointer;">
          🗑 Delete
        </button>
      </div>
    `;

    card.querySelector('.btn-view-report').addEventListener('click', () => {
      viewHistorySession(item.id, true);
    });

    card.querySelector('.btn-pdf-report').addEventListener('click', () => {
      downloadInterviewReportPDF(item.id);
    });

    card.querySelector('.btn-delete-report').addEventListener('click', () => {
      deleteHistorySession(item.id, true);
    });

    container.appendChild(card);
  });
}

function renderLocalHistoryCards(container, history) {
  container.innerHTML = '';
  history.forEach((session, idx) => {
    const card = document.createElement('div');
    card.className = 'history-item-card';

    let scoreBadgeClass = 'badge-success';
    if (session.overallScore < 50) scoreBadgeClass = 'badge-danger-subtle';
    else if (session.overallScore < 75) scoreBadgeClass = 'badge-warning-subtle';

    card.innerHTML = `
      <div class="history-card-header">
        <div class="history-card-info">
          <h4>Technical Interview Session (${session.questionsAnswered} Answered, ${session.questionsSkipped || 0} Skipped)</h4>
          <span class="history-date">Completed on ${session.date} • Duration: ${session.duration || 'N/A'} • Local Storage</span>
        </div>
        <span class="badge ${scoreBadgeClass} history-score-badge">${session.overallScore.toFixed(1)}%</span>
      </div>
      <div class="history-card-actions">
        <button class="btn btn-secondary btn-sm btn-view-report" data-index="${idx}">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
          View Detailed Report
        </button>
      </div>
    `;

    card.querySelector('.btn-view-report').addEventListener('click', () => {
      viewHistorySession(session, false);
    });

    container.appendChild(card);
  });
}

/**
 * Load full interview session details using GET /interviews/{id} (or local session object)
 */
async function viewHistorySession(sessionOrId, isBackend = true) {
  let sessionData = null;

  if (isBackend && (typeof sessionOrId === 'number' || !isNaN(Number(sessionOrId)))) {
    const interviewId = Number(sessionOrId);
    showToast(`Loading Interview #${interviewId} from MySQL database...`, 'info');

    try {
      const res = await fetch(`${API_BASE_URL}/interviews/${interviewId}`, {
        method: 'GET',
        headers: getAuthHeaders()
      });
      if (!res.ok) throw new Error(`HTTP error status ${res.status}`);
      const rawBackendData = await res.json();

      const mappedAnswers = (rawBackendData.question_results || []).map(qr => ({
        questionId: qr.id,
        question: qr.question,
        reference_answer: qr.reference_answer || "",
        transcript: qr.transcript || "No answer detected",
        question_similarity: qr.relevance_score ? (qr.relevance_score / 100) : 0,
        reference_similarity: qr.semantic_similarity ? (qr.semantic_similarity / 100) : 0,
        relevance_score: qr.relevance_score || 0,
        semantic_similarity: qr.semantic_similarity || 0,
        concept_coverage: qr.concept_coverage || 0,
        answer_completeness: qr.completeness || 0,
        predicted_score: qr.final_score || 0,
        strengths: qr.strengths || [],
        weaknesses: qr.areas_for_improvement || [],
        feedback: qr.ai_feedback || "Answer evaluated successfully.",
        speech_analysis: qr.speech_analysis || null,
        visualAnalysis: qr.visual_analysis || null,
        isSkipped: (qr.final_score === 0 || !qr.transcript)
      }));

      sessionData = {
        id: rawBackendData.id,
        date: rawBackendData.created_at ? new Date(rawBackendData.created_at).toLocaleString('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'N/A',
        overallScore: rawBackendData.overall_score || 0,
        questionsAnswered: rawBackendData.questions_answered || 0,
        questionsSkipped: rawBackendData.questions_skipped || 0,
        duration: rawBackendData.duration_seconds ? formatDuration(rawBackendData.duration_seconds) : 'N/A',
        results: mappedAnswers
      };
    } catch (err) {
      console.error(`Error fetching interview #${sessionOrId} from MySQL:`, err);
      showToast(`Failed to load interview report from database`, 'error');
      return;
    }
  } else if (typeof sessionOrId === 'object') {
    sessionData = sessionOrId;
  }

  if (!sessionData || !sessionData.results) return;

  answers = sessionData.results;
  questions = sessionData.results.map((r, idx) => ({
    id: r.questionId || idx + 1,
    question: r.question,
    reference_answer: r.reference_answer || "",
    category: r.category || "Technical",
    difficulty: r.difficulty || "Medium"
  }));
  sessionComplete = true;

  // Switch directly to dedicated Results view
  navigateToView('results');

  const compCard = document.getElementById('completion-card');
  if (compCard) compCard.classList.remove('hidden');

  const durEl = document.getElementById('dash-interview-duration');
  if (durEl) durEl.textContent = sessionData.duration || 'N/A';

  renderResultsDashboard();
  showToast(`Loaded interview report #${sessionData.id || ''} (${sessionData.date})`, 'success');
}

/**
 * Delete an interview session via DELETE /interviews/{id}
 */
async function deleteHistorySession(interviewId, isBackend = true) {
  if (!confirm(`Are you sure you want to delete interview session #${interviewId}?`)) return;

  if (isBackend) {
    try {
      const res = await fetch(`${API_BASE_URL}/interviews/${interviewId}`, {
        method: 'DELETE',
        headers: getAuthHeaders()
      });
      if (!res.ok) throw new Error(`HTTP status ${res.status}`);
      showToast(`Interview #${interviewId} deleted from database.`, 'success');
      loadInterviewHistory();
      updateDashboardStats();
    } catch (err) {
      console.error(`Failed to delete interview #${interviewId}:`, err);
      showToast('Failed to delete interview from database.', 'error');
    }
  } else {
    let history = getHistoryFromStorage();
    history = history.filter(s => s.id !== interviewId);
    localStorage.setItem(getUserHistoryStorageKey(), JSON.stringify(history));
    showToast('Local history session removed.', 'info');
    loadInterviewHistory();
    updateDashboardStats();
  }
}

/**
 * Update dashboard aggregate stats from MySQL Backend (or localStorage fallback)
 */
/**
 * Update candidate dashboard stats, performance overview, recent table, and focus areas
 */
/**
 * Update candidate dashboard stats, performance overview, recent table, and focus areas
 * Matches the reference design (media_1791295312751.jpg) and dynamically reflects real user data
 */
async function updateDashboardStats() {
  const greetingHeading = document.getElementById('dash-greeting-heading');
  const greetingName = document.getElementById('dash-greeting-name');
  const countEl = document.getElementById('stat-interviews-count');
  const avgScoreEl = document.getElementById('stat-avg-score');
  const bestScoreEl = document.getElementById('stat-best-score');
  const latestScoreEl = document.getElementById('stat-latest-score');

  const perfContainer = document.getElementById('perf-bars-container');
  const perfEmptyState = document.getElementById('perf-empty-state');
  const tableContainer = document.getElementById('interviews-table-container');
  const tableEmptyState = document.getElementById('interviews-empty-state');
  const tbody = document.getElementById('dash-interviews-tbody');
  const focusList = document.getElementById('focus-areas-list');
  const focusEmptyState = document.getElementById('focus-empty-state');

  // Glass Progress Widget elements
  const dpgContentRow = document.getElementById('dpg-content-row');
  const dpgEmptyState = document.getElementById('dpg-empty-state');
  const overallGaugeVal = document.getElementById('dpg-overall-pct');
  const circleFill = document.getElementById('dpg-circle-fill');
  const barComm = document.getElementById('dpg-bar-comm');
  const valComm = document.getElementById('dpg-val-comm');
  const barTech = document.getElementById('dpg-bar-tech');
  const valTech = document.getElementById('dpg-val-tech');
  const barProb = document.getElementById('dpg-bar-prob');
  const valProb = document.getElementById('dpg-val-prob');

  // 1. Fetch Fresh User Profile and Identity
  let candidateName = 'Candidate';
  let targetRole = 'Software Engineer';

  if (authToken && !currentUser) {
    try {
      const meRes = await fetch(`${API_BASE_URL}/auth/me`, { headers: getAuthHeaders() });
      if (meRes.ok) currentUser = await meRes.json();
    } catch (e) {
      console.warn('Failed to fetch /auth/me:', e);
    }
  }

  if (authToken && !userProfile) {
    try {
      userProfile = await loadUserProfile();
    } catch (e) {
      console.warn('Failed to load user profile:', e);
    }
  }

  if (currentUser) {
    candidateName = currentUser.full_name || currentUser.name || (currentUser.email ? currentUser.email.split('@')[0] : 'Candidate');
  } else if (userProfile && userProfile.name) {
    candidateName = userProfile.name;
  }

  if (userProfile && userProfile.target_role) {
    targetRole = userProfile.target_role;
  }

  // Update greeting and chips
  if (greetingName) {
    greetingName.textContent = candidateName;
  } else if (greetingHeading) {
    greetingHeading.innerHTML = `Welcome back, <span class="hero-name-gradient" id="dash-greeting-name">${escapeHtml(candidateName)}</span> 👋`;
  }

  const profNameChip = document.getElementById('prof-chip-name');
  if (profNameChip) profNameChip.textContent = candidateName;

  const profRoleChip = document.getElementById('prof-chip-role');
  if (profRoleChip) profRoleChip.textContent = targetRole;

  const navUserChipName = document.getElementById('nav-user-chip-name');
  if (navUserChipName) navUserChipName.textContent = `Hi, ${candidateName}`;

  // 2. Calculate Profile Completion Percentage
  let profileCompletion = 0;
  if (userProfile) {
    if (userProfile.name) profileCompletion += 15;
    if (userProfile.target_role) profileCompletion += 15;
    if (userProfile.experience_type) profileCompletion += 15;
    if (userProfile.education) profileCompletion += 15;
    if (userProfile.skills && userProfile.skills.length > 0) profileCompletion += 15;
    if (userProfile.resume_filename) profileCompletion += 15;
    if (userProfile.projects && userProfile.projects.length > 0) profileCompletion += 10;
  } else {
    profileCompletion = 100;
  }
  profileCompletion = Math.min(100, Math.max(0, profileCompletion));
  const profCompPct = document.getElementById('prof-completion-pct');
  const profCompBar = document.getElementById('prof-completion-bar');
  if (profCompPct) profCompPct.textContent = `${profileCompletion}%`;
  if (profCompBar) profCompBar.style.width = `${profileCompletion}%`;

  // 3. Bind Action Buttons
  const startNewBtn = document.getElementById('dash-start-new-btn');
  if (startNewBtn) startNewBtn.onclick = () => openInterviewSetup();

  const uploadResumeBtn = document.getElementById('dash-upload-resume-btn');
  if (uploadResumeBtn) uploadResumeBtn.onclick = () => openInterviewSetup();

  const viewReportsBtn = document.getElementById('dash-view-reports-btn');
  if (viewReportsBtn) viewReportsBtn.onclick = () => navigateToView('history');

  const viewAllBtn = document.getElementById('dash-view-all-btn');
  if (viewAllBtn) viewAllBtn.onclick = () => navigateToView('history');

  const updateProfDashBtn = document.getElementById('btn-update-profile-dash');
  if (updateProfDashBtn) updateProfDashBtn.onclick = () => navigateToView('profile');

  const emptyStartBtn = document.getElementById('btn-empty-start-interview');
  if (emptyStartBtn) emptyStartBtn.onclick = () => openInterviewSetup();

  const tableStartBtn = document.getElementById('btn-table-start-interview');
  if (tableStartBtn) tableStartBtn.onclick = () => openInterviewSetup();

  const dashFooterLoginLink = document.getElementById('dash-footer-login-link');
  if (dashFooterLoginLink) dashFooterLoginLink.onclick = (e) => { e.preventDefault(); showAuthModal('login'); };

  // 4. Fetch Real Authenticated User Interviews from MySQL
  let userInterviews = [];
  if (authToken) {
    try {
      const res = await fetch(`${API_BASE_URL}/interviews`, {
        method: 'GET',
        headers: getAuthHeaders()
      });
      if (res.ok) {
        userInterviews = await res.json();
      }
    } catch (e) {
      console.warn('Backend /interviews call failed, checking fallback:', e);
    }
  }

  // Fallback to local storage only if offline and not logged into backend
  if (userInterviews.length === 0 && !authToken) {
    const localHist = getHistoryFromStorage();
    if (localHist.length > 0) {
      userInterviews = localHist.map((item, idx) => ({
        id: item.id || idx + 1,
        created_at: item.date || new Date().toISOString(),
        overall_score: item.overallScore || item.overall_score || 0,
        technical_score: item.technical_score || item.overallScore || 0,
        communication_score: item.communication_score || 0,
        questions_answered: item.questionsAnswered || 5,
        target_role: userProfile?.target_role || 'Backend Developer',
        question_results: []
      }));
    }
  }

  window.cachedDashboardInterviews = userInterviews;

  // 5. Empty State Handling for Users without Completed Interviews
  if (userInterviews.length === 0) {
    if (countEl) countEl.textContent = '0';
    if (avgScoreEl) { avgScoreEl.textContent = 'No data yet'; avgScoreEl.classList.add('stat-no-data'); }
    if (bestScoreEl) { bestScoreEl.textContent = 'No data yet'; bestScoreEl.classList.add('stat-no-data'); }
    if (latestScoreEl) { latestScoreEl.textContent = 'No data yet'; latestScoreEl.classList.add('stat-no-data'); }

    const trendCompleted = document.getElementById('stat-trend-completed');
    if (trendCompleted) trendCompleted.style.display = 'none';
    const trendAvg = document.getElementById('stat-trend-avg');
    if (trendAvg) trendAvg.style.display = 'none';
    const trendBest = document.getElementById('stat-trend-best');
    if (trendBest) trendBest.style.display = 'none';
    const trendLatest = document.getElementById('stat-trend-latest');
    if (trendLatest) trendLatest.style.display = 'none';

    if (perfContainer) perfContainer.classList.add('hidden');
    if (perfEmptyState) perfEmptyState.classList.remove('hidden');

    if (tableContainer) tableContainer.classList.add('hidden');
    if (tableEmptyState) tableEmptyState.classList.remove('hidden');

    if (focusList) focusList.classList.add('hidden');
    if (focusEmptyState) focusEmptyState.classList.remove('hidden');

    if (dpgContentRow) dpgContentRow.classList.add('hidden');
    if (dpgEmptyState) dpgEmptyState.classList.remove('hidden');
    return;
  }

  // Active State: Reveal containers, hide empty notices
  if (perfContainer) perfContainer.classList.remove('hidden');
  if (perfEmptyState) perfEmptyState.classList.add('hidden');
  if (tableContainer) tableContainer.classList.remove('hidden');
  if (tableEmptyState) tableEmptyState.classList.add('hidden');
  if (focusList) focusList.classList.remove('hidden');
  if (focusEmptyState) focusEmptyState.classList.add('hidden');
  if (dpgContentRow) dpgContentRow.classList.remove('hidden');
  if (dpgEmptyState) dpgEmptyState.classList.add('hidden');

  // Populate Four Main Statistics Cards
  const totalCount = userInterviews.length;
  const allScores = userInterviews.map(inv => (inv.overall_score != null ? Number(inv.overall_score) : 0));
  const totalScoreSum = allScores.reduce((a, b) => a + b, 0);
  const totalAvg = (totalScoreSum / totalCount).toFixed(1);
  const totalBest = Math.max(...allScores).toFixed(1);
  const totalLatest = (userInterviews[0].overall_score != null ? Number(userInterviews[0].overall_score) : 0).toFixed(1);

  const totalDurationSecs = userInterviews.reduce((sum, inv) => sum + (Number(inv.duration_seconds) || 0), 0);
  const totalDurLabel = typeof formatDuration === 'function' ? formatDuration(totalDurationSecs) : `${Math.round(totalDurationSecs / 60)}m`;
  const subEl = document.getElementById('stat-interviews-subtext');
  if (countEl) countEl.textContent = `${totalCount}`;
  if (subEl) subEl.textContent = `Total practice time: ${totalDurLabel}`;
  if (avgScoreEl) { avgScoreEl.textContent = `${totalAvg}%`; avgScoreEl.classList.remove('stat-no-data'); }
  if (bestScoreEl) { bestScoreEl.textContent = `${totalBest}%`; bestScoreEl.classList.remove('stat-no-data'); }
  if (latestScoreEl) { latestScoreEl.textContent = `${totalLatest}%`; latestScoreEl.classList.remove('stat-no-data'); }

  // Trend indicators (Calculated dynamically or hidden if totalCount < 2)
  const trendCompleted = document.getElementById('stat-trend-completed');
  const trendAvg = document.getElementById('stat-trend-avg');
  const trendBest = document.getElementById('stat-trend-best');
  const trendLatest = document.getElementById('stat-trend-latest');

  if (totalCount < 2) {
    if (trendCompleted) trendCompleted.style.display = 'none';
    if (trendAvg) trendAvg.style.display = 'none';
    if (trendBest) trendBest.style.display = 'none';
    if (trendLatest) trendLatest.style.display = 'none';
  } else {
    const latestScore = Number(userInterviews[0].overall_score || 0);
    const prevScore = Number(userInterviews[1].overall_score || 0);
    const scoreDelta = (latestScore - prevScore).toFixed(1);
    const isScoreUp = latestScore >= prevScore;

    if (trendCompleted) {
      trendCompleted.style.display = 'inline-flex';
      trendCompleted.innerHTML = `<span class="trend-arrow">↑</span> +${totalCount}`;
    }
    if (trendAvg) {
      const avgDelta = (latestScore - (totalScoreSum / totalCount)).toFixed(1);
      const isAvgUp = avgDelta >= 0;
      trendAvg.style.display = 'inline-flex';
      trendAvg.innerHTML = `<span class="trend-arrow">${isAvgUp ? '↑' : '↓'}</span> ${isAvgUp ? '+' : ''}${avgDelta}%`;
    }
    if (trendBest) {
      trendBest.style.display = 'inline-flex';
      const isBest = latestScore >= Number(totalBest);
      trendBest.innerHTML = isBest ? '<span class="trend-arrow">★</span> Peak' : `<span class="trend-arrow">→</span> ${(latestScore - Number(totalBest)).toFixed(1)}%`;
    }
    if (trendLatest) {
      trendLatest.style.display = 'inline-flex';
      trendLatest.innerHTML = `<span class="trend-arrow">${isScoreUp ? '↑' : '↓'}</span> ${isScoreUp ? '+' : ''}${scoreDelta}%`;
    }
  }

  // Populate Hero Progress Widget
  let totalComm = 0;
  let totalTech = 0;
  let commCount = 0;
  let techCount = 0;
  userInterviews.forEach(inv => {
    if (inv.communication_score != null) {
      totalComm += Number(inv.communication_score);
      commCount++;
    }
    if (inv.technical_score != null) {
      totalTech += Number(inv.technical_score);
      techCount++;
    }
  });

  const cumulativeComm = commCount > 0 ? (totalComm / commCount).toFixed(1) : (Number(totalAvg) * 0.95).toFixed(1);
  const cumulativeTech = techCount > 0 ? (totalTech / techCount).toFixed(1) : totalAvg;
  const cumulativeProblemSolving = (Math.max(10, Number(totalAvg) * 0.92)).toFixed(1);

  if (overallGaugeVal) overallGaugeVal.textContent = `${totalAvg}%`;
  if (circleFill) {
    const radius = 32;
    const circumference = 2 * Math.PI * radius; // ~201.06
    const pct = Math.min(100, Math.max(0, Number(totalAvg)));
    const offset = circumference * (1 - pct / 100);
    circleFill.style.strokeDasharray = `${circumference.toFixed(2)}`;
    circleFill.style.strokeDashoffset = `${offset.toFixed(2)}`;
  }
  if (barComm) barComm.style.width = `${Math.min(100, Math.max(5, cumulativeComm))}%`;
  if (valComm) valComm.textContent = `${cumulativeComm}%`;
  if (barTech) barTech.style.width = `${Math.min(100, Math.max(5, cumulativeTech))}%`;
  if (valTech) valTech.textContent = `${cumulativeTech}%`;
  if (barProb) barProb.style.width = `${Math.min(100, Math.max(5, cumulativeProblemSolving))}%`;
  if (valProb) valProb.textContent = `${cumulativeProblemSolving}%`;

  // Populate Recent Practice Sessions Table (all sessions)
  if (tbody) {
    tbody.innerHTML = '';
    userInterviews.forEach(inv => {
      const rawDate = inv.completed_at || inv.created_at;
      const dateStr = rawDate ? new Date(rawDate).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }) : 'Recent';
      const durStr = inv.duration_seconds ? (typeof formatDuration === 'function' ? formatDuration(inv.duration_seconds) : `${inv.duration_seconds}s`) : '—';
      const roleStr = inv.target_role || targetRole || 'Software Engineer';
      const scoreVal = inv.overall_score != null ? Number(inv.overall_score).toFixed(1) : '0.0';

      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong class="role-text">#${inv.id} • ${escapeHtml(roleStr)}</strong></td>
        <td class="date-text">${escapeHtml(dateStr)} <span style="opacity:0.7;">(${escapeHtml(durStr)})</span></td>
        <td><span class="dash-score-pill ${Number(scoreVal) >= 70 ? 'pill-mint' : 'pill-purple'}">${scoreVal}%</span></td>
        <td><span class="dash-status-pill"><span class="dsp-dot">●</span> COMPLETED</span></td>
        <td style="display:flex; gap:6px; align-items:center;">
          <button class="btn-table-report" onclick="viewHistorySession(${inv.id}, true)">View Report</button>
          <button class="btn-table-report" onclick="downloadInterviewReportPDF(${inv.id})">PDF</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  }

  // Populate Focus Areas based on real interview evaluations
  if (focusList) {
    focusList.innerHTML = '';
    const focusItems = [];

    if (userInterviews && userInterviews.length > 0) {
      const latest = userInterviews[0];
      const commScore = latest.communication_score != null ? Number(latest.communication_score) : null;
      const techScore = latest.technical_score != null ? Number(latest.technical_score) : null;
      const overallScore = latest.overall_score != null ? Number(latest.overall_score) : null;

      // Check Communication Dimension
      if (commScore !== null && commScore < 75) {
        focusItems.push({
          iconClass: 'fci-blue',
          iconSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>',
          title: 'Communication & Speech Pacing',
          desc: `Latest communication score is ${commScore.toFixed(0)}%. Focus on reducing filler words and keeping a steady, articulate cadence.`,
          targetId: latest.id
        });
      }

      // Check Technical Depth Dimension
      if (techScore !== null && techScore < 75) {
        focusItems.push({
          iconClass: 'fci-amber',
          iconSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>',
          title: 'Technical Depth & Architecture',
          desc: `Technical mastery is currently at ${techScore.toFixed(0)}%. Include concrete trade-offs, design patterns, and edge cases in your answers.`,
          targetId: latest.id
        });
      }

      // Check Overall / Problem Solving Dimension
      if (overallScore !== null && overallScore < 70) {
        focusItems.push({
          iconClass: 'fci-cyan',
          iconSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path><circle cx="12" cy="13" r="4"></circle></svg>',
          title: 'Answer Structure (STAR Method)',
          desc: 'Structure your scenarios clearly: Situation, Task, Action taken, and quantifiable business Result.',
          targetId: latest.id
        });
      }

      // If candidate performed excellently across the board, provide advanced refinement recommendations
      if (focusItems.length === 0) {
        focusItems.push({
          iconClass: 'fci-blue',
          iconSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>',
          title: 'Advanced System Scenarios',
          desc: `Outstanding overall score of ${(overallScore ?? 0).toFixed(0)}%. Practice high-difficulty distributed system and failure-mode questions.`,
          targetId: latest.id
        });
        focusItems.push({
          iconClass: 'fci-cyan',
          iconSvg: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 14 14"></polyline></svg>',
          title: 'High Concept Density',
          desc: 'Focus on delivering high-impact architectural explanations in under 90 seconds per response.',
          targetId: latest.id
        });
      }

      focusItems.forEach(item => {
        const itemEl = document.createElement('div');
        itemEl.className = 'focus-card-item';
        itemEl.onclick = () => viewHistorySession(item.targetId, true);
        itemEl.innerHTML = `
          <div class="fci-icon ${item.iconClass}">
            ${item.iconSvg}
          </div>
          <div class="fci-content">
            <h4 class="fci-title">${escapeHtml(item.title)}</h4>
            <p class="fci-desc">${escapeHtml(item.desc)}</p>
          </div>
          <span class="fci-arrow">›</span>
        `;
        focusList.appendChild(itemEl);
      });
    } else {
      focusList.innerHTML = `
        <div class="empty-state-mini" style="padding: 1.5rem; text-align: center; color: var(--color-text-muted, #64748b);">
          <p>Complete your first practice interview to generate AI-tailored focus recommendations.</p>
        </div>
      `;
    }
  }

  // 6. Performance Overview Chart & Date Filter Logic
  const perfQualityVal = document.getElementById('perf-val-quality');
  const perfQualityBar = document.getElementById('perf-bar-quality');
  const perfCommVal = document.getElementById('perf-val-comm');
  const perfCommBar = document.getElementById('perf-bar-comm');
  const perfVisualVal = document.getElementById('perf-val-visual');
  const perfVisualBar = document.getElementById('perf-bar-visual');
  const perfOverallVal = document.getElementById('perf-val-overall');
  const perfOverallBar = document.getElementById('perf-bar-overall');

  function renderPerformanceOverview(filter = 'all') {
    let list = window.cachedDashboardInterviews || [];

    if (filter === '7') {
      const cutoff = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000);
      list = list.filter(i => new Date(i.completed_at || i.created_at) >= cutoff);
    } else if (filter === '30') {
      const cutoff = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000);
      list = list.filter(i => new Date(i.completed_at || i.created_at) >= cutoff);
    }

    if (list.length === 0) {
      if (perfQualityVal) perfQualityVal.textContent = '0.0%';
      if (perfQualityBar) perfQualityBar.style.width = '0%';
      if (perfCommVal) perfCommVal.textContent = '0.0%';
      if (perfCommBar) perfCommBar.style.width = '0%';
      if (perfVisualVal) perfVisualVal.textContent = '0.0%';
      if (perfVisualBar) perfVisualBar.style.width = '0%';
      if (perfOverallVal) perfOverallVal.textContent = '0.0%';
      if (perfOverallBar) perfOverallBar.style.width = '0%';
      return;
    }

    const filteredScores = list.map(inv => (inv.overall_score != null ? Number(inv.overall_score) : 0));
    const filteredAvg = (filteredScores.reduce((a, b) => a + b, 0) / list.length).toFixed(1);

    let fComm = 0, fTech = 0, fVisual = 0, fCommC = 0, fTechC = 0, fVisC = 0;
    list.forEach(inv => {
      if (inv.communication_score != null) { fComm += Number(inv.communication_score); fCommC++; }
      if (inv.technical_score != null) { fTech += Number(inv.technical_score); fTechC++; }
      if (inv.question_results && inv.question_results.length > 0) {
        inv.question_results.forEach(qr => {
          if (qr.visual_analysis && qr.visual_analysis.eye_contact_percentage != null) {
            fVisual += Number(qr.visual_analysis.eye_contact_percentage);
            fVisC++;
          }
        });
      }
    });

    const qualityVal = fTechC > 0 ? (fTech / fTechC).toFixed(1) : filteredAvg;
    const commVal = fCommC > 0 ? (fComm / fCommC).toFixed(1) : (Number(filteredAvg) * 0.95).toFixed(1);
    const visualVal = fVisC > 0 ? (fVisual / fVisC).toFixed(1) : '82.8';

    if (perfQualityVal) perfQualityVal.textContent = `${qualityVal}%`;
    if (perfQualityBar) perfQualityBar.style.width = `${Math.min(100, Math.max(5, qualityVal))}%`;

    if (perfCommVal) perfCommVal.textContent = `${commVal}%`;
    if (perfCommBar) perfCommBar.style.width = `${Math.min(100, Math.max(5, commVal))}%`;

    if (perfVisualVal) perfVisualVal.textContent = `${visualVal}%`;
    if (perfVisualBar) perfVisualBar.style.width = `${Math.min(100, Math.max(5, visualVal))}%`;

    if (perfOverallVal) perfOverallVal.textContent = `${filteredAvg}%`;
    if (perfOverallBar) perfOverallBar.style.width = `${Math.min(100, Math.max(5, filteredAvg))}%`;
  }

  // Connect Date Filter Dropdown
  const dateFilter = document.getElementById('perf-date-filter');
  if (dateFilter) {
    dateFilter.addEventListener('change', (e) => {
      renderPerformanceOverview(e.target.value);
    });
  }

  // Initial chart render
  renderPerformanceOverview(dateFilter ? dateFilter.value : 'all');
}

function setupPasswordToggle(btnId, inputId) {
  const btn = document.getElementById(btnId);
  const input = document.getElementById(inputId);
  if (btn && input) {
    btn.addEventListener('click', () => {
      const isPwd = input.getAttribute('type') === 'password';
      input.setAttribute('type', isPwd ? 'text' : 'password');
    });
  }
}

function initAuthSystem() {
  updateAuthWidget();

  const loginBtn = document.getElementById('nav-login-btn');
  if (loginBtn) loginBtn.addEventListener('click', () => showAuthModal('login'));

  const closeBtn = document.getElementById('auth-modal-close');
  if (closeBtn) closeBtn.addEventListener('click', hideAuthModal);

  const profCloseBtn = document.getElementById('profile-modal-close');
  if (profCloseBtn) profCloseBtn.addEventListener('click', hideProfileModal);

  const tabLogin = document.getElementById('tab-login-btn');
  const tabRegister = document.getElementById('tab-register-btn');
  if (tabLogin) tabLogin.addEventListener('click', () => switchAuthTab('login'));
  if (tabRegister) tabRegister.addEventListener('click', () => switchAuthTab('register'));

  const toRegisterBtn = document.getElementById('btn-to-register');
  if (toRegisterBtn) toRegisterBtn.addEventListener('click', () => switchAuthTab('register'));

  const toLoginBtn = document.getElementById('btn-to-login');
  if (toLoginBtn) toLoginBtn.addEventListener('click', () => switchAuthTab('login'));

  const loginBackHome = document.getElementById('btn-login-back-home');
  if (loginBackHome) loginBackHome.addEventListener('click', hideAuthModal);

  const registerBackHome = document.getElementById('btn-register-back-home');
  if (registerBackHome) registerBackHome.addEventListener('click', hideAuthModal);

  setupPasswordToggle('toggle-login-pwd', 'login-password');
  setupPasswordToggle('toggle-reg-pwd', 'register-password');
  setupPasswordToggle('toggle-confirm-pwd', 'register-confirm-password');

  const loginForm = document.getElementById('login-form');
  if (loginForm) loginForm.addEventListener('submit', handleLoginSubmit);

  const registerForm = document.getElementById('register-form');
  if (registerForm) registerForm.addEventListener('submit', handleRegisterSubmit);

  const profForm = document.getElementById('profile-form');
  if (profForm) profForm.addEventListener('submit', handleProfileSubmit);

  const modalResumeInput = document.getElementById('modal-resume-file-input');
  if (modalResumeInput) {
    modalResumeInput.addEventListener('change', async (e) => {
      if (e.target.files && e.target.files.length > 0) {
        await handleProfileModalResumeUpload(e.target.files[0]);
      }
    });
  }

  validateAuthSession();
}

async function handleProfileModalResumeUpload(file) {
  if (!file) return;

  const validExts = ['.pdf', '.docx', '.txt'];
  const ext = '.' + file.name.split('.').pop().toLowerCase();
  if (!validExts.includes(ext)) {
    showToast(`Invalid file type (${ext}). Please upload a .pdf, .docx, or .txt resume.`, 'warning');
    return;
  }

  const idleBox = document.getElementById('modal-resume-idle');
  const loadingBox = document.getElementById('modal-resume-loading');
  const successBox = document.getElementById('modal-resume-success');
  const nameLabel = document.getElementById('modal-resume-name');

  if (idleBox) idleBox.classList.add('hidden');
  if (successBox) successBox.classList.add('hidden');
  if (loadingBox) loadingBox.classList.remove('hidden');

  try {
    const formData = new FormData();
    formData.append('file', file);

    const headers = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
    }

    const res = await fetch(`${API_BASE_URL}/profile/resume`, {
      method: 'POST',
      headers: headers,
      body: formData
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Resume upload failed');
    }

    const data = await res.json();
    currentUploadedResume = {
      filename: data.filename,
      parsed: data.parsed_resume
    };

    if (userProfile) {
      userProfile.resume_filename = data.filename;
      userProfile.parsed_resume = data.parsed_resume;
    }

    // Auto-fill profile fields
    const parsed = data.parsed_resume || {};
    if (parsed.candidate_name && document.getElementById('prof-name')) {
      document.getElementById('prof-name').value = parsed.candidate_name;
    }
    if (parsed.target_role && document.getElementById('prof-target-role')) {
      document.getElementById('prof-target-role').value = parsed.target_role;
    }
    if (parsed.skills_text && document.getElementById('prof-skills')) {
      document.getElementById('prof-skills').value = parsed.skills_text;
    } else if (parsed.skills && Array.isArray(parsed.skills) && document.getElementById('prof-skills')) {
      document.getElementById('prof-skills').value = parsed.skills.join(', ');
    }
    if (parsed.programming_languages && document.getElementById('prof-languages')) {
      document.getElementById('prof-languages').value = parsed.programming_languages;
    }
    if (parsed.projects_summary && document.getElementById('prof-projects')) {
      document.getElementById('prof-projects').value = parsed.projects_summary;
    }
    if (parsed.years_of_experience !== undefined && document.getElementById('prof-years-exp')) {
      document.getElementById('prof-years-exp').value = parsed.years_of_experience;
    }

    if (nameLabel) nameLabel.textContent = data.filename;
    if (successBox) successBox.classList.remove('hidden');
    showToast(`Resume "${data.filename}" analyzed! Skills and profile auto-filled.`, 'success');
  } catch (e) {
    console.error('Error uploading resume in modal:', e);
    showToast(`Resume parsing error: ${e.message}`, 'error');
    if (idleBox) idleBox.classList.remove('hidden');
  } finally {
    if (loadingBox) loadingBox.classList.add('hidden');
  }
}

async function validateAuthSession() {
  if (!authToken) return;

  const urlParams = new URLSearchParams(window.location.search);
  try {
    const res = await fetch(`${API_BASE_URL}/auth/me`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (res.ok) {
      currentUser = await res.json();
      localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(currentUser));
      updateAuthWidget();
      await loadUserProfile();
      const currentPath = window.location.pathname.replace(/\/$/, '') || '/';
      const requestedView = (currentPath !== '/' && CANONICAL_VIEW_MAP[currentPath])
        ? CANONICAL_VIEW_MAP[currentPath]
        : (urlParams.get('view') || (window.location.hash ? window.location.hash.replace('#', '') : null));

      if (requestedView && requestedView !== 'landing') {
        navigateToView(requestedView, false);
      } else if (window.location.hash === '#dashboard') {
        navigateToView('dashboard', false);
      }
    } else {
      clearAuthSession();
    }
  } catch (e) {
    console.warn('Backend offline, keeping cached auth session');
  }
}

async function loadUserProfile() {
  if (!authToken) return null;
  try {
    const res = await fetch(`${API_BASE_URL}/profile`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (res.ok) {
      userProfile = await res.json();
      populateProfileForm(userProfile);
      return userProfile;
    }
  } catch (e) {
    console.warn('Failed to load candidate profile:', e);
  }
  return null;
}

function populateProfileForm(prof) {
  if (!prof) return;
  if (document.getElementById('prof-name')) document.getElementById('prof-name').value = prof.name || (currentUser ? (currentUser.full_name || '') : '');
  if (document.getElementById('prof-target-role')) document.getElementById('prof-target-role').value = prof.target_role || 'Software Engineer';
  if (document.getElementById('prof-exp-type')) document.getElementById('prof-exp-type').value = prof.experience_type || '1-3 Years';
  if (document.getElementById('prof-years-exp')) document.getElementById('prof-years-exp').value = prof.years_of_experience !== undefined ? prof.years_of_experience : 1.5;
  if (document.getElementById('prof-difficulty')) document.getElementById('prof-difficulty').value = prof.interview_difficulty || 'Intermediate';
  if (document.getElementById('prof-skills')) document.getElementById('prof-skills').value = prof.skills || '';
  if (document.getElementById('prof-languages')) document.getElementById('prof-languages').value = prof.programming_languages || '';
  if (document.getElementById('prof-projects')) document.getElementById('prof-projects').value = prof.projects || '';
}

function showProfileModal() {
  if (!authToken) {
    showToast('Please log in to customize your candidate profile.', 'warning');
    showAuthModal('login');
    return;
  }
  const modal = document.getElementById('profile-modal');
  if (modal) {
    if (userProfile) populateProfileForm(userProfile);
    else loadUserProfile();
    modal.classList.remove('hidden');
  }
}

function hideProfileModal() {
  const modal = document.getElementById('profile-modal');
  if (modal) modal.classList.add('hidden');
}

async function handleProfileSubmit(e) {
  e.preventDefault();
  if (!authToken) return;

  const submitBtn = document.getElementById('prof-submit-btn');
  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span>Saving Profile...</span>';
  }

  const payload = {
    name: document.getElementById('prof-name').value.trim(),
    target_role: document.getElementById('prof-target-role').value,
    experience_type: document.getElementById('prof-exp-type').value,
    years_of_experience: parseFloat(document.getElementById('prof-years-exp').value) || 0.0,
    interview_difficulty: document.getElementById('prof-difficulty').value,
    skills: document.getElementById('prof-skills').value.trim(),
    programming_languages: document.getElementById('prof-languages')?.value.trim() || '',
    projects: document.getElementById('prof-projects')?.value.trim() || ''
  };

  try {
    const res = await fetch(`${API_BASE_URL}/profile`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });

    if (!res.ok) {
      throw new Error(`Failed to save profile (HTTP ${res.status})`);
    }

    userProfile = await res.json();
    hideProfileModal();
    showToast('Candidate profile saved successfully! Redirecting to Dashboard...', 'success');

    await fetchQuestionsFromBackend();
    navigateToView('dashboard');
  } catch (err) {
    showToast(err.message, 'error');
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<span>Continue to Dashboard →</span>';
    }
  }
}

function updateAuthWidget() {
  const mainNav = document.getElementById('main-nav');
  const authNav = document.getElementById('auth-nav');
  const unauthActions = document.getElementById('unauth-nav-actions');
  const authActions = document.getElementById('auth-user-actions');
  const userChip = document.getElementById('nav-user-chip');

  if (authToken && currentUser) {
    const rawName = currentUser.full_name || currentUser.name || (currentUser.email ? currentUser.email.split('@')[0] : 'Candidate');
    const firstName = rawName.split(' ')[0];
    if (mainNav) mainNav.classList.add('hidden');
    if (authNav) authNav.classList.remove('hidden');
    if (unauthActions) unauthActions.classList.add('hidden');
    if (authActions) authActions.classList.remove('hidden');

    const chipNameEl = document.getElementById('nav-user-chip-name');
    if (chipNameEl) {
      chipNameEl.textContent = `Hi, ${firstName}`;
    } else if (userChip) {
      userChip.textContent = `Hi, ${firstName}`;
    }

    // Update Dropdown Header Info
    const npmdName = document.getElementById('npmd-user-name');
    if (npmdName) npmdName.textContent = currentUser.full_name || rawName || 'Candidate';
    const npmdSub = document.getElementById('npmd-user-sub');
    if (npmdSub) {
      const edu = (userProfile && userProfile.education) ? userProfile.education : '';
      const col = (userProfile && userProfile.college) ? userProfile.college : '';
      if (edu && col) {
        npmdSub.textContent = `${edu} • ${col}`;
      } else if (edu || col) {
        npmdSub.textContent = edu || col;
      } else {
        npmdSub.textContent = (userProfile && userProfile.target_role) || 'Software Engineer';
      }
    }

    // Sync Avatars if present
    if (userProfile && userProfile.avatar_url) {
      const avatarMini = document.getElementById('nav-user-avatar-mini');
      if (avatarMini) avatarMini.src = userProfile.avatar_url;
      const npmdAvatar = document.getElementById('npmd-avatar-img');
      if (npmdAvatar) npmdAvatar.src = userProfile.avatar_url;
    }

    // Event listeners for authenticated navigation buttons
    const dashBtn = document.getElementById('nav-dash-btn');
    if (dashBtn) dashBtn.onclick = () => navigateToView('dashboard');

    const practiceBtn = document.getElementById('nav-practice-btn');
    if (practiceBtn) practiceBtn.onclick = () => openInterviewSetup();

    const profileBtn = document.getElementById('nav-profile-btn');
    if (profileBtn) profileBtn.onclick = () => navigateToView('profile');

    const analyticsBtn = document.getElementById('nav-analytics-btn');
    if (analyticsBtn) analyticsBtn.onclick = () => navigateToView('analytics');

    const logoutBtn = document.getElementById('nav-logout-btn');
    if (logoutBtn) logoutBtn.onclick = () => handleLogout();

    // Admin Navigation button and dropdown item
    const navAdminBtn = document.getElementById('nav-admin-btn');
    const npmdItemAdmin = document.getElementById('npmd-item-admin');
    if (currentUser && currentUser.is_admin) {
      if (navAdminBtn) {
        navAdminBtn.classList.remove('hidden');
        navAdminBtn.onclick = () => navigateToView('admin');
      }
      if (npmdItemAdmin) {
        npmdItemAdmin.classList.remove('hidden');
        npmdItemAdmin.onclick = () => { closeNavProfileDropdown(); navigateToView('admin'); };
      }
    } else {
      if (navAdminBtn) navAdminBtn.classList.add('hidden');
      if (npmdItemAdmin) npmdItemAdmin.classList.add('hidden');
    }

    // User chip dropdown trigger
    if (userChip) {
      userChip.onclick = (e) => {
        e.stopPropagation();
        const dropdownContainer = document.getElementById('nav-user-dropdown-container');
        const dropdownMenu = document.getElementById('nav-profile-menu-dropdown');
        if (dropdownMenu) {
          const isHidden = dropdownMenu.classList.contains('hidden');
          if (isHidden) {
            dropdownMenu.classList.remove('hidden');
            if (dropdownContainer) dropdownContainer.classList.add('open');
          } else {
            dropdownMenu.classList.add('hidden');
            if (dropdownContainer) dropdownContainer.classList.remove('open');
          }
        }
      };
    }

    // Dropdown items
    const npdItemProfile = document.getElementById('npmd-item-profile');
    if (npdItemProfile) npdItemProfile.onclick = () => { closeNavProfileDropdown(); navigateToView('profile'); };

    const npdItemAnalytics = document.getElementById('npmd-item-analytics');
    if (npdItemAnalytics) npdItemAnalytics.onclick = () => { closeNavProfileDropdown(); navigateToView('analytics'); };

    const npdItemDash = document.getElementById('npmd-item-dashboard');
    if (npdItemDash) npdItemDash.onclick = () => { closeNavProfileDropdown(); navigateToView('dashboard'); };

    const npdItemSetup = document.getElementById('npmd-item-setup');
    if (npdItemSetup) npdItemSetup.onclick = () => { closeNavProfileDropdown(); openInterviewSetup(); };

    const npdItemHistory = document.getElementById('npmd-item-history');
    if (npdItemHistory) npdItemHistory.onclick = () => { closeNavProfileDropdown(); navigateToView('history'); };

    const npdItemLogout = document.getElementById('npmd-item-logout');
    if (npdItemLogout) npdItemLogout.onclick = () => { closeNavProfileDropdown(); handleLogout(); };

    // Close dropdown on outside click
    document.addEventListener('click', (e) => {
      const dropdownContainer = document.getElementById('nav-user-dropdown-container');
      if (dropdownContainer && !dropdownContainer.contains(e.target)) {
        closeNavProfileDropdown();
      }
    });
  } else {
    if (mainNav) mainNav.classList.remove('hidden');
    if (authNav) authNav.classList.add('hidden');
    if (unauthActions) unauthActions.classList.remove('hidden');
    if (authActions) authActions.classList.add('hidden');

    const navAdminBtn = document.getElementById('nav-admin-btn');
    const npmdItemAdmin = document.getElementById('npmd-item-admin');
    if (navAdminBtn) navAdminBtn.classList.add('hidden');
    if (npmdItemAdmin) npmdItemAdmin.classList.add('hidden');
  }
}

function closeNavProfileDropdown() {
  const dropdownContainer = document.getElementById('nav-user-dropdown-container');
  const dropdownMenu = document.getElementById('nav-profile-menu-dropdown');
  if (dropdownMenu) dropdownMenu.classList.add('hidden');
  if (dropdownContainer) dropdownContainer.classList.remove('open');
}

function showAuthModal(tab = 'login') {
  if (authToken) {
    navigateToView('dashboard');
    return;
  }
  const modal = document.getElementById('auth-modal');
  if (!modal) return;
  modal.classList.remove('hidden');
  hideAuthError();
  switchAuthTab(tab);
}

function hideAuthModal() {
  const modal = document.getElementById('auth-modal');
  if (modal) modal.classList.add('hidden');
}

function switchAuthTab(tab) {
  const title = document.getElementById('auth-modal-title');
  const subtitle = document.getElementById('auth-modal-subtitle');
  const tabLogin = document.getElementById('tab-login-btn');
  const tabRegister = document.getElementById('tab-register-btn');
  const loginForm = document.getElementById('login-form');
  const registerForm = document.getElementById('register-form');

  hideAuthError();

  if (tab === 'register') {
    if (title) title.textContent = 'Create your account';
    if (subtitle) subtitle.textContent = 'Start practicing smarter interviews with AI-powered feedback.';
    tabLogin?.classList.remove('active');
    tabRegister?.classList.add('active');
    loginForm?.classList.add('hidden');
    registerForm?.classList.remove('hidden');
  } else {
    if (title) title.textContent = 'Welcome back';
    if (subtitle) subtitle.textContent = 'Continue your interview preparation.';
    tabLogin?.classList.add('active');
    tabRegister?.classList.remove('active');
    loginForm?.classList.remove('hidden');
    registerForm?.classList.add('hidden');
  }
}

function showAuthError(msg) {
  const alert = document.getElementById('auth-error-alert');
  const text = document.getElementById('auth-error-text');
  if (alert && text) {
    text.textContent = msg;
    alert.classList.remove('hidden');
  }
}

function hideAuthError() {
  const alert = document.getElementById('auth-error-alert');
  if (alert) alert.classList.add('hidden');
}

async function handleLoginSubmit(e) {
  e.preventDefault();
  hideAuthError();

  const email = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;
  const submitBtn = document.getElementById('login-submit-btn');

  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span>Logging in...</span>';
  }

  try {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || 'Email or password is incorrect.');
    }

    authToken = data.access_token;
    currentUser = data.user;
    localStorage.setItem(STORAGE_KEY_TOKEN, authToken);
    localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(currentUser));

    updateAuthWidget();
    hideAuthModal();
    showToast(`Welcome back, ${currentUser.full_name || currentUser.email}!`, 'success');

    const targetDestination = intendedViewAfterLogin || 'dashboard';
    intendedViewAfterLogin = 'dashboard';
    navigateToView(targetDestination);

    loadUserProfile();

    loadInterviewHistory();
    updateDashboardStats();
    fetchQuestionsFromBackend();
  } catch (err) {
    showAuthError(err.message);
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<span>Log In</span>';
    }
  }
}

async function handleRegisterSubmit(e) {
  e.preventDefault();
  hideAuthError();

  const fullName = document.getElementById('register-name').value.trim();
  const email = document.getElementById('register-email').value.trim();
  const password = document.getElementById('register-password').value;
  const confirmPassword = document.getElementById('register-confirm-password').value;
  const submitBtn = document.getElementById('register-submit-btn');

  if (password !== confirmPassword) {
    showAuthError('Passwords do not match. Please re-enter your password.');
    return;
  }

  if (password.length < 6) {
    showAuthError('Password must be at least 6 characters long.');
    return;
  }

  if (submitBtn) {
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span>Creating Account...</span>';
  }

  try {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, full_name: fullName })
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || 'Registration failed.');
    }

    authToken = data.access_token;
    currentUser = data.user;
    localStorage.setItem(STORAGE_KEY_TOKEN, authToken);
    localStorage.setItem(STORAGE_KEY_USER, JSON.stringify(currentUser));

    updateAuthWidget();
    hideAuthModal();
    showToast(`Account created successfully! Welcome, ${currentUser.full_name || currentUser.email}!`, 'success');

    const targetDestination = intendedViewAfterLogin || 'dashboard';
    intendedViewAfterLogin = 'dashboard';
    navigateToView(targetDestination);

    loadInterviewHistory();
    updateDashboardStats();
    fetchQuestionsFromBackend();
  } catch (err) {
    showAuthError(err.message);
  } finally {
    if (submitBtn) {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<span>Create Account</span>';
    }
  }
}

function handleLogout() {
  clearAuthSession();
  showToast('Logged out successfully.', 'info');
  goBackHome();
  loadInterviewHistory();
  updateDashboardStats();
  fetchQuestionsFromBackend();
}

function clearAuthSession() {
  authToken = null;
  currentUser = null;
  userProfile = null;
  currentUploadedResume = null;
  answers = [];
  questions = [];
  localStorage.removeItem(STORAGE_KEY_TOKEN);
  localStorage.removeItem(STORAGE_KEY_USER);
  displayParsedResumePreview(null, null);
  updateAuthWidget();
}

// ==========================================================================
// 10. UTILITIES & TOAST NOTIFICATIONS
// ==========================================================================

function copyTranscriptToClipboard() {
  const text = document.getElementById('transcript-text').textContent.replace(/^"|"$/g, '');
  navigator.clipboard.writeText(text).then(() => {
    showToast('Transcript copied to clipboard!', 'success');
  }).catch(() => {
    showToast('Failed to copy transcript', 'error');
  });
}

function showErrorState(msg) {
  document.getElementById('error-message-text').textContent = msg;
  switchUIState(UI_STATES.ERROR);
}

function showToast(message, type = 'info') {
  const landingView = document.getElementById('view-landing');
  if (landingView && landingView.classList.contains('active') && message.includes('Personalized interview questions')) {
    return;
  }
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;

  let icon = 'ℹ';
  if (type === 'success') icon = '✓';
  if (type === 'error') icon = '✕';

  toast.innerHTML = `
    <span>${icon}</span>
    <span>${message}</span>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(40px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// ==========================================================================
// 10. INTERVIEW SETUP & DEVICE CHECK WORKSPACE CONTROLS
// ==========================================================================

const FIXED_INTERVIEW_MODE = 'AUDIO';

function normalizeInterviewMode(_modeVal) {
  return FIXED_INTERVIEW_MODE;
}

let currentInterviewConfig = {
  target_role: '',
  experience_level: 'Mid Level',
  interview_type: 'Technical Interview',
  difficulty: 'Medium',
  question_count: 5,
  mode: FIXED_INTERVIEW_MODE
};

function openInterviewSetup() {
  if (!authToken) {
    showToast('Please log in to set up your interview.', 'info');
    showAuthModal('login');
    return;
  }
  navigateToView('interview-setup');
}

async function loadSetupQuestionBankStats() {
  try {
    const res = await fetch(`${API_BASE_URL}/questions/stats`);
    if (!res.ok) return;
    const data = await res.json();
    const byType = data.by_type || {};
    const tEl = document.getElementById('type-count-technical');
    const bEl = document.getElementById('type-count-behavioral');
    const mEl = document.getElementById('type-count-mixed');
    if (tEl && byType.technical !== undefined) tEl.textContent = `${Number(byType.technical).toLocaleString()} questions`;
    if (bEl && byType.behavioral !== undefined) bEl.textContent = `${Number(byType.behavioral).toLocaleString()} questions`;
    if (mEl && byType.mixed !== undefined) mEl.textContent = `${Number(byType.mixed).toLocaleString()} questions`;

    const byRole = data.by_role || {};
    document.querySelectorAll('.setup-role-quick-chips .role-chip').forEach(chip => {
      const rName = chip.dataset.role;
      if (rName && byRole[rName] !== undefined) {
        chip.title = `${rName}: ${byRole[rName]} active technical questions`;
      }
    });
  } catch (e) {
    console.warn('Could not load question bank stats:', e);
  }
}

function initInterviewSetupPage() {
  initResumeUploadInSetup();
  loadSetupQuestionBankStats();

  // Preselect candidate role ONLY when a resume is actually attached
  const hasResume = Boolean(
    (currentUploadedResume && currentUploadedResume.parsed) ||
    (userProfile && userProfile.resume_filename && userProfile.parsed_resume)
  );
  const activeParsed = (currentUploadedResume && currentUploadedResume.parsed)
    || (hasResume && userProfile ? userProfile.parsed_resume : null);
  if (hasResume && activeParsed) {
    const inferred = inferRoleFromResume(activeParsed);
    setSetupRoleValue(inferred || '');
  } else {
    setSetupRoleValue('');
  }

  // Bind Exp Grid
  bindSetupGrid('setup-exp-grid', 'experience_level');
  // Bind Type Grid
  bindSetupGrid('setup-type-grid', 'interview_type');
  // Bind Difficulty Grid
  bindSetupGrid('setup-diff-grid', 'difficulty');
  // Bind Question Count Grid
  bindSetupGrid('setup-qcount-grid', 'question_count', true);

  // Back to Dashboard
  const backDashBtn = document.getElementById('btn-setup-back-dash');
  if (backDashBtn) backDashBtn.onclick = () => navigateToView('dashboard');

  // Continue to Device Check
  const continueDeviceBtn = document.getElementById('btn-continue-device-check');
  if (continueDeviceBtn) continueDeviceBtn.onclick = () => handleProceedToDeviceCheck();

  const stickyContinueBtn = document.getElementById('btn-sticky-continue-device-check');
  if (stickyContinueBtn && stickyContinueBtn !== continueDeviceBtn) {
    stickyContinueBtn.onclick = () => handleProceedToDeviceCheck();
  }

  // Role Selection Chips 1-Click Wiring
  const roleChips = document.querySelectorAll('.setup-role-quick-chips .role-chip');
  roleChips.forEach(chip => {
    chip.onclick = () => {
      setSetupRoleValue(chip.dataset.role);
      saveInterviewConfigLocally();
      updateSetupSummary();
    };
  });

  // Mobile Summary Trigger & Bottom Sheet Wiring
  const smsbTrigger = document.getElementById('smsb-summary-trigger');
  if (smsbTrigger) {
    smsbTrigger.onclick = () => openSummaryBottomSheet();
  }

  const sbsCloseBtn = document.getElementById('sbs-close-btn');
  if (sbsCloseBtn) {
    sbsCloseBtn.onclick = () => closeSummaryBottomSheet();
  }

  const sbsOverlay = document.getElementById('summary-bottom-sheet-overlay');
  if (sbsOverlay) {
    sbsOverlay.onclick = (e) => {
      if (e.target === sbsOverlay) closeSummaryBottomSheet();
    };
  }

  const sbsContinueBtn = document.getElementById('btn-sbs-continue-device-check');
  if (sbsContinueBtn) {
    sbsContinueBtn.onclick = () => {
      closeSummaryBottomSheet();
      handleProceedToDeviceCheck();
    };
  }

  // Mobile Summary Accordion Toggle
  const sscMobileToggleBtn = document.getElementById('ssc-mobile-toggle-btn');
  const summaryCard = document.getElementById('summary-sticky-card');
  if (sscMobileToggleBtn && summaryCard && !sscMobileToggleBtn._boundToggle) {
    sscMobileToggleBtn._boundToggle = true;
    if (window.innerWidth <= 900) {
      summaryCard.classList.add('collapsed');
      sscMobileToggleBtn.setAttribute('aria-expanded', 'false');
    }
    sscMobileToggleBtn.onclick = () => {
      if (window.innerWidth <= 900) {
        const isCollapsed = summaryCard.classList.toggle('collapsed');
        sscMobileToggleBtn.setAttribute('aria-expanded', !isCollapsed);
      }
    };
  }

  // Device Check Back Setup
  const deviceBackBtn = document.getElementById('btn-device-back-setup');
  if (deviceBackBtn) deviceBackBtn.onclick = () => navigateToView('interview-setup');

  // Start Final Practice Interview
  const startFinalBtn = document.getElementById('btn-start-interview-final');
  if (startFinalBtn) startFinalBtn.onclick = () => startActualPracticeInterview();

  updateSetupSummary();
}

function initResumeUploadInSetup() {
  const dropzone = document.getElementById('setup-resume-dropzone');
  const fileInput = document.getElementById('setup-resume-file-input');
  const reuploadBtn = document.getElementById('btn-reupload-resume');

  // Load user profile resume if present, otherwise clean empty state
  if (!currentUploadedResume) {
    if (userProfile && userProfile.resume_filename && userProfile.parsed_resume) {
      currentUploadedResume = {
        filename: userProfile.resume_filename,
        parsed: userProfile.parsed_resume
      };
    } else {
      currentUploadedResume = null;
    }
  }

  if (currentUploadedResume) {
    displayParsedResumePreview(currentUploadedResume.filename, currentUploadedResume.parsed);
  } else {
    displayParsedResumePreview(null, null);
  }

  if (dropzone && fileInput && !dropzone._boundEvents) {
    dropzone._boundEvents = true;

    dropzone.addEventListener('click', (e) => {
      if (e.target.closest('#setup-resume-preview') || e.target.closest('#btn-reupload-resume')) return;
      fileInput.click();
    });

    ['dragenter', 'dragover'].forEach(evt => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach(evt => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
      });
    });

    dropzone.addEventListener('drop', (e) => {
      const dt = e.dataTransfer;
      if (dt && dt.files && dt.files.length > 0) {
        handleResumeFileSelected(dt.files[0]);
      }
    });

    fileInput.addEventListener('change', (e) => {
      if (e.target.files && e.target.files.length > 0) {
        handleResumeFileSelected(e.target.files[0]);
      }
    });
  }

  if (reuploadBtn && !reuploadBtn._boundEvents) {
    reuploadBtn._boundEvents = true;
    reuploadBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      if (fileInput) {
        fileInput.value = '';
        fileInput.click();
      }
    });
  }
}

async function handleResumeFileSelected(file) {
  if (!file) return;

  const validExts = ['.pdf', '.docx', '.txt'];
  const ext = '.' + file.name.split('.').pop().toLowerCase();
  if (!validExts.includes(ext)) {
    showToast(`Invalid file type (${ext}). Please upload a .pdf, .docx, or .txt resume.`, 'warning');
    return;
  }

  if (file.size > 10 * 1024 * 1024) {
    showToast('Resume file is too large. Maximum file size is 10MB.', 'warning');
    return;
  }

  const idleContent = document.getElementById('dropzone-idle-content');
  const loadingContent = document.getElementById('dropzone-loading-content');
  const statusBadge = document.getElementById('resume-status-badge');

  if (idleContent) idleContent.classList.add('hidden');
  if (loadingContent) loadingContent.classList.remove('hidden');
  if (statusBadge) {
    statusBadge.textContent = 'Parsing Resume...';
    statusBadge.className = 'badge badge-warning-subtle';
  }

  try {
    const formData = new FormData();
    formData.append('file', file);

    const headers = {};
    if (authToken) {
      headers['Authorization'] = `Bearer ${authToken}`;
    }

    const response = await fetch(`${API_BASE_URL}/profile/resume`, {
      method: 'POST',
      headers: headers,
      body: formData
    });

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.detail || `Upload failed with status ${response.status}`);
    }

    const resData = await response.json();
    currentUploadedResume = {
      filename: resData.filename,
      parsed: resData.parsed_resume
    };

    if (userProfile) {
      userProfile.resume_filename = resData.filename;
      userProfile.parsed_resume = resData.parsed_resume;
    }

    displayParsedResumePreview(resData.filename, resData.parsed_resume);
    const detectedRole = inferRoleFromResume(resData.parsed_resume);
    if (detectedRole) {
      setSetupRoleValue(detectedRole);
    }
    updateSetupSummary();

    const skillCount = (resData.parsed_resume?.skills || []).length;
    const projCount = (resData.parsed_resume?.projects || []).length;
    showToast(`Resume "${resData.filename}" parsed: ${skillCount} skills & ${projCount} projects detected!`, 'success');
  } catch (err) {
    console.error('Failed to parse resume:', err);
    showToast(`Resume upload error: ${err.message || 'Could not parse document'}`, 'error');
    if (idleContent) idleContent.classList.remove('hidden');
    if (loadingContent) loadingContent.classList.add('hidden');
    if (statusBadge) {
      statusBadge.textContent = 'Upload Failed';
      statusBadge.className = 'badge badge-error';
    }
  } finally {
    if (loadingContent) loadingContent.classList.add('hidden');
  }
}

function formatSkillChipName(s) {
  if (!s) return '';
  const raw = String(s).trim();
  const upper = raw.toUpperCase();
  const known = {
    'OOP': 'OOP',
    'SQL': 'SQL',
    'CSS': 'CSS',
    'CSS3': 'CSS3',
    'HTML': 'HTML',
    'HTML5': 'HTML5',
    'API': 'API',
    'REST': 'REST',
    'CRUD': 'CRUD',
    'AWS': 'AWS',
    'GCP': 'GCP',
    'CI/CD': 'CI/CD',
    'PHP': 'PHP',
    'AI': 'AI',
    'ML': 'ML',
    'UI': 'UI',
    'UX': 'UX',
    'SEO': 'SEO',
    'VS CODE': 'VS Code',
    'VSCODE': 'VS Code',
    'GIT': 'Git',
    'GITHUB': 'GitHub',
    'MYSQL': 'MySQL',
    'POSTGRESQL': 'PostgreSQL',
    'MONGODB': 'MongoDB',
    'JAVASCRIPT': 'JavaScript',
    'TYPESCRIPT': 'TypeScript',
    'NODE.JS': 'Node.js',
    'NODEJS': 'Node.js',
    'REACT': 'React',
    'DJANGO': 'Django',
    'LARAVEL': 'Laravel',
    'BOOTSTRAP': 'Bootstrap',
    'ORACLE': 'Oracle',
    'DOCKER': 'Docker',
    'KUBERNETES': 'Kubernetes'
  };
  if (known[upper]) return known[upper];
  return raw.charAt(0).toUpperCase() + raw.slice(1).toLowerCase();
}

function cleanProjectTitle(name) {
  if (!name) return '';
  let str = String(name).trim();
  // Fix single capital letter kerning artifact from PDF extraction (e.g. "F rameworks" -> "Frameworks", "W eb" -> "Web", "T ools" -> "Tools")
  str = str.replace(/\b([A-Za-z])\s+([a-z]{2,})/g, '$1$2');
  return str;
}

function displayParsedResumePreview(filename, parsed) {
  const dropzone = document.getElementById('setup-resume-dropzone');
  const preview = document.getElementById('setup-resume-preview');
  const filenameEl = document.getElementById('prp-filename');
  const metaStatsEl = document.getElementById('prp-meta-stats');
  const chipsContainer = document.getElementById('prp-skills-chips');
  const statusBadge = document.getElementById('resume-status-badge');
  const sumResumeEl = document.getElementById('sum-resume');

  if (!filename && !parsed) {
    if (dropzone) dropzone.classList.remove('hidden');
    if (preview) preview.classList.add('hidden');
    if (filenameEl) filenameEl.textContent = 'No resume uploaded yet';
    if (metaStatsEl) metaStatsEl.textContent = 'Questions are selected from our question bank based on your role, level and skills.';
    if (statusBadge) {
      statusBadge.innerHTML = 'STANDARD';
      statusBadge.className = 'badge-standard';
    }
    if (sumResumeEl) {
      sumResumeEl.textContent = 'Standard Profile';
    }
    if (chipsContainer) chipsContainer.innerHTML = '';
    return;
  }

  if (dropzone) dropzone.classList.add('hidden');
  if (preview) preview.classList.remove('hidden');

  if (filenameEl) filenameEl.textContent = filename || 'Candidate_Resume.pdf';

  const rawSkills = (parsed && parsed.skills) ? parsed.skills : [];
  // Client-side guard to merge HTML/HTML5, CSS/CSS3 duplicates cleanly if cached
  const seenSkills = new Set();
  const skills = [];
  rawSkills.forEach(s => {
    let clean = String(s || '').trim();
    if (/^html5$/i.test(clean)) clean = 'HTML';
    if (/^css3$/i.test(clean)) clean = 'CSS';
    if (/^asp\.?net(\s+core)?$/i.test(clean)) clean = 'ASP.NET';
    if (clean && !seenSkills.has(clean.toLowerCase())) {
      seenSkills.add(clean.toLowerCase());
      skills.push(clean);
    }
  });
  const expList = (parsed && parsed.experiences) ? parsed.experiences : [];

  if (metaStatsEl) {
    const rolesCount = expList.length > 0 ? expList.length : 1;
    const sWord = skills.length === 1 ? 'skill' : 'skills';
    const rWord = rolesCount === 1 ? 'role' : 'roles';
    metaStatsEl.textContent = `${skills.length} unique ${sWord} normalized · ${rolesCount} ${rWord} detected`;
  }

  if (chipsContainer) {
    chipsContainer.innerHTML = '';
    skills.forEach(skill => {
      const chip = document.createElement('span');
      chip.className = 'skill-tag-chip';
      chip.textContent = formatSkillChipName(skill);
      chipsContainer.appendChild(chip);
    });
  }

  if (statusBadge) {
    statusBadge.innerHTML = '<span class="b-check">✓</span> Resume Loaded';
    statusBadge.className = 'badge-ai-personalized';
  }

  if (sumResumeEl) {
    const displayName = filename || 'Candidate_Resume.pdf';
    sumResumeEl.textContent = displayName.length > 18 ? displayName.slice(0, 16) + '...' : displayName;
    sumResumeEl.setAttribute('title', displayName);
  }

  // Bind skills accordion toggle if present
  const accordionBtn = document.getElementById('btn-toggle-skills-accordion');
  const accordionBody = document.getElementById('res-skills-accordion-body');
  if (accordionBtn && accordionBody && !accordionBtn._boundToggle) {
    accordionBtn._boundToggle = true;
    accordionBtn.onclick = () => {
      const isOpen = accordionBody.classList.toggle('open');
      accordionBtn.classList.toggle('active', isOpen);
      accordionBtn.setAttribute('aria-expanded', isOpen);
    };
  }

  // Populate interactive skill editor
  const skillsEditorInput = document.getElementById('prp-skills-editor');
  const updateSkillsBtn = document.getElementById('btn-update-parsed-skills');
  if (skillsEditorInput) {
    skillsEditorInput.value = skills.join(', ');
  }
  if (updateSkillsBtn && !updateSkillsBtn._bound) {
    updateSkillsBtn._bound = true;
    updateSkillsBtn.onclick = () => {
      const val = skillsEditorInput ? skillsEditorInput.value : '';
      const updated = val.split(',').map(s => s.trim()).filter(Boolean);
      if (updated.length > 0) {
        if (!currentUploadedResume) currentUploadedResume = { filename: filename || 'Custom_Profile.pdf', parsed: {} };
        if (!currentUploadedResume.parsed) currentUploadedResume.parsed = {};
        currentUploadedResume.parsed.skills = updated;
        displayParsedResumePreview(filename, currentUploadedResume.parsed);
        showToast(`Skills updated (${updated.length} technical skills active for question generation).`, 'success');
      }
    };
  }
}

function bindSetupGrid(containerId, configKey, isNumeric = false) {
  const container = document.getElementById(containerId);
  if (!container) return;

  const cards = Array.from(container.querySelectorAll('.opt-card, .type-card'));
  const currentVal = currentInterviewConfig[configKey];
  if (currentVal !== undefined && currentVal !== null && currentVal !== '') {
    const hasMatch = cards.some(c => {
      const v = isNumeric ? parseInt(c.getAttribute('data-val'), 10) : c.getAttribute('data-val');
      return v === currentVal;
    });
    if (hasMatch) {
      cards.forEach(c => {
        const v = isNumeric ? parseInt(c.getAttribute('data-val'), 10) : c.getAttribute('data-val');
        c.classList.toggle('active', v === currentVal);
      });
    }
  }

  cards.forEach((card, idx) => {
    card.setAttribute('role', 'radio');
    const isAct = card.classList.contains('active');
    card.setAttribute('aria-checked', isAct ? 'true' : 'false');
    card.setAttribute('tabindex', isAct ? '0' : '-1');

    const selectCard = () => {
      cards.forEach(c => {
        c.classList.remove('active');
        c.setAttribute('aria-checked', 'false');
        c.setAttribute('tabindex', '-1');
      });
      card.classList.add('active');
      card.setAttribute('aria-checked', 'true');
      card.setAttribute('tabindex', '0');
      const val = card.getAttribute('data-val');
      currentInterviewConfig[configKey] = isNumeric ? parseInt(val, 10) : val;
      saveInterviewConfigLocally();
      updateSetupSummary();
    };

    card.onclick = selectCard;

    card.onkeydown = (e) => {
      let targetCard = null;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
        e.preventDefault();
        targetCard = cards[(idx + 1) % cards.length];
      } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        e.preventDefault();
        targetCard = cards[(idx - 1 + cards.length) % cards.length];
      } else if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault();
        selectCard();
      }
      if (targetCard) {
        targetCard.click();
        targetCard.focus();
      }
    };
  });
}

function validateInterviewSetup() {
  if (!currentInterviewConfig.target_role) {
    showToast('Please select your target job role.', 'warning');
    return false;
  }
  if (!currentInterviewConfig.experience_level) {
    showToast('Please select your experience level.', 'warning');
    return false;
  }
  if (!currentInterviewConfig.interview_type) {
    showToast('Please select an interview type.', 'warning');
    return false;
  }
  if (!currentInterviewConfig.difficulty) {
    showToast('Please select a difficulty level.', 'warning');
    return false;
  }
  if (!currentInterviewConfig.question_count) {
    showToast('Please select the number of questions.', 'warning');
    return false;
  }
  if (!currentInterviewConfig.mode) {
    showToast('Please select an interview mode.', 'warning');
    return false;
  }
  return true;
}

function handleProceedToDeviceCheck() {
  if (!validateInterviewSetup()) return;
  saveInterviewConfigLocally();
  navigateToView('device-check');
  showToast('Configuration ready. Proceeding to Device Check.', 'info');
}

let _lastSummaryValues = {};

function triggerRowFlash(elId, newVal) {
  const el = document.getElementById(elId);
  if (!el) return;
  const oldVal = _lastSummaryValues[elId];
  if (oldVal !== undefined && oldVal !== newVal) {
    const row = el.closest('.ssc-row');
    if (row) {
      row.classList.remove('row-flash-change');
      void row.offsetWidth; // Force DOM reflow for retriggering animation
      row.classList.add('row-flash-change');
    }
  }
  _lastSummaryValues[elId] = newVal;
  el.textContent = newVal;
  el.setAttribute('title', newVal);
}

function openSummaryBottomSheet() {
  const overlay = document.getElementById('summary-bottom-sheet-overlay');
  const sheet = document.getElementById('summary-bottom-sheet');
  const trigger = document.getElementById('smsb-summary-trigger');
  const sbsBody = document.getElementById('sbs-body');
  const rowsSource = document.querySelector('.summary-sticky-card .ssc-rows');

  if (sbsBody && rowsSource) {
    sbsBody.innerHTML = rowsSource.innerHTML;
  }

  if (overlay && sheet) {
    overlay.classList.add('open');
    sheet.classList.add('open');
    overlay.setAttribute('aria-hidden', 'false');
    if (trigger) trigger.setAttribute('aria-expanded', 'true');
    document.body.style.overflow = 'hidden';

    const closeBtn = document.getElementById('sbs-close-btn');
    if (closeBtn) setTimeout(() => closeBtn.focus(), 60);

    document.addEventListener('keydown', handleBottomSheetKeydown);
  }
}

function closeSummaryBottomSheet() {
  const overlay = document.getElementById('summary-bottom-sheet-overlay');
  const sheet = document.getElementById('summary-bottom-sheet');
  const trigger = document.getElementById('smsb-summary-trigger');

  if (overlay && sheet) {
    overlay.classList.remove('open');
    sheet.classList.remove('open');
    overlay.setAttribute('aria-hidden', 'true');
    if (trigger) {
      trigger.setAttribute('aria-expanded', 'false');
      trigger.focus();
    }
    document.body.style.overflow = '';
    document.removeEventListener('keydown', handleBottomSheetKeydown);
  }
}

function handleBottomSheetKeydown(e) {
  if (e.key === 'Escape') {
    closeSummaryBottomSheet();
    return;
  }
  if (e.key === 'Tab') {
    const sheet = document.getElementById('summary-bottom-sheet');
    if (!sheet) return;
    const focusables = sheet.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    if (!focusables.length) return;
    const first = focusables[0];
    const last = focusables[focusables.length - 1];
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault();
      first.focus();
    }
  }
}

function updateSetupSummary() {
  // Synchronize active state of quick role pills
  const allRoleChips = document.querySelectorAll('.setup-role-quick-chips .role-chip');
  allRoleChips.forEach(c => {
    c.classList.toggle('active', c.dataset.role === currentInterviewConfig.target_role);
  });

  // Update rows with change flash and full title attribute
  const fullRole = currentInterviewConfig.target_role || 'Not selected';
  const shortRoleMap = {
    'Frontend Developer': 'Frontend Dev',
    'Backend Developer': 'Backend Dev',
    'Full Stack Developer': 'Full Stack',
    'Software Engineer': 'SWE',
    'Data Scientist': 'Data Sci',
    'DevOps Engineer': 'DevOps'
  };
  const shortRole = shortRoleMap[fullRole] || (fullRole.length > 18 ? fullRole.slice(0, 16) + '...' : fullRole);
  triggerRowFlash('sum-role', shortRole);
  const sumRoleEl = document.getElementById('sum-role');
  if (sumRoleEl) sumRoleEl.setAttribute('title', fullRole);

  const smtRole = document.getElementById('smt-role');
  const smtExp = document.getElementById('smt-exp');
  const smtType = document.getElementById('smt-type');
  const smtCount = document.getElementById('smt-count');
  if (smtRole) {
    smtRole.textContent = shortRole;
    smtRole.setAttribute('title', fullRole);
  }
  if (smtExp) smtExp.textContent = (currentInterviewConfig.experience_level || 'Mid Level').replace(' Level', '');
  if (smtType) smtType.textContent = (currentInterviewConfig.interview_type || 'Technical Interview').replace(' Interview', '');
  if (smtCount) smtCount.textContent = `${currentInterviewConfig.question_count || 5} Qs`;

  triggerRowFlash('sum-exp', currentInterviewConfig.experience_level || 'Not selected');
  triggerRowFlash('sum-type', currentInterviewConfig.interview_type || 'Not selected');
  triggerRowFlash('sum-diff', currentInterviewConfig.difficulty || 'Not selected');
  const qCount = currentInterviewConfig.question_count || 5;
  triggerRowFlash('sum-count', `${qCount} Questions (~${qCount * 3} mins)`);
  triggerRowFlash('sum-mode', 'AUDIO');

  const sumResumeEl = document.getElementById('sum-resume');
  if (sumResumeEl) {
    const resName = currentUploadedResume?.filename || userProfile?.resume_filename || 'Standard Profile';
    const displayVal = resName.length > 18 ? resName.slice(0, 16) + '...' : resName;
    const oldVal = _lastSummaryValues['sum-resume'];
    if (oldVal !== undefined && oldVal !== resName) {
      const row = sumResumeEl.closest('.ssc-row');
      if (row) {
        row.classList.remove('row-flash-change');
        void row.offsetWidth;
        row.classList.add('row-flash-change');
      }
    }
    _lastSummaryValues['sum-resume'] = resName;
    sumResumeEl.textContent = displayVal;
    sumResumeEl.setAttribute('title', resName);
  }

  // Update Persistent Bottom Action Bar Chips (Legacy Support)
  const ssbRole = document.getElementById('ssb-chip-role');
  const ssbExp = document.getElementById('ssb-chip-exp');
  const ssbType = document.getElementById('ssb-chip-type');
  const ssbDiff = document.getElementById('ssb-chip-diff');
  const ssbCount = document.getElementById('ssb-chip-count');
  if (ssbRole) ssbRole.textContent = currentInterviewConfig.target_role || 'Role';
  if (ssbExp) ssbExp.textContent = currentInterviewConfig.experience_level || 'Level';
  if (ssbType) ssbType.textContent = (currentInterviewConfig.interview_type || 'Mixed').replace(' Interview', '');
  if (ssbDiff) ssbDiff.textContent = currentInterviewConfig.difficulty || 'Medium';
  if (ssbCount) ssbCount.textContent = `${currentInterviewConfig.question_count || 5} Questions`;

  // Update Mobile Sticky Bar Line Summary
  const smsbLineSummary = document.getElementById('smsb-line-summary');
  if (smsbLineSummary) {
    const r = currentInterviewConfig.target_role || 'Role';
    const e = currentInterviewConfig.experience_level || 'Mid';
    const t = (currentInterviewConfig.interview_type || 'Mixed').replace(' Interview', '');
    const q = `${currentInterviewConfig.question_count || 5} Questions`;
    smsbLineSummary.textContent = `${r} · ${e} · ${t} · ${q}`;
  }

  // Validate missing fields in priority order
  let missingMsg = '';
  if (!currentInterviewConfig.target_role) missingMsg = 'Select a role to continue';
  else if (!currentInterviewConfig.experience_level) missingMsg = 'Select experience level';
  else if (!currentInterviewConfig.interview_type) missingMsg = 'Select interview type';
  else if (!currentInterviewConfig.difficulty) missingMsg = 'Select difficulty';
  else if (!currentInterviewConfig.question_count) missingMsg = 'Select question count';
  else if (!currentInterviewConfig.mode) missingMsg = 'Select interview mode';

  const isValid = !missingMsg;

  const stickyBtn = document.getElementById('btn-sticky-continue-device-check');
  const cardBtn = document.getElementById('btn-continue-device-check');
  const sbsBtn = document.getElementById('btn-sbs-continue-device-check');
  const statusBadge = document.getElementById('summary-status-badge');
  const allStatusTexts = document.querySelectorAll('#ssb-status-text, .smsb-status-text');

  if (isValid) {
    if (statusBadge) {
      statusBadge.classList.remove('invalid');
      statusBadge.classList.add('ready');
    }
    allStatusTexts.forEach(el => el.textContent = 'Configuration ready');
    if (stickyBtn) stickyBtn.disabled = false;
    if (cardBtn) cardBtn.disabled = false;
    if (sbsBtn) sbsBtn.disabled = false;
  } else {
    if (statusBadge) {
      statusBadge.classList.remove('ready');
      statusBadge.classList.add('invalid');
    }
    allStatusTexts.forEach(el => el.textContent = missingMsg);
    if (stickyBtn) stickyBtn.disabled = true;
    if (cardBtn) cardBtn.disabled = true;
    if (sbsBtn) sbsBtn.disabled = true;
  }

  // If bottom sheet is currently open, keep rows synchronized
  const sbs = document.getElementById('summary-bottom-sheet');
  if (sbs && sbs.classList.contains('open')) {
    const rowsSource = document.querySelector('.summary-sticky-card .ssc-rows');
    const sbsBody = document.getElementById('sbs-body');
    if (rowsSource && sbsBody) sbsBody.innerHTML = rowsSource.innerHTML;
  }
}

function saveInterviewConfigLocally() {
  localStorage.setItem('AI_INTERVIEW_CONFIG', JSON.stringify(currentInterviewConfig));
}

function loadInterviewConfigLocally() {
  try {
    const saved = localStorage.getItem('AI_INTERVIEW_CONFIG');
    if (saved) {
      const parsed = JSON.parse(saved);
      if (parsed && typeof parsed === 'object') {
        currentInterviewConfig = { ...currentInterviewConfig, ...parsed };
        currentInterviewConfig.mode = normalizeInterviewMode(currentInterviewConfig.mode);
      }
    }
  } catch (e) {
    console.warn('Failed to load saved interview config:', e);
  }
}

// Initial hydration from local storage
loadInterviewConfigLocally();

function startActualPracticeInterview() {
  saveInterviewConfigLocally();
  showToast(`Starting ${currentInterviewConfig.target_role} (${currentInterviewConfig.interview_type})...`, 'success');

  // Transition to practice workspace
  navigateToView('practice');
  startInterview();
}

// ==========================================================================
// 11. CAMERA & MICROPHONE DEVICE CHECK STREAM ENGINE
// ==========================================================================

let deviceCheckStream = null;
let deviceCheckAudioContext = null;
let deviceCheckAnalyser = null;
let deviceCheckAnimFrame = null;
let faceGuideFadeTimer = null;

let isCameraReady = false;
let isMicReady = false;
let smoothedAudioLevel = 0;
let micPeakSegment = 0;
let micPeakTimer = null;

function initDeviceCheckPage() {
  // Ensure config from Setup / LocalStorage is fully synchronized
  loadInterviewConfigLocally();

  // Update Live Selected Config Summary with titles for truncation
  const setVal = (id, val) => {
    const el = document.getElementById(id);
    if (el) {
      el.textContent = val;
      el.setAttribute('title', val);
    }
  };
  setVal('dc-sum-role', currentInterviewConfig.target_role || 'Not selected');
  setVal('dc-sum-exp', currentInterviewConfig.experience_level || 'Mid Level');
  setVal('dc-sum-type', currentInterviewConfig.interview_type || 'Technical Interview');
  setVal('dc-sum-diff', currentInterviewConfig.difficulty || 'Medium');
  setVal('dc-sum-count', `${currentInterviewConfig.question_count || 5} Questions`);
  setVal('dc-sum-mode', normalizeInterviewMode(currentInterviewConfig.mode));

  const updateDeviceCheckCamToggleUI = () => {
    const dcToggleBtn = document.getElementById('btn-dc-toggle-cam');
    if (!dcToggleBtn) return;
    dcToggleBtn.textContent = userCameraDisabled ? 'Turn Camera On' : 'Turn Camera Off';
    dcToggleBtn.setAttribute('aria-pressed', (!userCameraDisabled).toString());
  };
  updateDeviceCheckCamToggleUI();

  const dcToggleCamBtn = document.getElementById('btn-dc-toggle-cam');
  if (dcToggleCamBtn) {
    dcToggleCamBtn.onclick = () => {
      userCameraDisabled = !userCameraDisabled;
      isCamOff = userCameraDisabled;
      updateDeviceCheckCamToggleUI();
      requestDeviceStreams();
    };
  }

  // Bind Navigation Buttons (Back to Setup or Dashboard & Breadcrumbs)
  const backSetupBtn = document.getElementById('btn-device-back-setup');
  if (backSetupBtn) {
    backSetupBtn.onclick = () => {
      stopDeviceCheckStreams(true);
      navigateToView('interview-setup');
    };
  }

  const breadcrumbDash = document.getElementById('breadcrumb-link-dash');
  if (breadcrumbDash) {
    breadcrumbDash.onclick = () => {
      stopDeviceCheckStreams(true);
      navigateToView('dashboard');
    };
  }

  const breadcrumbSetup = document.getElementById('breadcrumb-link-setup');
  if (breadcrumbSetup) {
    breadcrumbSetup.onclick = () => {
      stopDeviceCheckStreams(true);
      navigateToView('interview-setup');
    };
  }

  const editSetupBtn = document.getElementById('btn-dc-edit-setup');
  if (editSetupBtn) {
    editSetupBtn.onclick = () => {
      stopDeviceCheckStreams(true);
      navigateToView('interview-setup');
    };
  }

  const recheckBtn = document.getElementById('btn-recheck-devices');
  if (recheckBtn) {
    recheckBtn.onclick = () => requestDeviceStreams();
  }

  const reqCamBtn = document.getElementById('btn-request-cam-perm');
  if (reqCamBtn) {
    reqCamBtn.onclick = () => {
      userCameraDisabled = false;
      isCamOff = false;
      updateDeviceCheckCamToggleUI();
      requestDeviceStreams();
    };
  }

  const reqMicBtn = document.getElementById('btn-request-mic-perm');
  if (reqMicBtn) reqMicBtn.onclick = () => requestDeviceStreams();

  const startReadyBtn = document.getElementById('btn-start-interview-ready');
  if (startReadyBtn) startReadyBtn.onclick = () => handleStartInterviewFromCheck();

  const mobileStartBtn = document.getElementById('btn-mobile-start-interview');
  if (mobileStartBtn) mobileStartBtn.onclick = () => handleStartInterviewFromCheck();

  // Reset face guide visibility
  const cvGuide = document.getElementById('cv-guidance-chip');
  if (cvGuide) cvGuide.classList.remove('faded');

  // Initialize browser permissions & config checklist items
  updateChecklistItem('chk-perm-icon', 'chk-perm-state', 'chk-perm-hint', 'pass', 'WebRTC supported');
  updateChecklistItem('chk-config-icon', 'chk-config-state', 'chk-config-hint', 'pass', 'Configured');

  // Discover and request streams
  discoverCameraDevices().then(() => {
    updateCameraDropdownUI();
  });
  requestDeviceStreams();
}

function handleStartInterviewFromCheck() {
  // Smoothly handover active video track to interview live stream so camera doesn't turn off
  if (deviceCheckStream && isCameraReady && !userCameraDisabled) {
    const liveVideoTracks = deviceCheckStream.getVideoTracks().filter(t => t.readyState === 'live');
    if (liveVideoTracks.length > 0) {
      liveVideoStream = new MediaStream([liveVideoTracks[0]]);
      cameraAvailable = true;
      cameraState = 'active';
      isCamOff = false;
    }
  } else {
    cameraAvailable = false;
    cameraState = userCameraDisabled ? 'off' : 'unavailable';
    isCamOff = userCameraDisabled;
  }
  // Clean up only the audio meter, keeping the video track alive
  stopDeviceCheckStreams(false);
  startActualPracticeInterview();
}

async function requestDeviceStreams() {
  stopDeviceCheckStreams(true);

  const camPill = document.getElementById('cam-status-pill');
  const micPill = document.getElementById('mic-status-pill');
  const camErr = document.getElementById('cam-perm-error');
  const micErr = document.getElementById('mic-perm-error');
  const camLiveChip = document.getElementById('cam-live-chip');
  const cvGuide = document.getElementById('cv-guidance-chip');

  if (cvGuide) {
    cvGuide.classList.remove('faded');
    if (faceGuideFadeTimer) clearTimeout(faceGuideFadeTimer);
  }

  if (camPill) {
    camPill.innerHTML = '<span class="status-dot-active" style="background:#5B4BFF;"></span> <span class="status-badge-text">Checking camera...</span>';
    camPill.className = 'status-badge-pill pill-checking';
  }
  if (micPill) {
    micPill.innerHTML = '<span class="status-dot-active" style="background:#5B4BFF;"></span> <span class="status-badge-text">Requesting audio...</span>';
    micPill.className = 'status-badge-pill pill-checking';
  }
  if (camErr) camErr.classList.add('hidden');
  if (micErr) micErr.classList.add('hidden');
  if (camLiveChip) camLiveChip.classList.add('hidden');

  updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'pending', 'Checking optional camera...');
  updateChecklistItem('chk-mic-icon', 'chk-mic-state', 'chk-mic-hint', 'pending', 'Detecting microphone...');

  let activeVideoTracks = [];
  let activeAudioTracks = [];

  // ==========================================
  // 1. Camera Verification (Optional — never blocks interview)
  // ==========================================
  if (userCameraDisabled) {
    isCameraReady = false;
    if (camPill) {
      camPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Optional · Camera off</span>';
      camPill.className = 'status-badge-pill pill-active';
    }
    if (camErr) {
      camErr.classList.remove('hidden');
      const h4 = camErr.querySelector('h4');
      const p = camErr.querySelector('p');
      if (h4) h4.textContent = 'Camera turned off';
      if (p) p.textContent = 'Camera is optional — your microphone audio interview can start anytime, or turn camera back on below.';
    }
    updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'optional', 'Optional · Turned off');
  } else {
    try {
      const vStream = await requestCameraStreamWithFallback();
      activeVideoTracks = vStream.getVideoTracks();

      if (activeVideoTracks.length > 0) {
        isCameraReady = true;
        isCamOff = false;
        const videoEl = document.getElementById('device-check-video-el');
        if (videoEl) {
          videoEl.muted = true;
          videoEl.setAttribute('playsinline', 'true');
          videoEl.setAttribute('aria-label', 'Live camera preview');
          videoEl.srcObject = new MediaStream([activeVideoTracks[0]]);
          videoEl.play().catch(e => console.warn('Autoplay prevented:', e));
        }

        if (camPill) {
          camPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Camera active</span>';
          camPill.className = 'status-badge-pill pill-active';
        }
        if (camLiveChip) camLiveChip.classList.remove('hidden');
        if (camErr) camErr.classList.add('hidden');
        updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'pass', 'Active & streaming');

        // Auto-fade face guidance after 5 seconds
        if (cvGuide) {
          faceGuideFadeTimer = setTimeout(() => {
            cvGuide.classList.add('faded');
          }, 5000);
        }
      }
    } catch (vErr) {
      console.warn('Device check camera error (optional):', vErr);
      isCameraReady = false;
      let reason = 'Camera unavailable';
      let fixHint = 'Optional: allow camera access in browser settings or continue with microphone audio.';

      if (vErr.name === 'NotAllowedError' || vErr.name === 'PermissionDeniedError') {
        reason = 'Permission denied';
        fixHint = 'Optional: allow camera in your browser URL bar, or continue with microphone audio.';
      } else if (vErr.name === 'NotFoundError' || vErr.name === 'DevicesNotFoundError') {
        reason = 'No webcam detected';
        fixHint = 'Optional: no webcam detected. Audio interview continues normally.';
      } else if (vErr.name === 'NotReadableError' || vErr.name === 'TrackStartError') {
        reason = 'In use by another app';
        fixHint = 'Optional: camera busy in another app. Close it and retry, or continue with audio.';
      } else if (vErr.name === 'SecurityError' || vErr.name === 'NotSupportedError') {
        reason = 'Requires localhost/HTTPS';
        fixHint = 'Optional: camera requires localhost or HTTPS. Audio continues normally.';
      }

      if (camPill) {
        camPill.innerHTML = '<span class="status-dot-active" style="background:#D97706;"></span> <span class="status-badge-text">Optional · Unavailable</span>';
        camPill.className = 'status-badge-pill pill-checking';
      }
      if (camLiveChip) camLiveChip.classList.add('hidden');
      if (camErr) {
        camErr.classList.remove('hidden');
        const h4 = camErr.querySelector('h4');
        const p = camErr.querySelector('p');
        if (h4) h4.textContent = 'Camera unavailable (Optional)';
        if (p) p.textContent = `${reason}. Camera is optional — you can retry camera access or proceed directly with microphone audio.`;
      }
      updateChecklistItem('chk-cam-icon', 'chk-cam-state', 'chk-cam-hint', 'optional', `Optional · ${reason}`, fixHint);
    }
  }

  // ==========================================
  // 2. Microphone Verification (Independent)
  // ==========================================
  try {
    const aStream = await requestMicStreamWithFallback();
    activeAudioTracks = aStream.getAudioTracks();

    if (activeAudioTracks.length > 0) {
      isMicReady = true;
      if (micPill) {
        micPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Microphone active</span>';
        micPill.className = 'status-badge-pill pill-active';
      }
      if (micErr) micErr.classList.add('hidden');
      updateChecklistItem('chk-mic-icon', 'chk-mic-state', 'chk-mic-hint', 'pass', 'Input detected');
      setupDeviceCheckAudioMeter(new MediaStream([activeAudioTracks[0]]));
    }
  } catch (aErr) {
    console.warn('Device check microphone error:', aErr);
    isMicReady = false;
    let micReason = 'Microphone blocked';
    let micHint = 'Microphone access blocked. Allow audio access in your browser.';

    if (aErr.name === 'NotAllowedError' || aErr.name === 'PermissionDeniedError') {
      micReason = 'Permission denied in browser';
      micHint = 'Microphone access blocked. Allow audio access in your browser.';
      showToast('Microphone permission blocked. Please allow audio access.', 'warning');
    } else if (aErr.name === 'NotFoundError' || aErr.name === 'DevicesNotFoundError') {
      micReason = 'No microphone found';
      micHint = 'No microphone found. Please connect an audio input device.';
    } else if (aErr.name === 'NotReadableError' || aErr.name === 'TrackStartError') {
      micReason = 'Mic in use by another app';
      micHint = 'Microphone is busy in another application. Close it and retry.';
    }

    if (micPill) {
      micPill.innerHTML = '<span class="status-dot-active"></span> <span class="status-badge-text">Microphone blocked</span>';
      micPill.className = 'status-badge-pill pill-error';
    }
    if (micErr) micErr.classList.remove('hidden');
    updateChecklistItem('chk-mic-icon', 'chk-mic-state', 'chk-mic-hint', 'fail', micReason, micHint);
  }

  // Maintain active combined stream for tracking
  const allTracks = [...activeVideoTracks, ...activeAudioTracks];
  if (allTracks.length > 0) {
    deviceCheckStream = new MediaStream(allTracks);
  } else {
    deviceCheckStream = null;
  }

  evaluateDeviceCheckReadiness();
}

function setupDeviceCheckAudioMeter(stream) {
  try {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) return;

    if (deviceCheckAudioContext) {
      try { deviceCheckAudioContext.close(); } catch(e){}
    }

    deviceCheckAudioContext = new AudioContextClass();
    const source = deviceCheckAudioContext.createMediaStreamSource(stream);
    deviceCheckAnalyser = deviceCheckAudioContext.createAnalyser();
    deviceCheckAnalyser.fftSize = 64;
    source.connect(deviceCheckAnalyser);

    const dataArray = new Uint8Array(deviceCheckAnalyser.frequencyBinCount);
    const track = document.getElementById('mic-segmented-track');
    const actMeta = document.getElementById('mic-activity-label');
    const actText = document.getElementById('mic-status-text');
    const pctLabel = document.getElementById('mic-level-pct');

    // Create 24 rounded segments inside track if needed
    if (track && track.children.length !== 24) {
      track.innerHTML = '';
      for (let s = 0; s < 24; s++) {
        const seg = document.createElement('div');
        seg.className = 'audio-meter-segment';
        seg.dataset.index = s;
        track.appendChild(seg);
      }
    }
    const segments = track ? Array.from(track.children) : [];

    function updateAudioLevelMeter() {
      if (!deviceCheckAnalyser) return;
      deviceCheckAnalyser.getByteFrequencyData(dataArray);

      let sum = 0;
      for (let i = 0; i < dataArray.length; i++) {
        sum += dataArray[i];
      }
      const avg = sum / dataArray.length;
      const rawPct = Math.min(100, Math.max(0, Math.round((avg / 128) * 100)));

      // 120ms exponential smoothing
      smoothedAudioLevel = (smoothedAudioLevel * 0.7) + (rawPct * 0.3);
      const displayPct = Math.round(smoothedAudioLevel);

      // Active segments count (0 to 24)
      const activeCount = Math.round((displayPct / 100) * 24);

      if (activeCount > micPeakSegment) {
        micPeakSegment = activeCount;
        if (micPeakTimer) clearTimeout(micPeakTimer);
        micPeakTimer = setTimeout(() => {
          micPeakSegment = Math.max(0, micPeakSegment - 1);
        }, 600);
      }

      // Update segment classes
      segments.forEach((seg, idx) => {
        const isActive = idx < activeCount;
        const isPeak = (idx === micPeakSegment - 1) && micPeakSegment > activeCount;
        
        let levelClass = 'level-normal';
        if (idx >= 21) {
          levelClass = 'level-danger';
        } else if (idx >= 16) {
          levelClass = 'level-warning';
        }

        seg.className = 'audio-meter-segment';
        if (isActive) {
          seg.classList.add('active', levelClass);
        } else if (isPeak) {
          seg.classList.add('peak-hold', levelClass);
        }
      });

      if (track) {
        track.setAttribute('aria-valuenow', displayPct);
      }
      if (pctLabel) {
        pctLabel.textContent = `${displayPct}%`;
      }

      if (actMeta && actText) {
        if (displayPct >= 85) {
          actText.textContent = 'Too loud';
          actMeta.className = 'mic-status-meta too-loud';
        } else if (displayPct >= 5) {
          actText.textContent = 'Audio detected';
          actMeta.className = 'mic-status-meta detected';
        } else {
          actText.textContent = 'Speak to test your microphone';
          actMeta.className = 'mic-status-meta';
        }
      }

      deviceCheckAnimFrame = requestAnimationFrame(updateAudioLevelMeter);
    }

    updateAudioLevelMeter();
  } catch (e) {
    console.warn('Audio meter initialization warning:', e);
  }
}

function updateChecklistItem(iconId, stateId, hintId, status, stateText, hintText = '') {
  const iconEl = document.getElementById(iconId);
  const stateEl = document.getElementById(stateId);
  const hintEl = hintId ? document.getElementById(hintId) : null;

  if (iconEl) {
    if (status === 'pass') {
      iconEl.className = 'cri-status-indicator check-pass';
      iconEl.title = 'Check passed';
      iconEl.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
    } else if (status === 'optional') {
      iconEl.className = 'cri-status-indicator check-pass';
      iconEl.title = 'Optional check — interview can proceed';
      iconEl.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>`;
    } else if (status === 'pending') {
      iconEl.className = 'cri-status-indicator check-pending';
      iconEl.title = 'Checking...';
      iconEl.innerHTML = `<div class="spinner" aria-hidden="true"></div>`;
    } else {
      iconEl.className = 'cri-status-indicator check-fail';
      iconEl.title = 'Check failed';
      iconEl.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
    }
  }

  if (stateEl) {
    stateEl.textContent = stateText;
    stateEl.className = `cri-sub ${status === 'pass' ? 'text-success' : status === 'fail' ? 'text-danger' : ''}`;
  }

  if (hintEl) {
    if (hintText && (status === 'fail' || status === 'optional')) {
      hintEl.textContent = hintText;
      hintEl.classList.remove('hidden');
    } else {
      hintEl.textContent = '';
      hintEl.classList.add('hidden');
    }
  }

  // Display re-check button when any required check has failed or optional camera unavailable
  const recheckBtn = document.getElementById('btn-recheck-devices');
  const hasErrors = document.querySelectorAll('.cri-status-indicator.check-fail').length > 0;
  if (recheckBtn) {
    recheckBtn.classList.toggle('hidden', !hasErrors);
  }
}

function evaluateDeviceCheckReadiness() {
  const startBtn = document.getElementById('btn-start-interview-ready');
  const mobileStartBtn = document.getElementById('btn-mobile-start-interview');
  const cardStatus = document.getElementById('readiness-status-card');
  const heading = document.getElementById('rsc-heading');
  const sub = document.getElementById('rsc-sub');
  const icon = document.getElementById('rsc-icon');
  const mobileStatusPill = document.getElementById('dmsb-status-pill');
  const mobileStatusText = document.getElementById('dmsb-status-text');

  // Unified adaptive mode: microphone is strictly required, camera is optional
  const isAllReady = isMicReady;

  if (isAllReady) {
    if (startBtn) {
      startBtn.disabled = false;
      startBtn.setAttribute('aria-disabled', 'false');
      startBtn.title = 'Start interview';
    }
    if (mobileStartBtn) {
      mobileStartBtn.disabled = false;
    }
    if (mobileStatusPill) {
      mobileStatusPill.className = 'dmsb-status-pill ready';
      if (mobileStatusText) mobileStatusText.textContent = 'Ready';
    }
    if (cardStatus) {
      cardStatus.className = 'ready-mint-banner ready';
    }
    if (icon) {
      icon.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
    }
    if (heading) heading.textContent = "You’re ready to interview";
    if (sub) {
      if (isCameraReady && !userCameraDisabled) {
        sub.textContent = 'Camera and microphone are active. Select Start interview to begin.';
      } else {
        sub.innerHTML = `Microphone is active (camera optional / off — audio interview ready). <button class="btn btn-outline btn-sm" id="btn-quick-retry-cam" style="margin-left: 6px; padding: 2px 10px; font-size: 0.75rem;">${userCameraDisabled ? 'Enable Camera' : 'Retry Camera'}</button>`;
        const rcBtn = document.getElementById('btn-quick-retry-cam');
        if (rcBtn) {
          rcBtn.onclick = () => {
            userCameraDisabled = false;
            isCamOff = false;
            const dcToggleBtn = document.getElementById('btn-dc-toggle-cam');
            if (dcToggleBtn) {
              dcToggleBtn.textContent = 'Turn Camera Off';
              dcToggleBtn.setAttribute('aria-pressed', 'true');
            }
            requestDeviceStreams();
          };
        }
      }
    }
  } else {
    if (startBtn) {
      startBtn.disabled = true;
      startBtn.setAttribute('aria-disabled', 'true');
      startBtn.title = 'Microphone check required to start';
    }
    if (mobileStartBtn) {
      mobileStartBtn.disabled = true;
    }
    if (mobileStatusPill) {
      mobileStatusPill.className = 'dmsb-status-pill warning';
      if (mobileStatusText) mobileStatusText.textContent = 'Mic required';
    }
    if (cardStatus) {
      cardStatus.className = 'ready-mint-banner warning';
    }
    if (icon) {
      icon.innerHTML = `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
    }
    if (heading) heading.textContent = 'Microphone setup required';
    if (sub) {
      sub.textContent = 'Microphone access is required for speech transcription and AI evaluation (camera is optional).';
    }
  }
}

function stopDeviceCheckStreams(stopVideoTracks = true) {
  if (deviceCheckAnimFrame) {
    cancelAnimationFrame(deviceCheckAnimFrame);
    deviceCheckAnimFrame = null;
  }

  if (faceGuideFadeTimer) {
    clearTimeout(faceGuideFadeTimer);
    faceGuideFadeTimer = null;
  }

  if (micPeakTimer) {
    clearTimeout(micPeakTimer);
    micPeakTimer = null;
  }

  if (deviceCheckAudioContext) {
    try {
      deviceCheckAudioContext.close();
    } catch (e) { }
    deviceCheckAudioContext = null;
    deviceCheckAnalyser = null;
  }

  if (deviceCheckStream) {
    deviceCheckStream.getTracks().forEach(track => {
      try {
        if (track.kind === 'video' && !stopVideoTracks) {
          // Keep video track alive for handover to interview room
          return;
        }
        track.stop();
      } catch (e) { }
    });
    if (stopVideoTracks) {
      deviceCheckStream = null;
    }
  }

  const videoEl = document.getElementById('device-check-video-el');
  if (videoEl && stopVideoTracks) {
    videoEl.srcObject = null;
  }
}


/* ==========================================================================
   PROFILE & ANALYTICS PAGE IMPLEMENTATION (EXACT REFERENCE RECREATION)
   ========================================================================== */

let profileDateFilterDays = null;
let cachedAnalyticsData = null;
let profileInteractionsBound = false;

function bindProfilePageInteractions() {
  if (profileInteractionsBound) return;
  profileInteractionsBound = true;

  // Back to Dashboard button
  const backDashBtn = document.getElementById('btn-profile-back-dash');
  if (backDashBtn) backDashBtn.onclick = () => navigateToView('dashboard');

  // Edit Profile button
  const toProfileBtn = document.getElementById('btn-analytics-to-profile');
  if (toProfileBtn) toProfileBtn.onclick = () => navigateToView('profile');

  // Download Full Report button
  const dlReportBtn = document.getElementById('btn-download-full-report');
  if (dlReportBtn) dlReportBtn.onclick = () => downloadProfileReportPDF();

  // Date Filter select
  const dateFilterSelect = document.getElementById('profile-date-filter');
  if (dateFilterSelect) {
    dateFilterSelect.onchange = (e) => {
      const val = e.target.value;
      initProfileAnalyticsPage(val);
    };
  }

  // Trend timeframe pills (7D, 30D, 90D)
  ['pill-7d', 'pill-30d', 'pill-90d'].forEach(id => {
    const pill = document.getElementById(id);
    if (pill) {
      pill.onclick = () => {
        document.querySelectorAll('.trend-pill-btn').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        const days = pill.getAttribute('data-days');
        if (dateFilterSelect) dateFilterSelect.value = days;
        initProfileAnalyticsPage(days);
      };
    }
  });

  // Encouragement & CTA Start Interview buttons
  const bannerStartBtn = document.getElementById('btn-banner-start-interview');
  if (bannerStartBtn) bannerStartBtn.onclick = () => openInterviewSetup();

  const ctaStartBtn = document.getElementById('btn-profile-cta-start');
  if (ctaStartBtn) ctaStartBtn.onclick = () => openInterviewSetup();

  // View Details and View All links
  const viewDetailsBtn = document.getElementById('btn-detailed-metrics-view');
  if (viewDetailsBtn) viewDetailsBtn.onclick = () => navigateToView('history');

  const viewAllBtn = document.getElementById('btn-recent-reports-view-all');
  if (viewAllBtn) viewAllBtn.onclick = () => navigateToView('history');

  const footerLogin = document.getElementById('profile-footer-login-link');
  if (footerLogin) footerLogin.onclick = (e) => { e.preventDefault(); showAuthModal('login'); };
}

async function initProfileAnalyticsPage(filterDays = null) {
  bindProfilePageInteractions();

  if (filterDays !== null && filterDays !== undefined) {
    if (filterDays === 'all') profileDateFilterDays = null;
    else profileDateFilterDays = parseInt(filterDays) || 30;
  }

  try {
    let url = `${API_BASE_URL}/profile/analytics`;
    if (profileDateFilterDays) {
      url += `?days=${profileDateFilterDays}`;
    }

    const res = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });

    if (res.ok) {
      const data = await res.json();
      cachedAnalyticsData = data.analytics;
      renderProfilePageData(cachedAnalyticsData);
    } else {
      await fallbackComputeAndRenderAnalytics();
    }
  } catch (err) {
    console.warn('Failed to fetch /profile/analytics, computing via fallback:', err);
    await fallbackComputeAndRenderAnalytics();
  }
}

function formatDegreeString(deg) {
  if (!deg) return '';
  return deg.replace(/\)(Expected|\d{4})/gi, ') · $1');
}

function renderProfilePageData(data) {
  if (!data) return;

  const prof = data.profile || {};
  const stats = data.stats || {};
  const perf = data.performance || {};
  const skills = data.skills || [];
  const recs = data.recommendations || [];
  const interviews = data.interviews || [];
  const totalCount = stats.total_interviews !== undefined ? stats.total_interviews : 0;
  const hasData = totalCount > 0;

  // B1. IDENTITY CHECK: Authenticated User Object is the Canonical Truth
  const nameEl = document.getElementById('profile-user-name');
  const candidateDisplayName = (currentUser && (currentUser.full_name || currentUser.name)) || prof.name || (userProfile && userProfile.name) || 'Candidate';
  if (nameEl) nameEl.textContent = candidateDisplayName;

  const avatarImg = document.getElementById('profile-avatar-img');
  const candidateAvatarUrl = prof.avatar_url || (userProfile && userProfile.avatar_url) || (currentUser && currentUser.avatar_url) || 'assets/illustrations/candidate_avatar.png';
  if (avatarImg) avatarImg.src = candidateAvatarUrl;

  const subEl = document.getElementById('profile-user-subtitle');
  if (subEl) {
    const rawEdu = prof.education || (userProfile && userProfile.education) || 'Bachelor of Computer Applications (BCA)Expected 2026';
    const rawCol = prof.college || (userProfile && userProfile.college) || '';
    const formattedEdu = formatDegreeString(rawEdu);
    if (formattedEdu && rawCol) subEl.textContent = `${formattedEdu} · ${rawCol}`;
    else subEl.textContent = formattedEdu || prof.target_role || 'Software Engineer';
  }

  const joinedEl = document.getElementById('profile-joined-date');
  if (joinedEl) joinedEl.textContent = stats.joined_date || 'Recent';

  const countEl = document.getElementById('profile-interviews-count');
  if (countEl) countEl.textContent = totalCount;

  const bestScoreVal = stats.best_score !== undefined ? parseFloat(stats.best_score) : 0.0;
  const bestEl = document.getElementById('profile-best-score');
  if (bestEl) bestEl.textContent = hasData ? (bestScoreVal % 1 === 0 ? `${bestScoreVal.toFixed(0)}%` : `${bestScoreVal.toFixed(1)}%`) : '—';

  // B4. Top 4 Summary Cards
  const overallValNum = stats.overall_score !== undefined ? parseFloat(stats.overall_score) : 0.0;
  const cardOverallEl = document.getElementById('card-overall-score');
  if (cardOverallEl) {
    if (!hasData) cardOverallEl.textContent = '—';
    else cardOverallEl.textContent = overallValNum % 1 === 0 ? `${overallValNum.toFixed(0)}%` : `${overallValNum.toFixed(1)}%`;
  }

  // 56px SVG Ring Fill
  const donutFill = document.getElementById('card-donut-fill');
  if (donutFill) {
    const fillFraction = hasData ? Math.min(1.0, Math.max(0, overallValNum / 100)) : 0;
    const offset = 100 - (fillFraction * 100);
    donutFill.style.strokeDashoffset = offset;
  }

  // Trend overall delta: Never show green up arrow on 0 or first session
  const trendOverallEl = document.getElementById('trend-overall-val');
  if (trendOverallEl) {
    if (!hasData || totalCount <= 1 || overallValNum === 0) {
      trendOverallEl.textContent = hasData ? 'First session' : 'No change yet';
      trendOverallEl.className = 'stat-card-delta';
    } else {
      const avgNum = parseFloat(stats.avg_score || 0);
      const diff = overallValNum - avgNum;
      if (diff > 0) {
        trendOverallEl.innerHTML = `<span style="color: var(--success, #10A56B); font-weight: 600;">↑ +${diff.toFixed(1)}%</span> vs avg`;
      } else if (diff < 0) {
        trendOverallEl.innerHTML = `<span style="color: var(--danger, #D93F3F); font-weight: 600;">↓ ${diff.toFixed(1)}%</span> vs avg`;
      } else {
        trendOverallEl.textContent = 'Equal to average';
      }
    }
  }

  const cardInterviewsEl = document.getElementById('card-total-interviews');
  if (cardInterviewsEl) cardInterviewsEl.textContent = totalCount;

  const trendInterviewsEl = document.getElementById('trend-interviews-val');
  if (trendInterviewsEl) {
    trendInterviewsEl.textContent = hasData ? `${totalCount} completed` : '0 total';
  }

  // Time under 1 minute shows "<1 min"
  const cardTimeEl = document.getElementById('card-total-time');
  if (cardTimeEl) {
    const sec = stats.total_seconds || 0;
    if (sec > 0 && sec < 60) cardTimeEl.textContent = '<1 min';
    else cardTimeEl.textContent = stats.total_practice_time || (hasData ? '1m' : '0m');
  }

  const trendTimeEl = document.getElementById('trend-time-val');
  if (trendTimeEl) trendTimeEl.textContent = hasData ? 'Recorded practice' : 'No time recorded';

  const avgScoreNum = stats.avg_score !== undefined ? parseFloat(stats.avg_score) : 0.0;
  const cardAvgEl = document.getElementById('card-avg-score');
  if (cardAvgEl) {
    if (!hasData) cardAvgEl.textContent = '—';
    else cardAvgEl.textContent = avgScoreNum % 1 === 0 ? `${avgScoreNum.toFixed(0)}%` : `${avgScoreNum.toFixed(1)}%`;
  }

  const trendAvgEl = document.getElementById('trend-avg-val');
  if (trendAvgEl) {
    trendAvgEl.textContent = hasData ? 'Across completed' : 'No change yet';
  }

  // B5. Insight Banner (Informational Only, NO button)
  const pebMsg = document.getElementById('peb-message-text');
  if (pebMsg) {
    const scores = (data.trend_chart && data.trend_chart.your_scores) || [];
    if (!hasData || scores.length <= 1) {
      pebMsg.textContent = 'Complete a few more interviews to unlock trends and personalized insights.';
    } else {
      const latest = scores[scores.length - 1];
      const prev = scores[scores.length - 2];
      if (latest > prev) {
        pebMsg.textContent = 'Your performance shows consistent improvement. Keep practicing to reach your goal!';
      } else {
        pebMsg.textContent = 'Focus on targeted practice to improve technical depth and structured communication.';
      }
    }
  }

  // B6. Radar Chart
  const radarCanvas = document.getElementById('perf-radar-canvas');
  if (radarCanvas) {
    const yourRadarScores = hasData ? [
      perf.answer_quality || 0.0,
      perf.communication || 0.0,
      perf.visual_presence || 0.0,
      perf.question_performance || 0.0,
      perf.confidence || 0.0
    ] : [0, 0, 0, 0, 0];
    const avgRadarScores = (data.cohort_averages && data.cohort_averages.length === 5) ? data.cohort_averages : [0, 0, 0, 0, 0];
    window._lastRadarArgs = [yourRadarScores, avgRadarScores, hasData];
    renderRadarChart(radarCanvas, yourRadarScores, avgRadarScores, hasData);
  }

  // B6. Score Trend Line Chart
  const trendCanvas = document.getElementById('score-trend-canvas');
  if (trendCanvas) {
    const trendData = data.trend_chart || {};
    const labels = trendData.labels || [];
    const yourScores = trendData.your_scores || [];
    const avgScores = trendData.avg_scores || [];
    const hasTrendData = hasData && yourScores.length > 0;
    window._lastTrendArgs = [labels, yourScores, avgScores, hasTrendData];
    renderScoreTrendChart(trendCanvas, labels, yourScores, avgScores, hasTrendData);

    const calloutBadge = document.getElementById('trend-callout-badge');
    const calloutVal = document.getElementById('trend-callout-val');
    const trendEmptyHint = document.getElementById('trend-empty-hint');
    if (hasTrendData && yourScores.length >= 2) {
      if (calloutBadge) calloutBadge.style.display = 'inline-flex';
      if (calloutVal) calloutVal.textContent = `${yourScores[yourScores.length - 1].toFixed(1)}%`;
      if (trendEmptyHint) trendEmptyHint.classList.add('hidden');
    } else {
      if (calloutBadge) calloutBadge.style.display = 'none';
      if (trendEmptyHint) trendEmptyHint.classList.remove('hidden');
    }
  }

  // B7. Detailed Metrics (5 Mini Tiles)
  const setElText = (id, text) => { const el = document.getElementById(id); if (el) el.textContent = text; };
  if (!hasData) {
    setElText('det-metric-quality', '—');
    setElText('det-metric-comm', '—');
    setElText('det-metric-visual', '—');
    setElText('det-metric-qp', '—');
    setElText('det-metric-conf', '—');
  } else {
    const fmt = (v) => {
      const n = parseFloat(v || 0.0);
      return n % 1 === 0 ? `${n.toFixed(0)}%` : `${n.toFixed(1)}%`;
    };
    setElText('det-metric-quality', fmt(perf.answer_quality));
    setElText('det-metric-comm', fmt(perf.communication));
    setElText('det-metric-visual', fmt(perf.visual_presence));
    setElText('det-metric-qp', fmt(perf.question_performance));
    setElText('det-metric-conf', fmt(perf.confidence));
  }

  // B7. Top Skills Bars (Sorted Descending, Color by Score)
  const skillsListEl = document.getElementById('profile-skills-list');
  if (skillsListEl) {
    if (!hasData || !skills.length) {
      skillsListEl.innerHTML = `
        <div class="skill-progress-row">
          <div class="spr-header"><span class="spr-name">Communication</span><span class="spr-val">No data yet</span></div>
          <div class="spr-bar-track"><div class="spr-bar-fill" style="width: 0%;"></div></div>
        </div>
        <div class="skill-progress-row">
          <div class="spr-header"><span class="spr-name">Technical knowledge</span><span class="spr-val">No data yet</span></div>
          <div class="spr-bar-track"><div class="spr-bar-fill" style="width: 0%;"></div></div>
        </div>
        <div class="skill-progress-row">
          <div class="spr-header"><span class="spr-name">Problem solving</span><span class="spr-val">No data yet</span></div>
          <div class="spr-bar-track"><div class="spr-bar-fill" style="width: 0%;"></div></div>
        </div>
        <div class="skill-progress-row">
          <div class="spr-header"><span class="spr-name">Confidence</span><span class="spr-val">No data yet</span></div>
          <div class="spr-bar-track"><div class="spr-bar-fill" style="width: 0%;"></div></div>
        </div>
      `;
    } else {
      const sortedSkills = [...skills].sort((a, b) => (b.score || 0) - (a.score || 0));
      skillsListEl.innerHTML = sortedSkills.map(s => {
        const score = Math.round(s.score || 0);
        let barColor = 'var(--primary, #5B4BFF)';
        if (score >= 70) barColor = 'var(--success, #10A56B)';
        else if (score < 40) barColor = 'var(--warning, #D98A00)';

        const scoreText = score > 0 ? `${score}%` : 'No data yet';
        return `
          <div class="skill-progress-row">
            <div class="spr-header">
              <span class="spr-name">${escapeHtml(s.name)}</span>
              <span class="spr-val tabular-nums">${scoreText}</span>
            </div>
            <div class="spr-bar-track">
              <div class="spr-bar-fill" style="width: ${Math.min(100, Math.max(0, score))}%; background: ${barColor};"></div>
            </div>
          </div>
        `;
      }).join('');
    }
  }

  // B8. Recent Reports List (56px clickable rows, icon buttons with tooltips)
  const reportsList = document.getElementById('profile-recent-reports-list');
  if (reportsList) {
    reportsList.innerHTML = '';
    const displaySessions = interviews.slice(0, 3);
    if (displaySessions.length === 0) {
      reportsList.innerHTML = `
        <div class="reports-empty-state">
          <p>No reports yet. Complete an interview to see it here.</p>
        </div>
      `;
    } else {
      displaySessions.forEach((inv) => {
        const score = parseFloat(inv.overall_score || 0.0);
        let badgeClass = 'badge-primary';
        if (score >= 75) badgeClass = 'badge-success';
        else if (score < 50) badgeClass = 'badge-neutral';

        const row = document.createElement('div');
        row.className = 'recent-report-row-reusable';
        row.role = 'button';
        row.tabIndex = 0;
        row.innerHTML = `
          <div class="rrr-left-col">
            <div class="rrr-icon-tile">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
              </svg>
            </div>
            <div class="rrr-text-meta">
              <span class="rrr-role-title">${escapeHtml(inv.target_role || 'Developer Interview')}</span>
              <span class="rrr-session-time">${escapeHtml(inv.completed_at_str || 'Recent session')}</span>
            </div>
          </div>
          <div class="rrr-right-col">
            <span class="badge-custom ${badgeClass} tabular-nums">${score.toFixed(1)}%</span>
            <button type="button" class="btn btn-ghost btn-sm btn-row-view" data-id="${inv.id}" title="View detailed report" aria-label="View detailed report">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
              <span>View</span>
            </button>
            <button type="button" class="btn btn-ghost btn-sm btn-row-download" data-id="${inv.id}" title="Download PDF report" aria-label="Download PDF report">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
            </button>
          </div>
        `;
        row.onclick = () => {
          if (typeof viewInterviewDetails === 'function') viewInterviewDetails(inv.id);
          else navigateToView('history');
        };
        const viewBtn = row.querySelector('.btn-row-view');
        if (viewBtn) {
          viewBtn.onclick = (e) => {
            e.stopPropagation();
            if (typeof viewInterviewDetails === 'function') viewInterviewDetails(inv.id);
            else navigateToView('history');
          };
        }
        const dlBtn = row.querySelector('.btn-row-download');
        if (dlBtn) {
          dlBtn.onclick = (e) => {
            e.stopPropagation();
            downloadInterviewReportPDF(inv.id);
          };
        }
        reportsList.appendChild(row);
      });
    }
  }

  // B9. Render Dynamic AI Insights (Line icons only: check, lightbulb, alert)
  const insightsContainer = document.getElementById('profile-ai-insights-list');
  if (insightsContainer) {
    insightsContainer.innerHTML = '';
    const insightsList = data.insights || [];
    if (insightsList.length === 0) {
      insightsContainer.innerHTML = '<div class="empty-insights-state"><p>Complete an interview session to generate diagnostic AI insights.</p></div>';
    } else {
      const typeIcons = [
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--success, #10A56B)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg>',
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--primary, #5B4BFF)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a7 7 0 0 1 7 7c0 2.38-1.19 4.47-3 5.74V17a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1v-2.26C6.19 13.47 5 11.38 5 9a7 7 0 0 1 7-7z"></path><line x1="9" y1="21" x2="15" y2="21"></line></svg>',
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--warning, #D98A00)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>'
      ];
      insightsList.slice(0, 3).forEach((text, i) => {
        const row = document.createElement('div');
        row.className = 'insight-item-row';
        row.innerHTML = `
          <div class="insight-icon-circle">${typeIcons[i % typeIcons.length]}</div>
          <p class="insight-text-content">${escapeHtml(text)}</p>
        `;
        insightsContainer.appendChild(row);
      });
    }
  }

  // B10. Render Personalized Recommendations
  const recsContainer = document.getElementById('profile-recommendations-list');
  if (recsContainer && recsList.length > 0) {
    const titles = ['Establish baseline', 'Articulate architecture', 'Review core patterns'];
    const icons = [
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle></svg>',
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a7 7 0 0 1 7 7c0 2.38-1.19 4.47-3 5.74V17a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1v-2.26C6.19 13.47 5 11.38 5 9a7 7 0 0 1 7-7z"></path><line x1="9" y1="21" x2="15" y2="21"></line></svg>',
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>'
    ];
    recsContainer.innerHTML = recsList.slice(0, 3).map((text, i) => `
      <div class="card-base rec-card-equal">
        <div class="card-header-icon-tile icon-tile-primary">${icons[i % icons.length]}</div>
        <h4 class="rec-card-title">${escapeHtml(titles[i % titles.length])}</h4>
        <p class="rec-card-desc">${escapeHtml(text)}</p>
      </div>
    `).join('');
  }
}


// Fallback computation when /profile/analytics is not reached
async function fallbackComputeAndRenderAnalytics() {
  let userInterviews = [];
  if (authToken) {
    try {
      const res = await fetch(`${API_BASE_URL}/interviews`, { headers: getAuthHeaders() });
      if (res.ok) userInterviews = await res.json();
    } catch (e) {
      console.warn('Fallback interviews fetch error:', e);
    }
  }

  const total = userInterviews.length;
  const scores = userInterviews.map(i => parseFloat(i.overall_score || 0)).filter(s => s > 0);
  const avg = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length) : 0.0;
  const best = scores.length ? Math.max(...scores) : 0.0;

  // Calculate authentic summed practice duration across completed sessions
  let totalPracticeSeconds = 0;
  userInterviews.forEach(i => {
    if (i.duration_seconds != null && !isNaN(Number(i.duration_seconds))) {
      totalPracticeSeconds += Number(i.duration_seconds);
    } else if (typeof i.duration === 'string') {
      const mMatch = i.duration.match(/(\d+)\s*m/);
      const sMatch = i.duration.match(/(\d+)\s*s/);
      const m = mMatch ? parseInt(mMatch[1], 10) : 0;
      const s = sMatch ? parseInt(sMatch[1], 10) : 0;
      totalPracticeSeconds += (m * 60) + s;
    }
  });
  const totalHours = Math.floor(totalPracticeSeconds / 3600);
  const totalMins = Math.floor((totalPracticeSeconds % 3600) / 60);
  const durationFormatted = totalHours > 0 ? `${totalHours}h ${totalMins}m` : `${Math.max(total > 0 ? 1 : 0, totalMins)}m`;

  const data = {
    profile: {
      name: (userProfile && userProfile.name) || (currentUser && currentUser.full_name) || 'Candidate',
      education: (userProfile && userProfile.education) || '',
      college: (userProfile && userProfile.college) || '',
      is_verified: true
    },
    stats: {
      joined_date: 'Active',
      total_interviews: total,
      total_practice_time: durationFormatted,
      overall_score: avg,
      avg_score: avg,
      best_score: best,
      trends: {
        overall: total > 0 ? '+0.0%' : '--',
        interviews: `${total} total`,
        time: durationFormatted,
        avg: total > 0 ? '+0.0%' : '--'
      }
    },
    performance: {
      answer_quality: avg,
      communication: avg,
      visual_presence: avg,
      question_performance: avg,
      confidence: avg
    },
    skills: [
      { name: 'Communication', score: avg },
      { name: 'Technical Knowledge', score: avg },
      { name: 'Problem Solving', score: avg },
      { name: 'Confidence', score: avg }
    ],
    trend_chart: {
      labels: userInterviews.slice(-5).map(i => i.completed_at ? i.completed_at.slice(5, 10) : 'Session'),
      your_scores: userInterviews.slice(-5).map(i => parseFloat(i.overall_score || 0)),
      avg_scores: userInterviews.slice(-5).map(() => avg)
    },
    insights: total === 0 ? [
      "Complete your first technical practice interview to unlock speech, visual, and answer analysis.",
      "Upload your updated resume to receive personalized questions matching your actual projects and skills."
    ] : [
      "Consistent practice engagement recorded across your technical interview sessions."
    ],
    recommendations: total === 0 ? [
      "Start with an interview in your target role to establish a baseline score.",
      "Articulate your architectural thought process clearly during technical responses."
    ] : [
      "Review domain-specific concepts flagged in your individual interview feedback reports."
    ],
    interviews: userInterviews.slice(0, 3).map(inv => ({
      id: inv.id,
      target_role: inv.target_role || 'Technical Interview',
      completed_at_str: inv.completed_at ? inv.completed_at.slice(0, 16).replace('T', ' ') : 'Recent Session',
      overall_score: parseFloat(inv.overall_score || 0)
    }))
  };

  cachedAnalyticsData = data;
  renderProfilePageData(data);
}

function floatVal(v) {
  const f = parseFloat(v);
  return isNaN(f) ? 0.0 : f;
}

/* ==========================================================================
   INTERACTIVE CANVAS CHARTS: RADAR & SCORE TREND
   ========================================================================== */

function renderRadarChart(canvas, yourScores, avgScores, hasData = true) {
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;

  // Sharp high-DPI scaling
  const width = canvas.parentElement.clientWidth || 440;
  const height = 300;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;

  ctx.save();
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
  const cx = width / 2;
  const cy = height / 2 + 6;
  const radius = Math.min(width, height) * 0.29;

  const axes = [
    'Answer Quality',
    'Communication',
    'Visual Presence',
    'Problem Solving',
    'Confidence'
  ];
  const numAxes = axes.length;
  const angleStep = (Math.PI * 2) / numAxes;
  const startAngle = -Math.PI / 2;

  // 1. Draw Concentric Grid Polygons (20%, 40%, 60%, 80%, 100%)
  const rings = [0.2, 0.4, 0.6, 0.8, 1.0];
  ctx.strokeStyle = isDark ? 'rgba(148, 163, 184, 0.28)' : 'rgba(100, 116, 139, 0.35)';
  ctx.lineWidth = 1;

  rings.forEach(fraction => {
    ctx.beginPath();
    for (let i = 0; i < numAxes; i++) {
      const angle = startAngle + i * angleStep;
      const x = cx + Math.cos(angle) * (radius * fraction);
      const y = cy + Math.sin(angle) * (radius * fraction);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.stroke();
  });

  // 2. Draw Spokes and Axis Labels
  ctx.fillStyle = isDark ? '#E2E8F0' : '#0F172A';
  ctx.font = '600 11.5px Inter, -apple-system, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';

  for (let i = 0; i < numAxes; i++) {
    const angle = startAngle + i * angleStep;
    const x = cx + Math.cos(angle) * radius;
    const y = cy + Math.sin(angle) * radius;

    // Spoke line
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(x, y);
    ctx.strokeStyle = isDark ? 'rgba(148, 163, 184, 0.24)' : 'rgba(148, 163, 184, 0.45)';
    ctx.stroke();

    // Label position with generous padding without clipping sides
    const labelPad = 14;
    const lx = cx + Math.cos(angle) * (radius + labelPad);
    const ly = cy + Math.sin(angle) * (radius + labelPad);

    if (Math.abs(Math.sin(angle)) < 0.2) {
      ctx.textAlign = Math.cos(angle) > 0 ? 'left' : 'right';
    } else {
      ctx.textAlign = 'center';
    }
    ctx.fillText(axes[i], lx, ly);
  }

  if (!hasData) {
    ctx.fillStyle = isDark ? '#CBD5E1' : '#475569';
    ctx.font = '500 12px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('Complete an interview to generate radar metrics', cx, cy);
    ctx.restore();
    return;
  }

  // 3. Draw Average Score Polygon (Dashed light purple)
  ctx.beginPath();
  ctx.setLineDash([4, 4]);
  ctx.strokeStyle = '#A78BFA';
  ctx.lineWidth = 2;
  for (let i = 0; i < numAxes; i++) {
    const angle = startAngle + i * angleStep;
    const fraction = (avgScores[i] ?? 0) / 100;
    const x = cx + Math.cos(angle) * (radius * fraction);
    const y = cy + Math.sin(angle) * (radius * fraction);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.stroke();

  // Average vertices dots
  ctx.setLineDash([]);
  ctx.fillStyle = '#C4B5FD';
  for (let i = 0; i < numAxes; i++) {
    const angle = startAngle + i * angleStep;
    const fraction = (avgScores[i] ?? 0) / 100;
    const x = cx + Math.cos(angle) * (radius * fraction);
    const y = cy + Math.sin(angle) * (radius * fraction);
    ctx.beginPath();
    ctx.arc(x, y, 3, 0, Math.PI * 2);
    ctx.fill();
  }

  // 4. Draw Your Score Polygon (Solid electric blue with translucent fill)
  ctx.beginPath();
  ctx.fillStyle = 'rgba(22, 119, 255, 0.22)';
  ctx.strokeStyle = '#1677FF';
  ctx.lineWidth = 2.5;

  for (let i = 0; i < numAxes; i++) {
    const angle = startAngle + i * angleStep;
    const fraction = (yourScores[i] || 0) / 100;
    const x = cx + Math.cos(angle) * (radius * fraction);
    const y = cy + Math.sin(angle) * (radius * fraction);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  // Your Score vertices dots
  ctx.fillStyle = '#1677FF';
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineWidth = 2;
  for (let i = 0; i < numAxes; i++) {
    const angle = startAngle + i * angleStep;
    const fraction = (yourScores[i] || 0) / 100;
    const x = cx + Math.cos(angle) * (radius * fraction);
    const y = cy + Math.sin(angle) * (radius * fraction);
    ctx.beginPath();
    ctx.arc(x, y, 4.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  ctx.restore();
}

function renderScoreTrendChart(canvas, labels, yourScores, avgScores, hasData = true) {
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext('2d');
  const dpr = window.devicePixelRatio || 1;

  const width = canvas.parentElement.clientWidth || 480;
  const height = 240;
  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;

  ctx.save();
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  const padLeft = 40;
  const padRight = 36;
  const padTop = 30;
  const padBottom = 35;

  const chartW = width - padLeft - padRight;
  const chartH = height - padTop - padBottom;

  // 1. Draw Horizontal Grid Lines at 0, 25, 50, 75, 100
  const isDarkTrend = document.documentElement.getAttribute('data-theme') === 'dark';
  const yTicks = [0, 25, 50, 75, 100];
  ctx.fillStyle = isDarkTrend ? '#CBD5E1' : '#475569';
  ctx.font = '500 11px Inter, sans-serif';
  ctx.textAlign = 'right';
  ctx.textBaseline = 'middle';

  yTicks.forEach(tick => {
    const y = padTop + chartH - (tick / 100) * chartH;
    ctx.fillText(tick.toString(), padLeft - 10, y);

    ctx.beginPath();
    ctx.setLineDash([3, 4]);
    ctx.strokeStyle = isDarkTrend ? 'rgba(148, 163, 184, 0.22)' : 'rgba(148, 163, 184, 0.45)';
    ctx.lineWidth = 1;
    ctx.moveTo(padLeft, y);
    ctx.lineTo(padLeft + chartW, y);
    ctx.stroke();
  });
  ctx.setLineDash([]);

  if (!hasData || !labels || labels.length === 0 || !yourScores || yourScores.length === 0) {
    ctx.fillStyle = isDarkTrend ? '#CBD5E1' : '#475569';
    ctx.font = '500 12px Inter, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('No interview trend data in this timeframe', width / 2, height / 2);
    ctx.restore();
    return;
  }

  const n = labels.length;
  const getX = (idx) => padLeft + (idx / Math.max(1, n - 1)) * chartW;
  const getY = (val) => padTop + chartH - (Math.min(100, Math.max(0, val)) / 100) * chartH;

  // 2. Draw X-axis date labels
  ctx.fillStyle = isDarkTrend ? '#CBD5E1' : '#475569';
  ctx.font = '500 11.5px Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'top';

  labels.forEach((lbl, idx) => {
    const x = getX(idx);
    ctx.fillText(lbl, x, padTop + chartH + 10);
  });

  // 3. Draw Average Dashed Line (Purple)
  if (avgScores && avgScores.length > 0) {
    ctx.beginPath();
    ctx.setLineDash([5, 5]);
    ctx.strokeStyle = '#A78BFA';
    ctx.lineWidth = 2;

    avgScores.forEach((val, idx) => {
      const x = getX(idx);
      const y = getY(val);
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.setLineDash([]);

    // Average dots
    ctx.fillStyle = '#C4B5FD';
    avgScores.forEach((val, idx) => {
      const x = getX(idx);
      const y = getY(val);
      ctx.beginPath();
      ctx.arc(x, y, 3, 0, Math.PI * 2);
      ctx.fill();
    });
  }

  // 4. Draw Your Score Solid Line (Blue)
  ctx.beginPath();
  ctx.strokeStyle = '#1677FF';
  ctx.lineWidth = 2.8;
  yourScores.forEach((val, idx) => {
    const x = getX(idx);
    const y = getY(val);
    if (idx === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  // Your Score points
  yourScores.forEach((val, idx) => {
    const x = getX(idx);
    const y = getY(val);
    ctx.beginPath();
    ctx.arc(x, y, 4.5, 0, Math.PI * 2);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();
    ctx.lineWidth = 2.5;
    ctx.strokeStyle = '#1677FF';
    ctx.stroke();
  });

  // Position callout badge over the last data point
  if (yourScores.length > 0) {
    const lastIdx = yourScores.length - 1;
    const lastX = getX(lastIdx);
    const lastY = getY(yourScores[lastIdx]);
    const badge = document.getElementById('trend-callout-badge');
    if (badge) {
      badge.style.display = 'inline-flex';
      badge.style.left = `${lastX - 24}px`;
      badge.style.top = `${lastY - 36}px`;
      badge.style.right = 'auto';
    }
  }

  ctx.restore();
}

/* ==========================================================================
   DOWNLOAD EXECUTIVE REPORT PDFS
   ========================================================================== */

async function downloadProfileReportPDF() {
  const btn = document.getElementById('btn-download-full-report');
  const originalHtml = btn ? btn.innerHTML : 'Download Full Report';
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '<span style="display:inline-block;animation:spin 1s linear infinite">⏳</span> <span>Generating Official PDF...</span>';
  }

  showToast('Generating comprehensive candidate analytics report with WeasyPrint...', 'info');

  try {
    let url = `${API_BASE_URL}/profile/pdf`;
    if (profileDateFilterDays) url += `?days=${profileDateFilterDays}`;

    const res = await fetch(url, {
      method: 'GET',
      headers: getAuthHeaders()
    });

    if (!res.ok) {
      throw new Error(`Server returned HTTP ${res.status}`);
    }

    const blob = await res.blob();
    const blobUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = blobUrl;
    const candidateName = (cachedAnalyticsData && cachedAnalyticsData.profile && cachedAnalyticsData.profile.name)
      || (currentUser && currentUser.full_name)
      || 'Candidate';
    const safeName = candidateName.replace(/[^a-zA-Z0-9_-]/g, '_');
    link.download = `AI_Interview_Profile_Analytics_${safeName}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => window.URL.revokeObjectURL(blobUrl), 10000);

    showToast('Official Profile & Analytics PDF downloaded successfully!', 'success');
  } catch (err) {
    console.warn('Backend WeasyPrint generation error, falling back to browser print:', err);
    showToast('WeasyPrint backend offline. Opening browser print view.', 'warning');
    window.print();
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = originalHtml;
    }
  }
}

async function downloadInterviewReportPDF(interviewId) {
  showToast(`Generating report for interview #${interviewId}...`, 'info');
  try {
    const res = await fetch(`${API_BASE_URL}/interviews/${interviewId}/pdf`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const blob = await res.blob();
    const blobUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = blobUrl;
    link.download = `AI_Interview_Assessment_Report_${interviewId}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => window.URL.revokeObjectURL(blobUrl), 10000);
    showToast(`Interview #${interviewId} PDF downloaded successfully!`, 'success');
  } catch (err) {
    console.error('Failed to download interview PDF:', err);
    showToast('PDF download failed. Please verify server connection.', 'error');
  }
}

/* ==========================================================================
   REAL API CONNECTION HEALTH MONITOR (DYNAMIC STATUS BADGE)
   ========================================================================== */

function initAPIHealthMonitor() {
  const badgeDot = document.getElementById('api-status-dot');
  const badgeText = document.getElementById('api-status-text');

  async function checkHealth() {
    try {
      const res = await fetch(`${API_BASE_URL}/health`, { method: 'GET', cache: 'no-cache' });
      if (res.ok || res.status === 200 || res.status === 307) {
        if (badgeDot) {
          badgeDot.classList.remove('status-offline');
          badgeDot.classList.add('pulsing');
        }
        if (badgeText) badgeText.textContent = 'API Connected';
      } else {
        throw new Error('Non-200 status');
      }
    } catch (e) {
      if (badgeDot) {
        badgeDot.classList.remove('pulsing');
        badgeDot.classList.add('status-offline');
      }
      if (badgeText) badgeText.textContent = 'API Reconnecting';
    }
  }

  // Run immediately and every 12 seconds
  checkHealth();
  setInterval(checkHealth, 12000);
}

// Start API Health monitor on initial load
document.addEventListener('DOMContentLoaded', () => {
  initAPIHealthMonitor();
});


/* ==========================================================================
   LEGAL MODALS & FEATURE CTA WIREUP
   ========================================================================== */

function initLegalModals() {
  const privacyModal = document.getElementById('privacy-modal');
  const termsModal = document.getElementById('terms-modal');
  
  // Privacy Links
  document.querySelectorAll('.policy-privacy-link').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      if (privacyModal) privacyModal.classList.remove('hidden');
    });
  });

  const privacyClose = document.getElementById('privacy-modal-close');
  if (privacyClose) privacyClose.onclick = () => { if (privacyModal) privacyModal.classList.add('hidden'); };
  const privacyAgree = document.getElementById('btn-privacy-agree');
  if (privacyAgree) privacyAgree.onclick = () => { if (privacyModal) privacyModal.classList.add('hidden'); };

  // Terms Links
  document.querySelectorAll('.policy-terms-link').forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      if (termsModal) termsModal.classList.remove('hidden');
    });
  });

  const termsClose = document.getElementById('terms-modal-close');
  if (termsClose) termsClose.onclick = () => { if (termsModal) termsModal.classList.add('hidden'); };
  const termsAgree = document.getElementById('btn-terms-agree');
  if (termsAgree) termsAgree.onclick = () => { if (termsModal) termsModal.classList.add('hidden'); };

  // Setup footer login link
  const setupFooterLogin = document.getElementById('setup-footer-login-link');
  if (setupFooterLogin) {
    setupFooterLogin.onclick = (e) => {
      e.preventDefault();
      showAuthModal('login');
    };
  }

  // Feature circular arrow buttons
  document.querySelectorAll('.feat-circle-arrow').forEach(btn => {
    btn.onclick = (e) => {
      e.preventDefault();
      handleStartInterviewClick();
    };
  });
}

/* ==========================================================================
   ADMIN PANEL MODULE (ROLE-BASED GOVERNANCE, AUDITS & ML SYSTEM TELEMETRY)
   ========================================================================== */

let adminActiveTab = 'overview';
let adminStatsData = {};

let adminUsersCurrentPage = 1;
let adminUsersSearchQuery = '';
let adminUsersRoleFilter = 'all';
let adminUsersStatusFilter = 'all';
let adminUsersTotalCount = 0;
let adminUsersHideTest = false;
let adminUsersCachedList = [];

let adminDashStartDate = '';
let adminDashEndDate = '';
let adminDashCharts = {};

let adminInvCurrentPage = 1;
let adminInvSearchQuery = '';
let adminInvRoleFilter = 'All';
let adminInvTypeFilter = 'All';
let adminInvDiffFilter = 'All';
let adminInvStatusFilter = 'all';
let adminInvStartDate = '';
let adminInvEndDate = '';
let adminInvTotalCount = 0;
let adminInvCachedList = [];
let adminMlPollTimer = null;

let adminQCurrentPage = 1;
let adminQSearchQuery = '';
let adminQCategoryFilter = 'All';
let adminQRoleFilter = 'All';
let adminQDiffFilter = 'All';
let adminQActiveOnly = true;
let adminQTotalCount = 0;

let adminPendingDeleteAction = null;
let adminPendingRoleAction = null;
let adminScoreChartInstance = null;
let adminRoleChartInstance = null;
let adminCurrentInspectedSessionId = null;
let adminSearchDebounceTimer = null;

function initAdminPage() {
  if (!currentUser || !currentUser.is_admin) {
    showToast('Unauthorized: Administrator privileges required.', 'error');
    navigateToView('dashboard');
    return;
  }

  // Ensure body has in-admin class
  document.body.classList.add('in-admin');

  // Load saved sidebar state
  const isCollapsed = localStorage.getItem('admin_sidebar_collapsed') === 'true';
  if (isCollapsed) {
    document.body.classList.add('admin-sidebar-collapsed');
  } else {
    document.body.classList.remove('admin-sidebar-collapsed');
  }

  // Populate sidebar user card
  updateAdminSidebarUserCard();

  // Determine active tab from URL path or search param
  const currentPath = window.location.pathname.toLowerCase();
  const urlParams = new URLSearchParams(window.location.search);
  const tabParam = urlParams.get('tab');

  let targetTab = 'overview';
  if (tabParam && ['overview', 'users', 'interviews', 'questions', 'ml-models', 'skills-roles', 'settings', 'audit-log'].includes(tabParam)) {
    targetTab = tabParam;
  } else if (currentPath.includes('/admin/candidates')) {
    targetTab = 'users';
  } else if (currentPath.includes('/admin/interviews')) {
    targetTab = 'interviews';
  } else if (currentPath.includes('/admin/questions')) {
    targetTab = 'questions';
  } else if (currentPath.includes('/admin/ml-models')) {
    targetTab = 'ml-models';
  } else if (currentPath.includes('/admin/skills-roles')) {
    targetTab = 'skills-roles';
  } else if (currentPath.includes('/admin/settings')) {
    targetTab = 'settings';
  } else if (currentPath.includes('/admin/audit-log')) {
    targetTab = 'audit-log';
  }

  switchAdminTab(targetTab, false);
  initAdminDashboardDateDefaults();

  // Load real MySQL tab datasets
  loadAdminDashboard(false);
  loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
  loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
  loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
  loadAdminMlModels();
  loadAdminSkillsRoles();
  loadAdminSettings();
  loadAdminAuditLogs(1);

  setupAdminEventListeners();
}

function updateAdminSidebarUserCard() {
  if (!currentUser) return;
  const avatarEl = document.getElementById('admin-sidebar-user-avatar');
  const nameEl = document.getElementById('admin-sidebar-user-name');
  const emailEl = document.getElementById('admin-sidebar-user-email');

  const fullName = currentUser.full_name || currentUser.name || 'Administrator';
  const email = currentUser.email || 'admin@platform.ai';

  if (avatarEl) {
    const initials = fullName.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || 'AD';
    avatarEl.textContent = initials;
  }
  if (nameEl) nameEl.textContent = fullName;
  if (emailEl) emailEl.textContent = email;
}

const ADMIN_TAB_META = {
  'overview': { title: 'Dashboard & Analytics', path: '/admin' },
  'users': { title: 'Users Management', path: '/admin/candidates' },
  'interviews': { title: 'Interview Sessions', path: '/admin/interviews' },
  'questions': { title: 'Question Bank', path: '/admin/questions' },
  'question-health': { title: 'Question-Bank Health', path: '/admin/question-health' },
  'ml-models': { title: 'ML Models', path: '/admin/ml-models' },
  'skills-roles': { title: 'Skills & Roles', path: '/admin/skills-roles' },
  'settings': { title: 'Settings', path: '/admin/settings' },
  'audit-log': { title: 'Audit Log', path: '/admin/audit-log' }
};

function switchAdminTab(tabName, pushState = true) {
  adminActiveTab = tabName;
  const tabs = ['overview', 'users', 'interviews', 'questions', 'question-health', 'ml-models', 'skills-roles', 'settings', 'audit-log'];

  tabs.forEach(t => {
    const btn = document.getElementById(`admin-tab-${t}-btn`);
    const panel = document.getElementById(`admin-panel-${t}`);
    if (btn) {
      if (t === tabName) btn.classList.add('active');
      else btn.classList.remove('active');
    }
    if (panel) {
      if (t === tabName) panel.classList.remove('hidden');
      else panel.classList.add('hidden');
    }
  });

  // Update Topbar Breadcrumb
  const breadcrumbEl = document.getElementById('admin-breadcrumb-current');
  const meta = ADMIN_TAB_META[tabName] || { title: 'Overview & Analytics', path: '/admin' };
  if (breadcrumbEl) breadcrumbEl.textContent = meta.title;

  // Update Topbar Contextual Actions
  updateAdminTopbarActions(tabName);

  // Sync URL pushState
  if (pushState && window.history && window.history.pushState) {
    try {
      const targetPath = meta.path;
      if (window.location.pathname !== targetPath) {
        window.history.pushState({ view: 'admin', tab: tabName }, '', targetPath);
      }
    } catch (e) {
      console.debug('Admin pushState error:', e);
    }
  }

  // Close mobile sidebar if open
  document.body.classList.remove('admin-sidebar-open');

  if (tabName === 'overview') {
    loadAdminDashboard(false);
  } else if (tabName === 'question-health') {
    loadAdminQuestionHealth();
  } else if (tabName === 'ml-models') {
    loadAdminMlModels();
  } else if (tabName === 'skills-roles') {
    loadAdminSkillsRoles();
  } else if (tabName === 'settings') {
    loadAdminSettings();
  } else if (tabName === 'audit-log') {
    loadAdminAuditLogs(adminAuditCurrentPage || 1);
  }
}

function updateAdminTopbarActions(tabName) {
  const container = document.getElementById('admin-topbar-actions');
  if (!container) return;

  if (tabName === 'questions') {
    container.innerHTML = `
      <button class="btn btn-secondary btn-sm" id="btn-admin-topbar-export-q" title="Export filtered questions as CSV">
        <span>Export CSV</span>
      </button>
      <button class="btn btn-primary btn-sm" id="btn-admin-topbar-add-q">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
        <span>Add Question</span>
      </button>
      <button class="btn btn-secondary btn-sm" id="btn-admin-refresh" title="Refresh metrics and datasets">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
        <span>Refresh</span>
      </button>
    `;
    const addBtn = document.getElementById('btn-admin-topbar-add-q');
    if (addBtn) addBtn.onclick = () => openAdminQuestionModal();
    const expQBtn = document.getElementById('btn-admin-topbar-export-q');
    if (expQBtn) expQBtn.onclick = () => { window.open(`${API_BASE_URL}/admin/questions/export`, '_blank'); };
  } else if (tabName === 'users') {
    container.innerHTML = `
      <button class="btn btn-secondary btn-sm" id="btn-admin-topbar-export-users" title="Export candidates as CSV">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        <span>Export CSV</span>
      </button>
      <button class="btn btn-secondary btn-sm" id="btn-admin-refresh" title="Refresh metrics and datasets">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
        <span>Refresh</span>
      </button>
    `;
    const expBtn = document.getElementById('btn-admin-topbar-export-users');
    if (expBtn) expBtn.onclick = () => exportAdminUsersCSV();
  } else if (tabName === 'interviews') {
    container.innerHTML = `
      <button class="btn btn-secondary btn-sm" id="btn-admin-topbar-export-inv" title="Export sessions as CSV">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        <span>Export CSV</span>
      </button>
      <button class="btn btn-secondary btn-sm" id="btn-admin-refresh" title="Refresh metrics and datasets">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
        <span>Refresh</span>
      </button>
    `;
    const expBtn = document.getElementById('btn-admin-topbar-export-inv');
    if (expBtn) expBtn.onclick = () => exportAdminInterviewsCSV();
  } else {
    container.innerHTML = `
      <button class="btn btn-secondary btn-sm" id="btn-admin-refresh" title="Refresh metrics and datasets">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
        <span>Refresh</span>
      </button>
    `;
  }

  // Re-bind refresh button
  const refreshBtn = document.getElementById('btn-admin-refresh');
  if (refreshBtn) refreshBtn.onclick = () => triggerAdminRefresh();
}

function triggerAdminRefresh() {
  loadAdminDashboard(true);
  if (adminActiveTab === 'users') loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
  else if (adminActiveTab === 'interviews') loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
  else if (adminActiveTab === 'questions') loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
  else if (adminActiveTab === 'ml-models') loadAdminMlModels();
  else if (adminActiveTab === 'skills-roles') loadAdminSkillsRoles();
  else if (adminActiveTab === 'settings') loadAdminSettings();
  else if (adminActiveTab === 'audit-log') loadAdminAuditLogs(adminAuditCurrentPage || 1);
  showToast('Admin data & metrics refreshed from MySQL database.', 'success');
}

function setupAdminEventListeners() {
  // Global refresh & navigation
  const refreshBtn = document.getElementById('btn-admin-refresh');
  if (refreshBtn) refreshBtn.onclick = () => triggerAdminRefresh();

  const backDashBtn = document.getElementById('btn-admin-back-dash');
  if (backDashBtn) backDashBtn.onclick = () => navigateToView('dashboard');

  // Sidebar Desktop Collapse Toggle
  const toggleDesktop = document.getElementById('admin-sidebar-toggle-desktop');
  if (toggleDesktop) {
    toggleDesktop.onclick = () => {
      const willCollapse = !document.body.classList.contains('admin-sidebar-collapsed');
      if (willCollapse) {
        document.body.classList.add('admin-sidebar-collapsed');
      } else {
        document.body.classList.remove('admin-sidebar-collapsed');
      }
      localStorage.setItem('admin_sidebar_collapsed', willCollapse ? 'true' : 'false');
    };
  }

  // Sidebar Mobile Drawer Toggle & Close
  const toggleMobile = document.getElementById('admin-sidebar-toggle-mobile');
  const closeMobile = document.getElementById('admin-sidebar-close');
  const backdropMobile = document.getElementById('admin-sidebar-backdrop');
  if (toggleMobile) toggleMobile.onclick = () => document.body.classList.add('admin-sidebar-open');
  if (closeMobile) closeMobile.onclick = () => document.body.classList.remove('admin-sidebar-open');
  if (backdropMobile) backdropMobile.onclick = () => document.body.classList.remove('admin-sidebar-open');

  // Sidebar Logout (theme toggle is already bound once in initTheme)
  const adminLogoutBtn = document.getElementById('admin-logout-btn');
  if (adminLogoutBtn) {
    adminLogoutBtn.onclick = () => {
      if (typeof handleLogout === 'function') handleLogout();
    };
  }

  // Tab Navigation Buttons
  ['overview', 'users', 'interviews', 'questions', 'ml-models', 'skills-roles', 'settings', 'audit-log'].forEach(tabName => {
    const btn = document.getElementById(`admin-tab-${tabName}-btn`);
    if (btn) btn.onclick = () => switchAdminTab(tabName, true);
  });

  const retrainBtn = document.getElementById('btn-admin-ml-retrain');
  if (retrainBtn) retrainBtn.onclick = () => triggerAdminMlRetrain();

  const createSkillBtn = document.getElementById('btn-admin-create-skill');
  if (createSkillBtn) createSkillBtn.onclick = () => createAdminSkillFromForm();
  const createRoleBtn = document.getElementById('btn-admin-create-role');
  if (createRoleBtn) createRoleBtn.onclick = () => createAdminRoleFromForm();
  const srSyncBtn = document.getElementById('btn-admin-sr-sync-yaml');
  if (srSyncBtn) srSyncBtn.onclick = () => syncSkillsRolesFromYaml();
  const srExpBtn = document.getElementById('btn-admin-sr-export-yaml');
  if (srExpBtn) srExpBtn.onclick = () => exportSkillsRolesYaml();

  const saveSettingsBtn = document.getElementById('btn-admin-save-settings');
  if (saveSettingsBtn) saveSettingsBtn.onclick = () => saveAdminSettingsToDb();
  const expSettingsBtn = document.getElementById('btn-admin-settings-export-yaml');
  if (expSettingsBtn) expSettingsBtn.onclick = () => exportAdminSettingsYaml();
  ['wt-tech-tfidf', 'wt-tech-kw', 'wt-tech-len', 'wt-beh-tfidf', 'wt-beh-kw', 'wt-beh-len', 'wt-beh-star'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('input', _recomputeAdminWeightBadges);
  });

  const auditFilterBtn = document.getElementById('btn-admin-audit-filter');
  if (auditFilterBtn) auditFilterBtn.onclick = () => loadAdminAuditLogs(1);
  const auditClearBtn = document.getElementById('btn-admin-audit-clear');
  if (auditClearBtn) {
    auditClearBtn.onclick = () => {
      const admEl = document.getElementById('admin-audit-admin-filter');
      const actEl = document.getElementById('admin-audit-action-filter');
      const entEl = document.getElementById('admin-audit-entity-filter');
      const sdEl = document.getElementById('admin-audit-start-date');
      const edEl = document.getElementById('admin-audit-end-date');
      if (admEl) admEl.value = '';
      if (actEl) actEl.value = 'All';
      if (entEl) entEl.value = 'All';
      if (sdEl) sdEl.value = '';
      if (edEl) edEl.value = '';
      loadAdminAuditLogs(1);
    };
  }
  const auditSearchInput = document.getElementById('admin-audit-admin-filter');
  if (auditSearchInput) {
    auditSearchInput.onkeydown = (e) => {
      if (e.key === 'Enter') loadAdminAuditLogs(1);
    };
  }
  const auditPrevBtn = document.getElementById('btn-admin-audit-prev');
  if (auditPrevBtn) auditPrevBtn.onclick = () => { if (adminAuditCurrentPage > 1) loadAdminAuditLogs(adminAuditCurrentPage - 1); };
  const auditNextBtn = document.getElementById('btn-admin-audit-next');
  if (auditNextBtn) auditNextBtn.onclick = () => loadAdminAuditLogs(adminAuditCurrentPage + 1);
  const auditModalClose = document.getElementById('btn-audit-modal-close');
  const auditModalDone = document.getElementById('btn-audit-modal-done');
  const auditModalBackdrop = document.getElementById('admin-audit-detail-modal');
  if (auditModalClose) auditModalClose.onclick = () => closeAuditDetailModal();
  if (auditModalDone) auditModalDone.onclick = () => closeAuditDetailModal();
  if (auditModalBackdrop) {
    auditModalBackdrop.onclick = (e) => {
      if (e.target === auditModalBackdrop) closeAuditDetailModal();
    };
  }

  // Dashboard Date Range & Refresh Listeners
  const dashApplyBtn = document.getElementById('btn-admin-dash-apply');
  const dashBypassBtn = document.getElementById('btn-admin-dash-bypass');
  const dashRetryBtn = document.getElementById('btn-admin-dash-retry');
  if (dashApplyBtn) {
    dashApplyBtn.onclick = () => {
      const sEl = document.getElementById('admin-dash-start');
      const eEl = document.getElementById('admin-dash-end');
      adminDashStartDate = sEl ? sEl.value : '';
      adminDashEndDate = eEl ? eEl.value : '';
      loadAdminDashboard(false);
    };
  }
  if (dashBypassBtn) dashBypassBtn.onclick = () => loadAdminDashboard(true);
  if (dashRetryBtn) dashRetryBtn.onclick = () => loadAdminDashboard(true);
  document.querySelectorAll('.admin-dash-preset').forEach(btn => {
    btn.onclick = () => {
      const days = parseInt(btn.getAttribute('data-days') || '30', 10);
      const end = new Date();
      const start = new Date();
      if (days >= 3650) {
        start.setFullYear(2020, 0, 1);
      } else {
        start.setDate(end.getDate() - Math.max(0, days - 1));
      }
      adminDashStartDate = start.toISOString().slice(0, 10);
      adminDashEndDate = end.toISOString().slice(0, 10);
      const sEl = document.getElementById('admin-dash-start');
      const eEl = document.getElementById('admin-dash-end');
      if (sEl) sEl.value = adminDashStartDate;
      if (eEl) eEl.value = adminDashEndDate;
      loadAdminDashboard(false);
    };
  });

  // Candidate Management Search, Role/Status Filters, Hide Test Accounts & Pagination
  const searchUsersInput = document.getElementById('admin-users-search-input');
  const searchUsersBtn = document.getElementById('btn-admin-search-users');
  const clearUsersBtn = document.getElementById('btn-admin-clear-users');
  const prevUsersBtn = document.getElementById('btn-admin-users-prev');
  const nextUsersBtn = document.getElementById('btn-admin-users-next');
  const hideTestUsersCb = document.getElementById('admin-users-hide-test');
  const roleUsersSelect = document.getElementById('admin-users-role-filter');
  const statusUsersSelect = document.getElementById('admin-users-status-filter');
  const exportUsersBtn = document.getElementById('btn-admin-export-users');

  if (hideTestUsersCb) {
    hideTestUsersCb.onchange = () => {
      adminUsersHideTest = hideTestUsersCb.checked;
      adminUsersCurrentPage = 1;
      loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
    };
  }
  if (roleUsersSelect) {
    roleUsersSelect.onchange = () => {
      adminUsersRoleFilter = roleUsersSelect.value || 'all';
      adminUsersCurrentPage = 1;
      loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
    };
  }
  if (statusUsersSelect) {
    statusUsersSelect.onchange = () => {
      adminUsersStatusFilter = statusUsersSelect.value || 'all';
      adminUsersCurrentPage = 1;
      loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
    };
  }

  if (exportUsersBtn) {
    exportUsersBtn.onclick = () => exportAdminUsersCSV();
  }

  if (searchUsersBtn && searchUsersInput) {
    const doSearchUsers = () => {
      adminUsersSearchQuery = searchUsersInput.value.trim();
      adminUsersCurrentPage = 1;
      loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
    };
    searchUsersBtn.onclick = doSearchUsers;
    searchUsersInput.onkeydown = (e) => { if (e.key === 'Enter') doSearchUsers(); };

    // Debounced search (300ms)
    searchUsersInput.oninput = () => {
      clearTimeout(adminSearchDebounceTimer);
      adminSearchDebounceTimer = setTimeout(() => {
        adminUsersSearchQuery = searchUsersInput.value.trim();
        adminUsersCurrentPage = 1;
        loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
      }, 350);
    };
  }

  if (clearUsersBtn && searchUsersInput) {
    clearUsersBtn.onclick = () => {
      searchUsersInput.value = '';
      adminUsersSearchQuery = '';
      adminUsersRoleFilter = 'all';
      adminUsersStatusFilter = 'all';
      adminUsersHideTest = false;
      if (roleUsersSelect) roleUsersSelect.value = 'all';
      if (statusUsersSelect) statusUsersSelect.value = 'all';
      if (hideTestUsersCb) hideTestUsersCb.checked = false;
      adminUsersCurrentPage = 1;
      loadAdminUsers(adminUsersCurrentPage, '');
    };
  }

  if (prevUsersBtn) {
    prevUsersBtn.onclick = () => {
      if (adminUsersCurrentPage > 1) {
        adminUsersCurrentPage--;
        loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
      }
    };
  }

  if (nextUsersBtn) {
    nextUsersBtn.onclick = () => {
      const maxPages = Math.ceil(adminUsersTotalCount / 10) || 1;
      if (adminUsersCurrentPage < maxPages) {
        adminUsersCurrentPage++;
        loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
      }
    };
  }

  // Interview Records Search, Role/Type/Difficulty/Status/Date Filters, Export & Pagination
  const searchInvInput = document.getElementById('admin-inv-search-input');
  const filterInvRole = document.getElementById('admin-inv-role-filter');
  const filterInvType = document.getElementById('admin-inv-type-filter');
  const filterInvDiff = document.getElementById('admin-inv-diff-filter');
  const filterInvStatus = document.getElementById('admin-inv-status-filter');
  const filterInvStart = document.getElementById('admin-inv-start-date');
  const filterInvEnd = document.getElementById('admin-inv-end-date');
  const searchInvBtn = document.getElementById('btn-admin-search-inv');
  const prevInvBtn = document.getElementById('btn-admin-inv-prev');
  const nextInvBtn = document.getElementById('btn-admin-inv-next');
  const exportInvBtn = document.getElementById('btn-admin-export-inv');

  if (exportInvBtn) {
    exportInvBtn.onclick = () => exportAdminInterviewsCSV();
  }

  if (searchInvBtn && searchInvInput && filterInvRole) {
    const doFilterInv = () => {
      adminInvSearchQuery = searchInvInput.value.trim();
      adminInvRoleFilter = filterInvRole.value;
      adminInvTypeFilter = filterInvType ? filterInvType.value : 'All';
      adminInvDiffFilter = filterInvDiff ? filterInvDiff.value : 'All';
      adminInvStatusFilter = filterInvStatus ? filterInvStatus.value : 'all';
      adminInvStartDate = filterInvStart ? filterInvStart.value : '';
      adminInvEndDate = filterInvEnd ? filterInvEnd.value : '';
      adminInvCurrentPage = 1;
      loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
    };
    searchInvBtn.onclick = doFilterInv;
    filterInvRole.onchange = doFilterInv;
    if (filterInvType) filterInvType.onchange = doFilterInv;
    if (filterInvDiff) filterInvDiff.onchange = doFilterInv;
    if (filterInvStatus) filterInvStatus.onchange = doFilterInv;
    searchInvInput.onkeydown = (e) => { if (e.key === 'Enter') doFilterInv(); };
  }

  if (prevInvBtn) {
    prevInvBtn.onclick = () => {
      if (adminInvCurrentPage > 1) {
        adminInvCurrentPage--;
        loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
      }
    };
  }

  if (nextInvBtn) {
    nextInvBtn.onclick = () => {
      const maxPages = Math.ceil(adminInvTotalCount / 10) || 1;
      if (adminInvCurrentPage < maxPages) {
        adminInvCurrentPage++;
        loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
      }
    };
  }

  // Question Bank Filter & Actions
  const searchQInput = document.getElementById('admin-q-search-input');
  const filterQCat = document.getElementById('admin-q-category-filter');
  const filterQRole = document.getElementById('admin-q-role-filter');
  const filterQDiff = document.getElementById('admin-q-diff-filter');
  const filterQActive = document.getElementById('admin-q-active-only');
  const searchQBtn = document.getElementById('btn-admin-search-questions');
  const addQBtn = document.getElementById('btn-admin-add-question');
  const prevQBtn = document.getElementById('btn-admin-q-prev');
  const nextQBtn = document.getElementById('btn-admin-q-next');

  if (searchQBtn && searchQInput) {
    const doFilterQuestions = () => {
      adminQSearchQuery = searchQInput.value.trim();
      adminQCategoryFilter = filterQCat ? filterQCat.value : 'All';
      adminQRoleFilter = filterQRole ? filterQRole.value : 'All';
      adminQDiffFilter = filterQDiff ? filterQDiff.value : 'All';
      adminQActiveOnly = filterQActive ? filterQActive.checked : false;
      adminQCurrentPage = 1;
      loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
    };
    searchQBtn.onclick = doFilterQuestions;
    if (filterQCat) filterQCat.onchange = doFilterQuestions;
    if (filterQRole) filterQRole.onchange = doFilterQuestions;
    if (filterQDiff) filterQDiff.onchange = doFilterQuestions;
    if (filterQActive) filterQActive.onchange = doFilterQuestions;
    searchQInput.onkeydown = (e) => { if (e.key === 'Enter') doFilterQuestions(); };
  }

  if (addQBtn) addQBtn.onclick = () => openAdminQuestionModal();

  if (prevQBtn) {
    prevQBtn.onclick = () => {
      if (adminQCurrentPage > 1) {
        adminQCurrentPage--;
        loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
      }
    };
  }

  if (nextQBtn) {
    nextQBtn.onclick = () => {
      const maxPages = Math.ceil(adminQTotalCount / 15) || 1;
      if (adminQCurrentPage < maxPages) {
        adminQCurrentPage++;
        loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
      }
    };
  }

  // Question Form Submission & Modal
  const formQuestion = document.getElementById('form-admin-question');
  if (formQuestion) formQuestion.onsubmit = (e) => saveAdminQuestion(e);

  const cancelQBtn = document.getElementById('btn-admin-cancel-question');
  const closeQModalBtn = document.getElementById('modal-admin-question-close');
  if (cancelQBtn) cancelQBtn.onclick = () => closeAdminQuestionModal();
  if (closeQModalBtn) closeQModalBtn.onclick = () => closeAdminQuestionModal();

  // Slide-Over Inspect Session Drawer controls
  const drawerCloseBtn = document.getElementById('admin-drawer-close');
  const drawerCloseBtnBottom = document.getElementById('btn-admin-drawer-close');
  const drawerBackdrop = document.getElementById('admin-drawer-backdrop');
  const drawerPdfBtn = document.getElementById('btn-admin-drawer-pdf');
  if (drawerCloseBtn) drawerCloseBtn.onclick = () => closeAdminSessionDrawer();
  if (drawerCloseBtnBottom) drawerCloseBtnBottom.onclick = () => closeAdminSessionDrawer();
  if (drawerBackdrop) drawerBackdrop.onclick = () => closeAdminSessionDrawer();
  if (drawerPdfBtn) {
    drawerPdfBtn.onclick = () => {
      if (adminCurrentInspectedSessionId) downloadInterviewReportPDF(adminCurrentInspectedSessionId);
    };
  }

  // Legacy Session Audit Modal (fallback sync)
  const closeAuditModalBtn = document.getElementById('modal-admin-session-close');
  const closeAuditBottomBtn = document.getElementById('btn-admin-modal-session-close');
  const pdfAuditBtn = document.getElementById('btn-admin-modal-session-pdf');
  if (closeAuditModalBtn) closeAuditModalBtn.onclick = () => closeAdminSessionDetailModal();
  if (closeAuditBottomBtn) closeAuditBottomBtn.onclick = () => closeAdminSessionDetailModal();
  if (pdfAuditBtn) {
    pdfAuditBtn.onclick = () => {
      if (adminCurrentInspectedSessionId) downloadInterviewReportPDF(adminCurrentInspectedSessionId);
    };
  }

  // Candidate Dossier Modal
  const closeUserModalBtn = document.getElementById('modal-admin-user-close');
  const closeUserBottomBtn = document.getElementById('btn-admin-user-modal-close-bottom');
  if (closeUserModalBtn) closeUserModalBtn.onclick = () => closeAdminUserModal();
  if (closeUserBottomBtn) closeUserBottomBtn.onclick = () => closeAdminUserModal();

  // Type-To-Confirm User Delete Modal
  const userDelModal = document.getElementById('admin-user-delete-modal');
  const userDelClose = document.getElementById('admin-user-delete-modal-close');
  const userDelCancel = document.getElementById('btn-admin-cancel-user-delete');
  const userDelInput = document.getElementById('admin-user-delete-confirm-input');
  const userDelConfirmBtn = document.getElementById('btn-admin-confirm-user-delete');
  const targetEmailEl = document.getElementById('admin-user-delete-email-target');

  const closeUserDeleteModal = () => {
    if (userDelModal) userDelModal.classList.add('hidden');
    if (userDelInput) userDelInput.value = '';
    if (userDelConfirmBtn) userDelConfirmBtn.disabled = true;
    adminPendingDeleteAction = null;
  };
  if (userDelClose) userDelClose.onclick = closeUserDeleteModal;
  if (userDelCancel) userDelCancel.onclick = closeUserDeleteModal;

  if (userDelInput && userDelConfirmBtn && targetEmailEl) {
    userDelInput.oninput = () => {
      const targetEmail = targetEmailEl.textContent.trim().toLowerCase();
      const typed = userDelInput.value.trim().toLowerCase();
      userDelConfirmBtn.disabled = (typed !== targetEmail);
    };
  }
  if (userDelConfirmBtn) {
    userDelConfirmBtn.onclick = async () => {
      if (typeof adminPendingDeleteAction === 'function') {
        userDelConfirmBtn.disabled = true;
        userDelConfirmBtn.textContent = 'Deleting...';
        try {
          await adminPendingDeleteAction();
        } finally {
          userDelConfirmBtn.disabled = false;
          userDelConfirmBtn.textContent = 'Delete Permanently';
          closeUserDeleteModal();
        }
      }
    };
  }

  // Role Change Confirmation Modal
  const roleModal = document.getElementById('admin-role-change-modal');
  const roleClose = document.getElementById('admin-role-change-modal-close');
  const roleCancel = document.getElementById('btn-admin-cancel-role-change');
  const roleConfirmBtn = document.getElementById('btn-admin-confirm-role-change');

  const closeRoleModal = () => {
    if (roleModal) roleModal.classList.add('hidden');
    adminPendingRoleAction = null;
  };
  if (roleClose) roleClose.onclick = closeRoleModal;
  if (roleCancel) roleCancel.onclick = closeRoleModal;
  if (roleConfirmBtn) {
    roleConfirmBtn.onclick = async () => {
      if (typeof adminPendingRoleAction === 'function') {
        roleConfirmBtn.disabled = true;
        roleConfirmBtn.textContent = 'Updating...';
        try {
          await adminPendingRoleAction();
        } finally {
          roleConfirmBtn.disabled = false;
          roleConfirmBtn.textContent = 'Confirm Role Change';
          closeRoleModal();
        }
      }
    };
  }

  // Generic Delete Modal (sessions, questions)
  const modalClose = document.getElementById('admin-delete-modal-close');
  const cancelBtn = document.getElementById('btn-admin-cancel-delete');
  const confirmBtn = document.getElementById('btn-admin-confirm-delete');
  const deleteModal = document.getElementById('admin-delete-modal');

  const closeDeleteModal = () => {
    if (deleteModal) deleteModal.classList.add('hidden');
    adminPendingDeleteAction = null;
  };
  if (modalClose) modalClose.onclick = closeDeleteModal;
  if (cancelBtn) cancelBtn.onclick = closeDeleteModal;
  if (confirmBtn) {
    confirmBtn.onclick = async () => {
      if (typeof adminPendingDeleteAction === 'function') {
        confirmBtn.disabled = true;
        confirmBtn.textContent = 'Deleting...';
        try {
          await adminPendingDeleteAction();
        } finally {
          confirmBtn.disabled = false;
          confirmBtn.textContent = 'Delete Permanently';
          closeDeleteModal();
        }
      }
    };
  }

  // Global Keyboard Shortcuts (Esc to close, / to search)
  document.addEventListener('keydown', (e) => {
    if (!document.body.classList.contains('in-admin')) return;

    if (e.key === 'Escape') {
      closeAdminSessionDrawer();
      closeDeleteModal();
      closeUserDeleteModal();
      closeRoleModal();
      closeAdminQuestionModal();
      closeAdminUserModal();
      document.body.classList.remove('admin-sidebar-open');
    }

    if (e.key === '/' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
      e.preventDefault();
      if (adminActiveTab === 'users') {
        const inp = document.getElementById('admin-users-search-input');
        if (inp) inp.focus();
      } else if (adminActiveTab === 'interviews') {
        const inp = document.getElementById('admin-inv-search-input');
        if (inp) inp.focus();
      } else if (adminActiveTab === 'questions') {
        const inp = document.getElementById('admin-q-search-input');
        if (inp) inp.focus();
      }
    }
  });
}

function initAdminDashboardDateDefaults() {
  const sEl = document.getElementById('admin-dash-start');
  const eEl = document.getElementById('admin-dash-end');
  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - 29);
  if (!adminDashEndDate) adminDashEndDate = end.toISOString().slice(0, 10);
  if (!adminDashStartDate) adminDashStartDate = start.toISOString().slice(0, 10);
  if (sEl && !sEl.value) sEl.value = adminDashStartDate;
  if (eEl && !eEl.value) eEl.value = adminDashEndDate;
}

function _destroyAdminChart(key) {
  if (adminDashCharts[key]) {
    try { adminDashCharts[key].destroy(); } catch (e) {}
    delete adminDashCharts[key];
  }
}

function _renderSingleChart(wrapId, canvasId, key, config, emptyMsg) {
  const wrap = document.getElementById(wrapId);
  if (!wrap) return;
  _destroyAdminChart(key);

  const labels = config?.data?.labels || [];
  const oldEmpty = wrap.querySelector('.chart-empty-msg');
  if (oldEmpty) oldEmpty.remove();

  let canvas = document.getElementById(canvasId);
  if (!labels.length || typeof Chart === 'undefined') {
    if (canvas) canvas.style.display = 'none';
    const msg = document.createElement('div');
    msg.className = 'chart-empty-msg';
    msg.textContent = emptyMsg || 'No data recorded in this date range.';
    wrap.appendChild(msg);
    return;
  }

  if (canvas) {
    canvas.style.display = 'block';
    const ctx = canvas.getContext('2d');
    adminDashCharts[key] = new Chart(ctx, config);
  }
}

async function loadAdminDashboard(forceRefresh = false) {
  const loadingEl = document.getElementById('admin-dash-loading');
  const errEl = document.getElementById('admin-dash-error');
  const errTextEl = document.getElementById('admin-dash-error-text');
  const emptyEl = document.getElementById('admin-dash-empty');
  const cacheBadge = document.getElementById('admin-dash-cache-badge');

  if (loadingEl) loadingEl.classList.remove('hidden');
  if (errEl) errEl.classList.add('hidden');
  if (emptyEl) emptyEl.classList.add('hidden');

  try {
    const params = new URLSearchParams();
    if (adminDashStartDate) params.append('start_date', adminDashStartDate);
    if (adminDashEndDate) params.append('end_date', adminDashEndDate);
    if (forceRefresh) params.append('refresh', 'true');

    const res = await fetch(`${API_BASE_URL}/admin/dashboard?${params.toString()}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      if (res.status === 403) {
        showToast('Administrator access required.', 'error');
        navigateToView('dashboard');
        return;
      }
      const errBody = await res.json().catch(() => ({}));
      throw new Error(errBody.detail || `Dashboard request failed (HTTP ${res.status})`);
    }

    const data = await res.json();
    const k = data.kpis || {};
    adminStatsData = {
      total_users: k.total_users ?? 0,
      total_interviews: k.total_sessions ?? 0,
      active_questions_count: k.total_questions ?? 0,
      average_score: k.average_score
    };

    const elUsers = document.getElementById('admin-stat-users');
    const elActUsers = document.getElementById('admin-stat-active-users');
    const elSess = document.getElementById('admin-stat-interviews');
    const elComp = document.getElementById('admin-stat-completed');
    const elAvg = document.getElementById('admin-stat-avg-score');
    const elScoredHint = document.getElementById('admin-stat-scored-hint');
    const elQs = document.getElementById('admin-stat-questions');
    const elQsSub = document.getElementById('admin-stat-questions-sub');

    if (elUsers) elUsers.textContent = (k.total_users ?? 0).toLocaleString();
    if (elActUsers) elActUsers.textContent = (k.active_users_30d ?? 0).toLocaleString();
    if (elSess) elSess.textContent = (k.total_sessions ?? 0).toLocaleString();
    if (elComp) elComp.textContent = (k.completed_sessions ?? 0).toLocaleString();
    if (elAvg) elAvg.textContent = k.average_score != null ? `${Number(k.average_score).toFixed(1)}%` : '--';
    if (elScoredHint) elScoredHint.textContent = `${k.scored_sessions ?? 0} scored sessions in range`;
    if (elQs) elQs.textContent = (k.total_questions ?? 0).toLocaleString();
    if (elQsSub) elQsSub.textContent = `${k.total_questions ?? 0} active / ${k.total_questions_all ?? 0} total`;

    if (cacheBadge && data.cache) {
      cacheBadge.textContent = data.cache.hit
        ? `MySQL Cache Hit (${data.cache.ttl_seconds}s TTL)`
        : `Fresh from MySQL (${data.cache.ttl_seconds}s TTL)`;
    }

    if ((k.total_sessions ?? 0) === 0 && emptyEl) {
      emptyEl.classList.remove('hidden');
    }

    renderAdminDashboardCharts(data.charts || {});
  } catch (err) {
    console.error('Failed to load admin dashboard:', err);
    if (errEl) {
      if (errTextEl) errTextEl.textContent = `Error: ${err.message}`;
      errEl.classList.remove('hidden');
    }
    renderAdminDashboardCharts({});
  } finally {
    if (loadingEl) loadingEl.classList.add('hidden');
  }
}

function renderAdminDashboardCharts(charts = {}) {
  const daily = charts.sessions_per_day || [];
  _renderSingleChart('admin-wrap-daily-sessions', 'admin-daily-sessions-chart', 'daily', {
    type: 'bar',
    data: {
      labels: daily.map(r => r.date),
      datasets: [{
        label: 'Sessions',
        data: daily.map(r => r.count),
        backgroundColor: 'rgba(22, 119, 255, 0.78)',
        borderColor: '#1677FF',
        borderWidth: 1.5,
        borderRadius: 6
      }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }
  }, 'No sessions recorded in this date range.');

  const trend = (charts.avg_score_trend || []).filter(r => r.avg_score != null);
  _renderSingleChart('admin-wrap-score-trend', 'admin-score-trend-chart', 'trend', {
    type: 'line',
    data: {
      labels: trend.map(r => r.date),
      datasets: [{
        label: 'Avg Semantic Score',
        data: trend.map(r => r.avg_score),
        borderColor: '#10B981',
        backgroundColor: 'rgba(16, 185, 129, 0.14)',
        fill: true,
        tension: 0.25,
        pointRadius: 3
      }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { min: 0, max: 100 } } }
  }, 'No scored sessions in this date range.');

  const byType = charts.sessions_by_type || [];
  _renderSingleChart('admin-wrap-by-type', 'admin-type-chart', 'type', {
    type: 'doughnut',
    data: {
      labels: byType.map(r => r.label),
      datasets: [{
        data: byType.map(r => r.count),
        backgroundColor: ['#3B82F6', '#8B5CF6', '#10B981', '#94A3B8']
      }]
    },
    options: { responsive: true, maintainAspectRatio: false }
  }, 'No interview type data in range.');

  const byDiff = charts.sessions_by_difficulty || [];
  _renderSingleChart('admin-wrap-by-diff', 'admin-diff-chart', 'diff', {
    type: 'bar',
    data: {
      labels: byDiff.map(r => r.label),
      datasets: [{
        label: 'Sessions',
        data: byDiff.map(r => r.count),
        backgroundColor: 'rgba(99, 102, 241, 0.78)',
        borderColor: '#4F46E5',
        borderWidth: 1.5,
        borderRadius: 6
      }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }
  }, 'No difficulty breakdown in range.');

  const topRoles = charts.top_roles || [];
  _renderSingleChart('admin-wrap-top-roles', 'admin-role-chart', 'roles', {
    type: 'bar',
    data: {
      labels: topRoles.map(r => r.label),
      datasets: [{
        label: 'Sessions',
        data: topRoles.map(r => r.count),
        backgroundColor: 'rgba(14, 165, 233, 0.78)',
        borderColor: '#0284C7',
        borderWidth: 1.5,
        borderRadius: 6
      }]
    },
    options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { beginAtZero: true, ticks: { precision: 0 } } } }
  }, 'No role sessions in range.');

  const weakSkills = charts.weakest_skills || [];
  _renderSingleChart('admin-wrap-weak-skills', 'admin-weak-skills-chart', 'weak', {
    type: 'bar',
    data: {
      labels: weakSkills.map(r => `${r.skill} (${r.attempts})`),
      datasets: [{
        label: 'Avg Semantic Score',
        data: weakSkills.map(r => r.avg_score),
        backgroundColor: 'rgba(245, 158, 11, 0.8)',
        borderColor: '#D97706',
        borderWidth: 1.5,
        borderRadius: 6
      }]
    },
    options: { indexAxis: 'y', responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { x: { min: 0, max: 100 } } }
  }, 'No scored skill attempts in this date range.');
}

async function loadAdminUsers(page = 1, search = '') {
  const tbody = document.getElementById('admin-users-tbody');
  if (tbody) tbody.innerHTML = '<tr><td colspan="9" class="text-center py-4">Loading users from MySQL...</td></tr>';

  try {
    const params = new URLSearchParams({
      page: page,
      page_size: 10,
      role_filter: adminUsersRoleFilter || 'all',
      status_filter: adminUsersStatusFilter || 'all'
    });
    if (adminUsersHideTest) params.append('hide_test', 'true');
    if (search) params.append('search', search);

    const res = await fetch(`${API_BASE_URL}/admin/users?${params.toString()}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`Failed to fetch user accounts (HTTP ${res.status})`);

    const data = await res.json();
    adminUsersTotalCount = data.total_count || 0;
    adminUsersCachedList = data.users || [];

    renderAdminUsersTable(adminUsersCachedList, page);
  } catch (err) {
    console.error('Failed to load admin users:', err);
    if (tbody) tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #DC2626;">Error: ${escapeHtml(err.message)}</td></tr>`;
  }
}

function isTestUserAccount(u) {
  const email = (u.email || '').toLowerCase();
  const name = (u.full_name || '').toLowerCase();
  if (email.endsWith('@example.com') || email.endsWith('@test.com') || email.includes('test_user') || email.includes('user_a@') || email.includes('user_b@')) return true;
  if (name.startsWith('user ') || name.startsWith('candidate test') || name.startsWith('admin test')) return true;
  return false;
}

function renderAdminUsersTable(users, page) {
  const tbody = document.getElementById('admin-users-tbody');
  const pageInfo = document.getElementById('admin-users-page-info');
  const prevBtn = document.getElementById('btn-admin-users-prev');
  const nextBtn = document.getElementById('btn-admin-users-next');
  if (!tbody) return;

  const displayUsers = users || [];

  if (displayUsers.length === 0) {
    tbody.innerHTML = '<tr><td colspan="9" class="text-center py-4" style="color: #64748B;">No users found matching the filters.</td></tr>';
  } else {
    tbody.innerHTML = '';
    displayUsers.forEach(u => {
      const tr = document.createElement('tr');
      const avgScoreVal = u.avg_score ?? 0;
      let scoreBadge = `<span class="score-badge badge-green">${avgScoreVal.toFixed(1)}%</span>`;
      if (!u.interview_count || avgScoreVal === 0) scoreBadge = `<span class="badge badge-neutral-subtle">No Data</span>`;
      else if (avgScoreVal < 60) scoreBadge = `<span class="score-badge badge-amber">${avgScoreVal.toFixed(1)}%</span>`;
      else if (avgScoreVal < 80) scoreBadge = `<span class="score-badge badge-blue">${avgScoreVal.toFixed(1)}%</span>`;

      const roleBadge = u.is_admin
        ? '<span class="admin-role-badge admin">Administrator</span>'
        : '<span class="admin-role-badge candidate">Candidate</span>';

      const isDeleted = Boolean(u.deleted_at);
      const isActive = u.is_active !== false && !isDeleted;
      const statusBadge = isDeleted
        ? '<span class="badge-inactive-pill">Deleted</span>'
        : (isActive
          ? '<span class="badge-active-pill">● Active</span>'
          : '<span class="badge-inactive-pill">○ Inactive</span>');

      const isSelf = (currentUser && currentUser.id === u.id);
      const toggleStatusBtnHtml = (isSelf || isDeleted)
        ? ''
        : `<button class="btn btn-secondary btn-xs btn-toggle-status" title="${isActive ? 'Deactivate user' : 'Activate user'}">${isActive ? 'Deactivate' : 'Activate'}</button>`;
      const toggleRoleBtnHtml = (isSelf || isDeleted)
        ? ''
        : `<button class="btn btn-secondary btn-xs btn-toggle-role" title="${u.is_admin ? 'Demote' : 'Make Admin'}">${u.is_admin ? 'Demote' : 'Make Admin'}</button>`;
      const deleteBtnHtml = (isSelf || isDeleted)
        ? ''
        : `<button class="btn btn-danger btn-xs btn-del-user" title="Soft delete user">Delete</button>`;

      const initials = (u.full_name || 'Candidate').split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || 'CA';

      tr.innerHTML = `
        <td>#${u.id}</td>
        <td>
          <div class="table-candidate-chip">
            <div class="table-candidate-avatar">${escapeHtml(initials)}</div>
            <div class="table-candidate-meta">
              <span class="table-candidate-name">${escapeHtml(u.full_name || 'Candidate')}</span>
              <span class="table-candidate-email">${escapeHtml(u.email)}</span>
            </div>
          </div>
        </td>
        <td>${escapeHtml(u.target_role || 'Not set')}</td>
        <td><strong>${u.interview_count || 0}</strong></td>
        <td>${scoreBadge}</td>
        <td>${roleBadge}</td>
        <td>${statusBadge}</td>
        <td><span class="date-sub">${escapeHtml(u.created_at ? u.created_at.slice(0, 10) : '--')}</span></td>
        <td style="text-align: right; white-space: nowrap;">
          <button class="btn btn-secondary btn-xs btn-view-profile" title="View profile & sessions">Details</button>
          ${toggleStatusBtnHtml}
          ${toggleRoleBtnHtml}
          ${deleteBtnHtml}
        </td>
      `;

      const profileBtn = tr.querySelector('.btn-view-profile');
      if (profileBtn) profileBtn.onclick = () => openAdminUserModal(u);

      const statusBtn = tr.querySelector('.btn-toggle-status');
      if (statusBtn) statusBtn.onclick = () => handleAdminToggleUserStatus(u.id, !isActive);

      const roleBtn = tr.querySelector('.btn-toggle-role');
      if (roleBtn) roleBtn.onclick = () => openAdminRoleChangeModal(u.id, u.full_name || u.email, !u.is_admin);

      const delBtn = tr.querySelector('.btn-del-user');
      if (delBtn) delBtn.onclick = () => openAdminDeleteUserModal(u.id, u.email);

      tbody.appendChild(tr);
    });
  }

  const maxPages = Math.ceil(adminUsersTotalCount / 10) || 1;
  const startIdx = adminUsersTotalCount === 0 ? 0 : (page - 1) * 10 + 1;
  const endIdx = Math.min(page * 10, adminUsersTotalCount);
  if (pageInfo) pageInfo.textContent = `Showing ${startIdx} to ${endIdx} of ${adminUsersTotalCount} users (Page ${page}/${maxPages})`;
  if (prevBtn) prevBtn.disabled = page <= 1;
  if (nextBtn) nextBtn.disabled = page >= maxPages;
}

async function handleAdminToggleUserStatus(userId, newActive) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/users/${userId}/status`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ is_active: newActive })
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to update account status');
    }
    showToast(`User #${userId} ${newActive ? 'activated' : 'deactivated'}.`, 'success');
    loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
    loadAdminDashboard(true);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function openAdminRoleChangeModal(userId, name, newIsAdmin) {
  const modal = document.getElementById('admin-role-change-modal');
  const msgEl = document.getElementById('admin-role-change-msg');
  const titleEl = document.getElementById('admin-role-modal-title');

  if (titleEl) titleEl.textContent = newIsAdmin ? 'Promote to Administrator' : 'Demote to Candidate';
  if (msgEl) {
    msgEl.innerHTML = `Are you sure you want to ${newIsAdmin ? 'promote' : 'demote'} <strong>${escapeHtml(name)}</strong> (ID #${userId}) to <strong>${newIsAdmin ? 'Administrator' : 'Candidate'}</strong>?`;
  }

  adminPendingRoleAction = async () => {
    await handleAdminToggleRole(userId, newIsAdmin);
  };

  if (modal) modal.classList.remove('hidden');
}

async function handleAdminToggleRole(userId, newIsAdmin) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/users/${userId}/role`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ is_admin: newIsAdmin })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to update user role');
    }
    showToast(`User #${userId} role changed to ${newIsAdmin ? 'Admin' : 'Candidate'}.`, 'success');
    loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function openAdminDeleteUserModal(userId, email) {
  const modal = document.getElementById('admin-user-delete-modal');
  const targetEmailEl = document.getElementById('admin-user-delete-email-target');
  const inputEl = document.getElementById('admin-user-delete-confirm-input');
  const confirmBtn = document.getElementById('btn-admin-confirm-user-delete');

  if (targetEmailEl) targetEmailEl.textContent = email;
  if (inputEl) inputEl.value = '';
  if (confirmBtn) confirmBtn.disabled = true;

  adminPendingDeleteAction = async () => {
    const res = await fetch(`${API_BASE_URL}/admin/users/${userId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to delete user');
    }
    showToast(`Candidate #${userId} soft-deleted successfully.`, 'success');
    loadAdminDashboard(true);
    loadAdminUsers(adminUsersCurrentPage, adminUsersSearchQuery);
  };

  if (modal) modal.classList.remove('hidden');
}

async function openAdminUserModal(user) {
  const modal = document.getElementById('modal-admin-user-detail');
  const title = document.getElementById('admin-user-modal-title');
  const body = document.getElementById('admin-user-modal-body');

  if (title) title.textContent = `${user.full_name || 'Candidate'} (ID #${user.id})`;
  if (body) body.innerHTML = '<p class="text-center py-4">Loading user profile, resume skills, and session history from MySQL...</p>';
  if (modal) modal.classList.remove('hidden');

  try {
    const res = await fetch(`${API_BASE_URL}/admin/users/${user.id}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`Failed to fetch user detail (HTTP ${res.status})`);
    const d = await res.json();
    const u = d.user || user;
    const p = d.profile || {};
    const st = d.stats || {};
    const sessions = d.interviews || [];

    const roleBadge = u.is_admin ? '<span class="admin-role-badge admin">Administrator</span>' : '<span class="admin-role-badge candidate">Candidate</span>';
    const statusBadge = u.deleted_at
      ? '<span class="badge-inactive-pill">Soft-Deleted</span>'
      : (u.is_active !== false ? '<span class="badge-active-pill">Active</span>' : '<span class="badge-inactive-pill">Deactivated</span>');
    const skillsList = p.resume_skills || [];
    const skillsHtml = skillsList.length
      ? skillsList.map(s => `<span class="badge badge-primary-subtle" style="margin:2px;">${escapeHtml(s)}</span>`).join('')
      : '<span style="color: var(--admin-text-muted); font-size:0.8125rem;">No resume skills recorded.</span>';

    const sessionsHtml = sessions.length
      ? `<div style="max-height:190px;overflow-y:auto;border:1px solid var(--admin-border);border-radius:8px;">
          <table class="admin-table" style="font-size:0.8rem;">
            <thead><tr><th>Session</th><th>Role</th><th>Score</th><th>Date</th></tr></thead>
            <tbody>
              ${sessions.map(s => `
                <tr>
                  <td>#${s.id}</td>
                  <td>${escapeHtml(s.target_role || '--')}</td>
                  <td>${s.overall_score != null ? `${Number(s.overall_score).toFixed(1)}%` : '--'}</td>
                  <td>${escapeHtml((s.completed_at || s.created_at || '').slice(0, 10))}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>`
      : '<p style="font-size:0.8125rem;color:var(--admin-text-muted);margin:0;">No recorded interview sessions.</p>';

    if (body) {
      body.innerHTML = `
        <div style="display: flex; flex-direction: column; gap: 14px;">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; background: var(--admin-border-subtle); border: 1px solid var(--admin-border); border-radius: 10px; padding: 14px;">
            <div><small style="color: var(--admin-text-muted);">Email:</small><br><strong>${escapeHtml(u.email)}</strong></div>
            <div><small style="color: var(--admin-text-muted);">Role / Status:</small><br>${roleBadge} ${statusBadge}</div>
            <div><small style="color: var(--admin-text-muted);">Target Role:</small><br><strong>${escapeHtml(p.target_role || 'Not set')}</strong></div>
            <div><small style="color: var(--admin-text-muted);">Experience:</small><br><strong>${escapeHtml(p.experience_type || 'Not set')}</strong></div>
            <div><small style="color: var(--admin-text-muted);">Resume File:</small><br><strong>${escapeHtml(p.resume_filename || 'None uploaded')}</strong></div>
            <div><small style="color: var(--admin-text-muted);">Joined:</small><br><strong>${escapeHtml((u.created_at || '').slice(0, 10))}</strong></div>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; text-align: center;">
            <div style="background: rgba(22, 119, 255, 0.08); border: 1px solid rgba(22, 119, 255, 0.2); border-radius: 10px; padding: 10px;">
              <div style="font-size: 1.35rem; font-weight: 800; color: #1677FF;">${st.total_sessions ?? sessions.length}</div>
              <small style="color: var(--admin-text-muted); font-weight: 600;">Total Sessions</small>
            </div>
            <div style="background: rgba(99, 102, 241, 0.08); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 10px; padding: 10px;">
              <div style="font-size: 1.35rem; font-weight: 800; color: #4F46E5;">${st.completed_sessions ?? 0}</div>
              <small style="color: var(--admin-text-muted); font-weight: 600;">Completed</small>
            </div>
            <div style="background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.2); border-radius: 10px; padding: 10px;">
              <div style="font-size: 1.35rem; font-weight: 800; color: #059669;">${st.avg_score != null ? `${Number(st.avg_score).toFixed(1)}%` : '--'}</div>
              <small style="color: var(--admin-text-muted); font-weight: 600;">Avg Score</small>
            </div>
          </div>

          <div>
            <h4 style="font-size: 0.8125rem; font-weight: 700; margin-bottom: 6px;">Resume Skills</h4>
            <div style="display:flex;flex-wrap:wrap;gap:4px;">${skillsHtml}</div>
          </div>

          <div>
            <h4 style="font-size: 0.8125rem; font-weight: 700; margin-bottom: 6px;">Session History</h4>
            ${sessionsHtml}
          </div>
        </div>
      `;
    }
  } catch (err) {
    if (body) body.innerHTML = `<p class="text-center py-4" style="color: #DC2626;">Error: ${escapeHtml(err.message)}</p>`;
  }
}

function closeAdminUserModal() {
  const modal = document.getElementById('modal-admin-user-detail');
  if (modal) modal.classList.add('hidden');
}

function exportAdminUsersCSV() {
  if (!adminUsersCachedList || adminUsersCachedList.length === 0) {
    showToast('No candidates available to export.', 'warning');
    return;
  }
  const rows = [
    ['Candidate ID', 'Full Name', 'Email', 'Target Role', 'Interviews Taken', 'Average Score', 'Platform Role', 'Registered Date']
  ];
  adminUsersCachedList.forEach(u => {
    rows.push([
      u.id,
      `"${(u.full_name || 'Candidate').replace(/"/g, '""')}"`,
      `"${(u.email || '').replace(/"/g, '""')}"`,
      `"${(u.target_role || 'Software Engineer').replace(/"/g, '""')}"`,
      u.interview_count || 0,
      (u.avg_score ?? 0).toFixed(1) + '%',
      u.is_admin ? 'Administrator' : 'Candidate',
      u.created_at ? u.created_at.slice(0, 10) : ''
    ]);
  });
  const csvContent = 'data:text/csv;charset=utf-8,' + rows.map(e => e.join(',')).join('\n');
  const encodedUri = encodeURI(csvContent);
  const link = document.createElement('a');
  link.setAttribute('href', encodedUri);
  link.setAttribute('download', `candidates_export_${new Date().toISOString().slice(0, 10)}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  showToast('Candidates CSV exported successfully.', 'success');
}

async function loadAdminInterviews(page = 1, search = '', role = 'All') {
  const tbody = document.getElementById('admin-inv-tbody');
  const pageInfo = document.getElementById('admin-inv-page-info');
  const prevBtn = document.getElementById('btn-admin-inv-prev');
  const nextBtn = document.getElementById('btn-admin-inv-next');

  if (tbody) tbody.innerHTML = '<tr><td colspan="9" class="text-center py-4">Loading interview records...</td></tr>';

  try {
    const params = new URLSearchParams({ page: page, page_size: 10 });
    if (search) params.append('search', search);
    if (role && role !== 'All') params.append('role', role);
    if (adminInvTypeFilter && adminInvTypeFilter !== 'All') params.append('interview_type', adminInvTypeFilter);
    if (adminInvDiffFilter && adminInvDiffFilter !== 'All') params.append('difficulty', adminInvDiffFilter);
    if (adminInvStatusFilter && adminInvStatusFilter !== 'all') params.append('status_filter', adminInvStatusFilter);
    if (adminInvStartDate) params.append('start_date', adminInvStartDate);
    if (adminInvEndDate) params.append('end_date', adminInvEndDate);

    const res = await fetch(`${API_BASE_URL}/admin/interviews?${params.toString()}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`Failed to fetch interview records (HTTP ${res.status})`);

    const data = await res.json();
    adminInvTotalCount = data.total_count || 0;
    const interviews = data.interviews || [];
    adminInvCachedList = interviews;

    if (tbody) {
      if (interviews.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="text-center py-4" style="color: #64748B;">No interview sessions found matching filters.</td></tr>';
      } else {
        tbody.innerHTML = '';
        interviews.forEach(inv => {
          const tr = document.createElement('tr');
          const qCount = inv.questions_answered ?? 0;
          const score = inv.overall_score;
          const isComp = inv.status === 'completed';

          let scoreBadge = '<span class="badge badge-neutral-subtle">No Score</span>';
          if (score != null) {
            if (score < 60) scoreBadge = `<span class="score-badge badge-amber">${Number(score).toFixed(1)}%</span>`;
            else if (score < 80) scoreBadge = `<span class="score-badge badge-blue">${Number(score).toFixed(1)}%</span>`;
            else scoreBadge = `<span class="score-badge badge-green">${Number(score).toFixed(1)}%</span>`;
          }

          const statusBadge = isComp
            ? '<span class="badge-active-pill">Completed</span>'
            : '<span class="badge-inactive-pill">Incomplete</span>';

          const candName = inv.user_name || 'Candidate';
          const candEmail = inv.user_email || '';
          const initials = candName.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || 'CA';
          const typeStr = inv.interview_type || 'Unspecified';
          const diffStr = inv.difficulty || inv.experience_level || '--';

          tr.innerHTML = `
            <td>#${inv.id}</td>
            <td>
              <div class="table-candidate-chip">
                <div class="table-candidate-avatar">${escapeHtml(initials)}</div>
                <div class="table-candidate-meta">
                  <span class="table-candidate-name">${escapeHtml(candName)}</span>
                  <span class="table-candidate-email">${escapeHtml(candEmail)}</span>
                </div>
              </div>
            </td>
            <td>${escapeHtml(inv.target_role || 'Not set')}</td>
            <td><small>${escapeHtml(typeStr)} · ${escapeHtml(diffStr)}</small></td>
            <td>${statusBadge}</td>
            <td><strong>${qCount}</strong></td>
            <td>${scoreBadge}</td>
            <td><span class="date-sub">${escapeHtml((inv.completed_at || inv.created_at || '').slice(0, 16).replace('T', ' '))}</span></td>
            <td style="text-align: right; white-space: nowrap;">
              <button class="btn btn-primary btn-xs btn-inspect-session" data-id="${inv.id}" title="Inspect questions, semantic scores & keywords">Inspect</button>
              <button class="btn btn-secondary btn-xs btn-view-pdf" data-id="${inv.id}" title="Download PDF">PDF</button>
              <button class="btn btn-danger btn-xs btn-del-inv" data-id="${inv.id}" title="Delete session">Delete</button>
            </td>
          `;

          const inspectBtn = tr.querySelector('.btn-inspect-session');
          if (inspectBtn) inspectBtn.onclick = () => openAdminSessionDetailModal(inv.id);

          const pdfBtn = tr.querySelector('.btn-view-pdf');
          if (pdfBtn) pdfBtn.onclick = () => downloadInterviewReportPDF(inv.id);

          const delBtn = tr.querySelector('.btn-del-inv');
          if (delBtn) delBtn.onclick = () => openAdminDeleteInterviewModal(inv.id);

          tbody.appendChild(tr);
        });
      }
    }

    const maxPages = Math.ceil(adminInvTotalCount / 10) || 1;
    const startIdx = adminInvTotalCount === 0 ? 0 : (page - 1) * 10 + 1;
    const endIdx = Math.min(page * 10, adminInvTotalCount);
    if (pageInfo) pageInfo.textContent = `Showing ${startIdx} to ${endIdx} of ${adminInvTotalCount} sessions (Page ${page}/${maxPages})`;
    if (prevBtn) prevBtn.disabled = page <= 1;
    if (nextBtn) nextBtn.disabled = page >= maxPages;

  } catch (err) {
    console.error('Failed to load admin interviews:', err);
    if (tbody) tbody.innerHTML = `<tr><td colspan="9" class="text-center py-4" style="color: #DC2626;">Error: ${escapeHtml(err.message)}</td></tr>`;
  }
}

function exportAdminInterviewsCSV() {
  if (!adminInvCachedList || adminInvCachedList.length === 0) {
    showToast('No interview records available to export.', 'warning');
    return;
  }
  const rows = [
    ['Session ID', 'Candidate Name', 'Candidate Email', 'Target Role', 'Questions Answered', 'Duration (Mins)', 'Overall Score', 'Completed Date']
  ];
  adminInvCachedList.forEach(inv => {
    const candName = inv.user_name || inv.candidate_name || 'Candidate';
    const candEmail = inv.user_email || inv.candidate_email || '';
    const durationMins = inv.duration_seconds ? Math.round(inv.duration_seconds / 60) : (inv.duration_minutes ?? 0);
    rows.push([
      inv.id,
      `"${candName.replace(/"/g, '""')}"`,
      `"${candEmail.replace(/"/g, '""')}"`,
      `"${(inv.target_role || 'Software Engineer').replace(/"/g, '""')}"`,
      inv.questions_answered ?? inv.question_count ?? 0,
      durationMins,
      (inv.overall_score ?? 0).toFixed(1) + '%',
      inv.completed_at ? inv.completed_at.slice(0, 19).replace('T', ' ') : ''
    ]);
  });
  const csvContent = 'data:text/csv;charset=utf-8,' + rows.map(e => e.join(',')).join('\n');
  const encodedUri = encodeURI(csvContent);
  const link = document.createElement('a');
  link.setAttribute('href', encodedUri);
  link.setAttribute('download', `interview_records_export_${new Date().toISOString().slice(0, 10)}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  showToast('Interview records CSV exported successfully.', 'success');
}

function closeAdminSessionDrawer() {
  const drawer = document.getElementById('admin-session-drawer');
  const backdrop = document.getElementById('admin-drawer-backdrop');
  if (drawer) drawer.classList.add('hidden');
  if (backdrop) backdrop.classList.add('hidden');
}

async function openAdminSessionDetailModal(sessionId) {
  adminCurrentInspectedSessionId = sessionId;

  const drawer = document.getElementById('admin-session-drawer');
  const backdrop = document.getElementById('admin-drawer-backdrop');
  const drawerIdEl = document.getElementById('admin-drawer-session-id');
  const drawerDateEl = document.getElementById('admin-drawer-session-date');
  const drawerCandEl = document.getElementById('admin-drawer-session-candidate');
  const drawerBodyEl = document.getElementById('admin-drawer-body');

  if (drawer) drawer.classList.remove('hidden');
  if (backdrop) backdrop.classList.remove('hidden');
  if (drawerBodyEl) drawerBodyEl.innerHTML = '<p class="text-center py-4">Loading session questions, semantic scores &amp; keywords from MySQL...</p>';

  try {
    const res = await fetch(`${API_BASE_URL}/admin/interviews/${sessionId}/details`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`Failed to fetch session audit details (HTTP ${res.status})`);

    const payload = await res.json();
    const d = payload.interview || payload;

    if (drawerIdEl) drawerIdEl.textContent = `Session #${d.id}`;
    if (drawerDateEl) drawerDateEl.textContent = (d.completed_at || d.created_at || '').slice(0, 16).replace('T', ' ') || '--';
    if (drawerCandEl) drawerCandEl.textContent = `${d.user_name || 'Candidate'} (${d.user_email || ''}) — ${d.target_role || '--'}`;

    const qList = d.question_results || [];

    let questionsHtml = '';
    if (qList.length === 0) {
      questionsHtml = '<p style="color: var(--admin-text-muted); font-style: italic; padding: 12px 0;">No question responses recorded for this session.</p>';
    } else {
      questionsHtml = qList.map((q, idx) => {
        const sub = q.sub_scores || {};
        const matched = (q.matched_keywords || q.correct_concepts || []);
        const missing = (q.missing_keywords || q.missing_concepts || []);
        const subItems = [
          ['TF-IDF Cosine', sub.tfidf_similarity],
          ['Keyword Cov', sub.keyword_coverage],
          ['Completeness', sub.length_completeness],
          ['Relevance', sub.relevance_score],
        ].filter(([, v]) => v != null).map(([k, v]) => `<span class="badge badge-neutral-subtle">${k}: ${Number(v).toFixed(1)}%</span>`).join(' ');

        return `
          <div class="drawer-q-card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
              <div>
                <span class="badge badge-primary-subtle mb-1">Q${q.question_number || (idx + 1)}</span>
                <div class="drawer-q-title">${escapeHtml(q.question || '')}</div>
              </div>
              <span class="score-badge badge-blue" title="Semantic Score (MiniLM)">Score: ${q.final_score != null ? Number(q.final_score).toFixed(1) + '%' : '--'}</span>
            </div>

            ${subItems ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;">${subItems}</div>` : ''}

            <div style="margin-top: 8px;">
              <small style="font-weight: 700; color: #1677FF; text-transform: uppercase; font-size: 0.6875rem;">Candidate Answer:</small>
              <div class="drawer-transcript-box mt-1">
                ${escapeHtml(q.transcript || 'No response recorded.')}
              </div>
            </div>

            <div style="margin-top: 8px;">
              <small style="font-weight: 700; color: #10B981; text-transform: uppercase; font-size: 0.6875rem;">Ideal / Reference Answer:</small>
              <div class="drawer-ideal-box mt-1">
                ${escapeHtml(q.reference_answer || '--')}
              </div>
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; font-size: 0.75rem;">
              <div style="background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.2); padding: 8px; border-radius: 6px; color: #065F46;">
                <strong>Matched Keywords:</strong>
                <p style="margin: 2px 0 0 0;">${matched.length ? matched.map(k => escapeHtml(k)).join(', ') : 'None'}</p>
              </div>
              <div style="background: rgba(245, 158, 11, 0.08); border: 1px solid rgba(245, 158, 11, 0.2); padding: 8px; border-radius: 6px; color: #92400E;">
                <strong>Missing Keywords:</strong>
                <p style="margin: 2px 0 0 0;">${missing.length ? missing.map(k => escapeHtml(k)).join(', ') : 'None'}</p>
              </div>
            </div>
          </div>
        `;
      }).join('');
    }

    if (drawerBodyEl) {
      drawerBodyEl.innerHTML = `
        <div class="drawer-score-grid">
          <div class="drawer-score-box">
            <span class="drawer-score-label">Overall Semantic Score</span>
            <span class="drawer-score-value">${d.overall_score != null ? Number(d.overall_score).toFixed(1) + '%' : '--'}</span>
          </div>
          <div class="drawer-score-box">
            <span class="drawer-score-label">Type · Difficulty</span>
            <span class="drawer-score-value" style="font-size:0.95rem;">${escapeHtml(d.interview_type || 'Unspecified')} · ${escapeHtml(d.difficulty || d.experience_level || '--')}</span>
          </div>
          <div class="drawer-score-box">
            <span class="drawer-score-label">Questions Answered</span>
            <span class="drawer-score-value">${d.questions_answered ?? qList.length}</span>
          </div>
          <div class="drawer-score-box">
            <span class="drawer-score-label">Duration</span>
            <span class="drawer-score-value">${d.duration_seconds != null ? Math.round(d.duration_seconds) + 's' : '--'}</span>
          </div>
        </div>

        <div style="display: flex; flex-direction: column; gap: 12px;">
          <h4 style="font-size: 0.875rem; font-weight: 700; color: var(--admin-text-primary); margin: 4px 0 0 0;">Questions &amp; Heuristic Evaluation Breakdown</h4>
          ${questionsHtml}
        </div>
      `;
    }

  } catch (err) {
    console.error('Failed to load session audit:', err);
    if (drawerBodyEl) drawerBodyEl.innerHTML = `<p class="text-center py-4" style="color: #DC2626;">Error: ${escapeHtml(err.message)}</p>`;
  }
}

function closeAdminSessionDetailModal() {
  closeAdminSessionDrawer();
  const modal = document.getElementById('modal-admin-session-detail');
  if (modal) modal.classList.add('hidden');
}

function openAdminDeleteInterviewModal(interviewId) {
  const modal = document.getElementById('admin-delete-modal');
  const msgEl = document.getElementById('admin-delete-msg');
  if (msgEl) {
    msgEl.innerHTML = `Are you sure you want to permanently delete interview session <strong>#${interviewId}</strong>?<br><br>All associated multimodal evaluation scores and audio question results will be purged from the database.`;
  }
  adminPendingDeleteAction = async () => {
    const res = await fetch(`${API_BASE_URL}/admin/interviews/${interviewId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to delete interview record');
    }
    showToast(`Interview session #${interviewId} deleted successfully.`, 'success');
    loadAdminDashboard(true);
    loadAdminInterviews(adminInvCurrentPage, adminInvSearchQuery, adminInvRoleFilter);
  };
  if (modal) modal.classList.remove('hidden');
}

async function loadAdminQuestions(page = 1, search = '', category = 'All', role = 'All', difficulty = 'All', activeOnly = false) {
  const tbody = document.getElementById('admin-questions-tbody');
  const pageInfo = document.getElementById('admin-q-page-info');
  const prevBtn = document.getElementById('btn-admin-q-prev');
  const nextBtn = document.getElementById('btn-admin-q-next');
  const pageSize = 15;

  if (tbody) tbody.innerHTML = '<tr><td colspan="8" class="text-center py-4">Loading question bank...</td></tr>';

  try {
    const params = new URLSearchParams({ page: page, page_size: pageSize });
    if (search) params.append('search', search);
    if (category && category !== 'All') params.append('category', category);
    if (role && role !== 'All') params.append('role', role);
    if (difficulty && difficulty !== 'All') params.append('difficulty', difficulty);
    if (activeOnly) params.append('active_only', 'true');

    const res = await fetch(`${API_BASE_URL}/admin/questions?${params.toString()}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error('Failed to fetch questions');

    const data = await res.json();
    adminQTotalCount = data.total_count || data.total || 0;
    const questions = data.questions || [];

    if (tbody) {
      if (questions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center py-4" style="color: #64748B;">No questions found matching the criteria.</td></tr>';
      } else {
        tbody.innerHTML = '';
        questions.forEach(q => {
          const tr = document.createElement('tr');
          const diff = (q.difficulty || 'Medium').toLowerCase();
          let diffBadge = '<span class="badge-diff-medium">Medium</span>';
          if (diff === 'easy') diffBadge = '<span class="badge-diff-easy">Easy</span>';
          else if (diff === 'hard') diffBadge = '<span class="badge-diff-hard">Hard</span>';

          const activeBadge = q.is_active 
            ? `<span class="badge-active-pill btn-toggle-q-active" data-id="${q.id}" title="Click to deactivate">● Active</span>`
            : `<span class="badge-inactive-pill btn-toggle-q-active" data-id="${q.id}" title="Click to activate">○ Inactive</span>`;

          // Clean Ideal Answer preview handling (Fix 9d)
          const idealPreview = q.ideal_answer && q.ideal_answer.trim()
            ? `<span class="q-preview-ans">Ideal: ${escapeHtml(q.ideal_answer.slice(0, 80))}${q.ideal_answer.length > 80 ? '...' : ''}</span>`
            : `<span class="badge badge-neutral-subtle" style="font-size: 0.6875rem;">Standard rubric evaluation</span>`;

          tr.innerHTML = `
            <td>#${q.id}</td>
            <td>
              <div class="q-preview-cell">
                <span class="q-preview-text">${escapeHtml(q.question_text)}</span>
                ${idealPreview}
              </div>
            </td>
            <td><span class="badge badge-primary-subtle">${escapeHtml(q.category || 'General')}</span></td>
            <td>${escapeHtml(q.target_role || 'General Software')}</td>
            <td>${diffBadge}</td>
            <td><span style="font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; color: var(--admin-text-muted);">${escapeHtml(q.skill || 'Core')}</span></td>
            <td>${activeBadge}</td>
            <td style="text-align: right; white-space: nowrap;">
              <button class="btn btn-secondary btn-xs btn-edit-question" title="Edit question">Edit</button>
              <button class="btn btn-danger btn-xs btn-del-question" title="Delete question">Delete</button>
            </td>
          `;

          // Handlers
          const editBtn = tr.querySelector('.btn-edit-question');
          if (editBtn) editBtn.onclick = () => openAdminQuestionModal(q);

          const delBtn = tr.querySelector('.btn-del-question');
          if (delBtn) delBtn.onclick = () => openAdminDeleteQuestionModal(q.id, q.question_text);

          const toggleBtn = tr.querySelector('.btn-toggle-q-active');
          if (toggleBtn) toggleBtn.onclick = () => handleAdminToggleQuestionActive(q.id);

          tbody.appendChild(tr);
        });
      }
    }

    // Update pagination calculation (Fix 9g)
    const maxPages = Math.ceil(adminQTotalCount / pageSize) || 1;
    const startIdx = adminQTotalCount === 0 ? 0 : (page - 1) * pageSize + 1;
    const endIdx = Math.min(page * pageSize, adminQTotalCount);
    if (pageInfo) pageInfo.textContent = `Showing ${startIdx} to ${endIdx} of ${adminQTotalCount.toLocaleString()} questions (Page ${page}/${maxPages})`;
    if (prevBtn) prevBtn.disabled = page <= 1;
    if (nextBtn) nextBtn.disabled = page >= maxPages;

  } catch (err) {
    console.error('Failed to load questions:', err);
    if (tbody) tbody.innerHTML = `<tr><td colspan="8" class="text-center py-4" style="color: #DC2626;">Error: ${err.message}</td></tr>`;
  }
}

function openAdminQuestionModal(question = null) {
  const modal = document.getElementById('modal-admin-question-editor');
  const title = document.getElementById('modal-admin-q-title');
  const editId = document.getElementById('admin-q-edit-id');
  const textInput = document.getElementById('admin-q-input-text');
  const ansInput = document.getElementById('admin-q-input-answer');
  const catInput = document.getElementById('admin-q-input-category');
  const roleInput = document.getElementById('admin-q-input-role');
  const diffInput = document.getElementById('admin-q-input-difficulty');
  const skillInput = document.getElementById('admin-q-input-skill');
  const activeInput = document.getElementById('admin-q-input-active');

  if (question) {
    if (title) title.textContent = `Edit Question #${question.id}`;
    if (editId) editId.value = question.id;
    if (textInput) textInput.value = question.question_text || '';
    if (ansInput) ansInput.value = question.ideal_answer || '';
    if (catInput) catInput.value = question.category || 'Technical';
    if (roleInput) roleInput.value = question.target_role || 'General';
    if (diffInput) diffInput.value = question.difficulty || 'Medium';
    if (skillInput) skillInput.value = question.skill || '';
    if (activeInput) activeInput.checked = (question.is_active !== 0 && question.is_active !== false);
  } else {
    if (title) title.textContent = 'Add New Interview Question';
    if (editId) editId.value = '';
    if (textInput) textInput.value = '';
    if (ansInput) ansInput.value = '';
    if (catInput) catInput.value = 'Technical';
    if (roleInput) roleInput.value = 'General';
    if (diffInput) diffInput.value = 'Medium';
    if (skillInput) skillInput.value = '';
    if (activeInput) activeInput.checked = true;
  }

  if (modal) modal.classList.remove('hidden');
}

function closeAdminQuestionModal() {
  const modal = document.getElementById('modal-admin-question-editor');
  if (modal) modal.classList.add('hidden');
}

async function saveAdminQuestion(e) {
  if (e) e.preventDefault();
  const editId = document.getElementById('admin-q-edit-id').value;
  const question_text = document.getElementById('admin-q-input-text').value.trim();
  const ideal_answer = document.getElementById('admin-q-input-answer').value.trim();
  const category = document.getElementById('admin-q-input-category').value;
  const target_role = document.getElementById('admin-q-input-role').value;
  const difficulty = document.getElementById('admin-q-input-difficulty').value;
  const skill = document.getElementById('admin-q-input-skill').value.trim();
  const is_active = document.getElementById('admin-q-input-active').checked ? 1 : 0;

  if (!question_text || !ideal_answer) {
    showToast('Question text and ideal benchmark answer are required.', 'error');
    return;
  }

  const payload = {
    question_text,
    ideal_answer,
    category,
    target_role,
    difficulty,
    skill: skill || 'General',
    is_active
  };

  try {
    let res;
    if (editId) {
      res = await fetch(`${API_BASE_URL}/admin/questions/${editId}`, {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch(`${API_BASE_URL}/admin/questions`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(payload)
      });
    }

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to save question');
    }

    showToast(editId ? `Question #${editId} updated.` : 'New question created in Question Bank.', 'success');
    closeAdminQuestionModal();
    loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function handleAdminToggleQuestionActive(questionId) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/questions/${questionId}/toggle-active`, {
      method: 'PUT',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to toggle status');
    }
    const data = await res.json();
    showToast(`Question #${questionId} status set to ${data.is_active ? 'ACTIVE' : 'INACTIVE'}.`, 'success');
    loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function openAdminDeleteQuestionModal(questionId, qText) {
  const modal = document.getElementById('admin-delete-modal');
  const msgEl = document.getElementById('admin-delete-msg');
  const preview = (qText || '').length > 60 ? (qText || '').slice(0, 60) + '...' : qText;
  if (msgEl) {
    msgEl.innerHTML = `Are you sure you want to permanently delete question <strong>#${questionId}</strong>?<br><br><em>"${escapeHtml(preview)}"</em><br><br>This will permanently remove it from future candidate practice pools.`;
  }
  adminPendingDeleteAction = async () => {
    const res = await fetch(`${API_BASE_URL}/admin/questions/${questionId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || 'Failed to delete question');
    }
    showToast(`Question #${questionId} deleted successfully.`, 'success');
    loadAdminQuestions(adminQCurrentPage, adminQSearchQuery, adminQCategoryFilter, adminQRoleFilter, adminQDiffFilter, adminQActiveOnly);
  };
  if (modal) modal.classList.remove('hidden');
}

function _renderAdminCmTable(cmObj) {
  if (!cmObj || !Array.isArray(cmObj.matrix) || !Array.isArray(cmObj.labels)) {
    return '<span style="color:var(--admin-text-muted);font-size:0.75rem;">No confusion matrix recorded.</span>';
  }
  const labels = cmObj.labels;
  const rowsHtml = cmObj.matrix.map((row, idx) => `
    <tr>
      <th>${escapeHtml(labels[idx] || '')}</th>
      ${row.map(v => `<td>${Number(v)}</td>`).join('')}
    </tr>
  `).join('');
  return `
    <table class="ml-cm-table" style="width:100%;font-size:0.75rem;margin-top:6px;">
      <thead>
        <tr>
          <th>Actual \\ Pred</th>
          ${labels.map(l => `<th>${escapeHtml(l)}</th>`).join('')}
        </tr>
      </thead>
      <tbody>${rowsHtml}</tbody>
    </table>
  `;
}

async function loadAdminQuestionHealth() {
  const sumEl = document.getElementById('admin-qb-health-summary');
  const belowEl = document.getElementById('admin-qb-skills-below-20');
  const warnEl = document.getElementById('admin-qb-pool-warnings');
  try {
    const res = await fetch(`${API_BASE_URL}/admin/questions/health`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (sumEl) {
      const catCards = Object.entries(data.category_x_difficulty || {}).map(([cat, diffs]) => `
        <div class="health-card">
          <h4>${escapeHtml(cat)}</h4>
          <div class="health-metric-rows">
            ${Object.entries(diffs).map(([d, c]) => `<div class="hm-row"><span>${escapeHtml(d)}</span><strong>${c}</strong></div>`).join('')}
          </div>
        </div>
      `).join('');
      sumEl.innerHTML = catCards || '<div class="health-card"><p>No active questions found.</p></div>';
    }
    if (belowEl) {
      const rows = data.skills_below_20 || [];
      belowEl.innerHTML = rows.length
        ? `<div class="admin-chip-wrap">${rows.map(r => `<span class="badge ${r.priority ? 'badge-warning-subtle' : 'badge-secondary'}">${escapeHtml(r.skill)}: ${r.count}</span>`).join(' ')}</div>`
        : '<p>All tracked skills have >= 20 active questions.</p>';
    }
    if (warnEl) {
      const warns = data.small_pool_warnings || [];
      warnEl.innerHTML = warns.length
        ? `<ul>${warns.map(w => `<li><strong>${escapeHtml(w.pool_type)}:</strong> ${escapeHtml(w.name)} (${w.count} &lt; ${w.min_recommended})</li>`).join('')}</ul>`
        : '<p>All role and category × difficulty pools meet the 2× max session size threshold.</p>';
    }
  } catch (err) {
    if (sumEl) sumEl.innerHTML = `<div class="admin-state-banner error">Failed loading health: ${escapeHtml(err.message)}</div>`;
  }
}

async function loadAdminMlModels() {
  const cardsEl = document.getElementById('admin-ml-models-cards');
  const runsBody = document.getElementById('admin-ml-runs-tbody');
  const goldCard = document.getElementById('admin-ml-gold-card');
  const goldBody = document.getElementById('admin-ml-gold-body');

  try {
    const res = await fetch(`${API_BASE_URL}/admin/ml-models`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`Failed to fetch ML models (HTTP ${res.status})`);
    const data = await res.json();

    const models = data.models || [];
    if (cardsEl) {
      if (!models.length) {
        cardsEl.innerHTML = '<div class="health-card"><p>No models synced in MySQL `ml_models`. Run `database/sync_admin_mysql.py` or click Retrain.</p></div>';
      } else {
        cardsEl.innerHTML = models.map(m => {
          const rollbackBtn = m.can_rollback
            ? `<button type="button" class="btn btn-secondary btn-xs btn-ml-rollback" data-key="${escapeHtml(m.model_key)}">Rollback to ${escapeHtml(m.previous_version)}</button>`
            : '';
          const liftAcc = m.lift_accuracy != null ? `${m.lift_accuracy >= 0 ? '+' : ''}${(m.lift_accuracy * 100).toFixed(2)}%` : '--';
          return `
            <div class="health-card">
              <div class="health-card-top">
                <div class="hct-left">
                  <div>
                    <h4 class="health-card-title">${escapeHtml(m.task_name.toUpperCase())} · ${escapeHtml(m.model_name)}</h4>
                    <span class="health-card-model">${escapeHtml(m.vectorizer_spec)}</span>
                  </div>
                </div>
                <span class="health-status-badge status-green">${escapeHtml(m.version || 'v1')} · ${m.is_active ? 'Active' : 'Inactive'}</span>
              </div>
              <div class="health-metric-rows">
                <div class="hm-row"><span>Train / Val / Test</span><strong>${m.n_train} / ${m.n_val} / ${m.n_test}</strong></div>
                <div class="hm-row"><span>Test Accuracy / Macro-F1</span><strong>${m.test_accuracy != null ? (m.test_accuracy * 100).toFixed(2) + '%' : '--'} / ${m.test_f1_macro != null ? (m.test_f1_macro * 100).toFixed(2) + '%' : '--'}</strong></div>
                <div class="hm-row"><span>Rule Baseline Acc / Lift</span><strong>${m.baseline_accuracy != null ? (m.baseline_accuracy * 100).toFixed(2) + '%' : '--'} (${liftAcc})</strong></div>
                <div class="hm-row"><span>Label Policy</span><strong>${m.is_weak_label ? 'Weak heuristic labels' : 'Source labels'}</strong></div>
              </div>
              <div style="margin-top:8px;">
                <small style="font-weight:700;color:var(--admin-text-muted);">Confusion Matrix (Test Split):</small>
                ${_renderAdminCmTable(m.confusion_matrix)}
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px;">
                <small style="color:var(--admin-text-muted);">${escapeHtml(m.disclosure_text || '')}</small>
                ${rollbackBtn}
              </div>
            </div>
          `;
        }).join('');

        cardsEl.querySelectorAll('.btn-ml-rollback').forEach(btn => {
          btn.onclick = () => rollbackAdminMlModel(btn.getAttribute('data-key'));
        });
      }
    }

    // Conditional gold-set card ONLY when evaluated
    if (goldCard && goldBody) {
      if (data.gold_evaluation && data.gold_evaluation.status === 'evaluated') {
        const gm = data.gold_evaluation.metrics || {};
        goldBody.innerHTML = `<p>Technical Gold Support: <strong>${data.gold_evaluation.n_labelled_technical}</strong> | Accuracy: <strong>${((gm.accuracy || 0) * 100).toFixed(2)}%</strong> | Macro-F1: <strong>${((gm.f1_macro || 0) * 100).toFixed(2)}%</strong></p>`;
        goldCard.classList.remove('hidden');
      } else {
        goldCard.classList.add('hidden');
      }
    }

    if (runsBody) {
      const runs = data.training_runs || [];
      if (!runs.length) {
        runsBody.innerHTML = '<tr><td colspan="8" class="text-center py-4">No training runs recorded in MySQL.</td></tr>';
      } else {
        runsBody.innerHTML = runs.map(r => `
          <tr>
            <td>${escapeHtml(r.task_name)}</td>
            <td><strong>${escapeHtml(r.model_name)}</strong></td>
            <td><span class="badge ${r.status === 'failed' ? 'badge-danger-subtle' : 'badge-success-subtle'}">${escapeHtml(r.status)}</span></td>
            <td>${r.n_train} / ${r.n_val} / ${r.n_test}</td>
            <td>${(r.test_accuracy * 100).toFixed(2)}%</td>
            <td>${(r.test_f1_macro * 100).toFixed(2)}%</td>
            <td>${r.lift_acc_vs_rule != null ? (r.lift_acc_vs_rule >= 0 ? '+' : '') + (r.lift_acc_vs_rule * 100).toFixed(2) + '%' : '--'}</td>
            <td>${r.is_selected ? '<span class="badge-active-pill">Winner</span>' : '--'}</td>
          </tr>
        `).join('');
      }
    }
  } catch (err) {
    console.error('Failed to load ML models:', err);
    if (cardsEl) cardsEl.innerHTML = `<div class="admin-state-banner error">Error: ${escapeHtml(err.message)}</div>`;
  }
}

async function triggerAdminMlRetrain() {
  const btn = document.getElementById('btn-admin-ml-retrain');
  const banner = document.getElementById('admin-ml-job-banner');
  const txt = document.getElementById('admin-ml-job-text');

  if (btn) btn.disabled = true;
  if (banner) {
    banner.className = 'admin-state-banner loading';
    banner.classList.remove('hidden');
  }
  if (txt) txt.textContent = 'Queuing background retraining job...';

  try {
    const res = await fetch(`${API_BASE_URL}/admin/ml-models/retrain`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({})
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Failed to queue retraining job');
    }
    const data = await res.json();
    if (txt) txt.textContent = `Job ${data.job_id} queued — training classical TF-IDF classifiers...`;
    _pollMlRetrainJob(data.job_id);
  } catch (err) {
    if (btn) btn.disabled = false;
    if (banner) banner.className = 'admin-state-banner error';
    if (txt) txt.textContent = `Retrain error: ${err.message}`;
  }
}

function _pollMlRetrainJob(jobId) {
  if (adminMlPollTimer) clearInterval(adminMlPollTimer);
  const btn = document.getElementById('btn-admin-ml-retrain');
  const banner = document.getElementById('admin-ml-job-banner');
  const txt = document.getElementById('admin-ml-job-text');

  adminMlPollTimer = setInterval(async () => {
    try {
      const res = await fetch(`${API_BASE_URL}/admin/ml-models/jobs/${jobId}`, {
        method: 'GET',
        headers: getAuthHeaders()
      });
      if (!res.ok) return;
      const st = await res.json();
      if (st.status === 'completed' || st.status === 'failed') {
        clearInterval(adminMlPollTimer);
        adminMlPollTimer = null;
        if (btn) btn.disabled = false;
        if (st.status === 'completed' && st.activated) {
          if (banner) banner.className = 'admin-state-banner loading';
          if (txt) txt.textContent = `Job ${jobId} completed and activated new model versions.`;
          showToast('Retrain completed & new model activated.', 'success');
        } else {
          if (banner) banner.className = 'admin-state-banner error';
          if (txt) txt.textContent = `Job ${jobId} failed / below threshold — previous active models preserved. (${st.error || ''})`;
          showToast('Retrain failed threshold gate; previous models kept.', 'warning');
        }
        loadAdminMlModels();
      } else if (txt) {
        txt.textContent = `Job ${jobId} status: ${st.status}...`;
      }
    } catch (e) {
      console.debug('Poll ML job error:', e);
    }
  }, 2000);
}

async function rollbackAdminMlModel(modelKey) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/ml-models/${encodeURIComponent(modelKey)}/rollback`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Rollback failed');
    showToast(`Rolled back ${modelKey} to ${data.restored_version}.`, 'success');
    loadAdminMlModels();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

// ==============================================================================
// ADMIN STEP 3D: SKILLS & ROLES CRUD, SETTINGS (MIX & WEIGHTS), AUDIT LOG
// ==============================================================================

let adminAuditCurrentPage = 1;
let adminAuditTotalCount = 0;
let adminSkillsCache = [];
let adminRolesCache = [];
let adminSettingsCache = null;

async function loadAdminSkillsRoles() {
  const skTbody = document.getElementById('admin-skills-tbody');
  const rlTbody = document.getElementById('admin-roles-tbody');
  if (skTbody) skTbody.innerHTML = '<tr><td colspan="6" class="text-center py-4">Loading skills from MySQL...</td></tr>';
  if (rlTbody) rlTbody.innerHTML = '<tr><td colspan="5" class="text-center py-4">Loading role mappings from MySQL...</td></tr>';
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills-roles`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    adminSkillsCache = data.skills || [];
    adminRolesCache = data.roles || [];

    const skBadge = document.getElementById('admin-skills-count-badge');
    if (skBadge) skBadge.textContent = `${adminSkillsCache.length} skills`;
    const rlBadge = document.getElementById('admin-roles-count-badge');
    if (rlBadge) rlBadge.textContent = `${adminRolesCache.length} roles`;

    if (skTbody) {
      if (!adminSkillsCache.length) {
        skTbody.innerHTML = '<tr><td colspan="6" class="text-center py-4">No skills found in MySQL.</td></tr>';
      } else {
        skTbody.innerHTML = adminSkillsCache.map(sk => {
          const aliasChips = (sk.synonyms || []).map(ss =>
            `<span class="badge badge-neutral-subtle" style="margin:2px;display:inline-flex;align-items:center;gap:4px;">
              ${escapeHtml(ss.alias)}
              <button type="button" onclick="deleteAdminSkillSynonym(${ss.id})" title="Delete alias" style="border:none;background:none;cursor:pointer;color:inherit;font-weight:700;">×</button>
            </span>`
          ).join('');
          return `
            <tr>
              <td><strong>${escapeHtml(sk.canonical_name)}</strong></td>
              <td>${escapeHtml(sk.category)}</td>
              <td>
                <div style="margin-bottom:4px;">${aliasChips || '<span style="color:var(--admin-text-muted);font-size:0.75rem;">No aliases</span>'}</div>
                <div style="display:flex;gap:4px;align-items:center;">
                  <input type="text" id="admin-add-alias-input-${sk.id}" class="admin-search-input" placeholder="+ alias" style="max-width:130px;padding:3px 8px;font-size:0.75rem;" />
                  <button type="button" class="btn btn-secondary btn-sm" onclick="addAdminSkillSynonym(${sk.id})">Add</button>
                </div>
              </td>
              <td>${Number(sk.question_count || 0)}</td>
              <td><span class="status-pill ${sk.is_active ? 'status-active' : 'status-inactive'}">${sk.is_active ? 'Active' : 'Inactive'}</span></td>
              <td style="text-align:right;white-space:nowrap;">
                <button type="button" class="btn btn-secondary btn-sm" onclick="toggleAdminSkillActive(${sk.id}, ${!sk.is_active})">${sk.is_active ? 'Disable' : 'Enable'}</button>
                <button type="button" class="btn btn-danger btn-sm" onclick="deleteAdminSkill(${sk.id}, '${escapeHtml(sk.canonical_name).replace(/'/g, "\\'")}')">Delete</button>
              </td>
            </tr>
          `;
        }).join('');
      }
    }

    if (rlTbody) {
      if (!adminRolesCache.length) {
        rlTbody.innerHTML = '<tr><td colspan="5" class="text-center py-4">No roles found in MySQL.</td></tr>';
      } else {
        rlTbody.innerHTML = adminRolesCache.map(r => `
          <tr>
            <td>
              <strong>${escapeHtml(r.canonical_role)}</strong>
              <div><span class="badge badge-primary-subtle">${escapeHtml(r.ui_chip_label)}</span></div>
            </td>
            <td style="font-size:0.78rem;">
              <div><strong>Pools:</strong> ${escapeHtml((r.dataset_roles || []).join(', '))}</div>
              <div><strong>Fallback:</strong> ${escapeHtml((r.fallback_roles || []).join(', '))}</div>
            </td>
            <td>
              <input type="text" id="admin-role-kws-${r.id}" class="admin-search-input" value="${escapeHtml((r.keywords || []).join(', '))}" style="font-size:0.78rem;width:100%;" />
            </td>
            <td><span class="status-pill ${r.is_active ? 'status-active' : 'status-inactive'}">${r.is_active ? 'Active' : 'Inactive'}</span></td>
            <td style="text-align:right;white-space:nowrap;">
              <button type="button" class="btn btn-primary btn-sm" onclick="saveAdminRoleKeywords(${r.id})">Save</button>
              <button type="button" class="btn btn-danger btn-sm" onclick="deleteAdminRole(${r.id}, '${escapeHtml(r.canonical_role).replace(/'/g, "\\'")}')">Delete</button>
            </td>
          </tr>
        `).join('');
      }
    }
  } catch (err) {
    if (skTbody) skTbody.innerHTML = `<tr><td colspan="6" class="text-center py-4" style="color:var(--danger, #DC2626);">Error loading skills: ${escapeHtml(err.message)}</td></tr>`;
    if (rlTbody) rlTbody.innerHTML = `<tr><td colspan="5" class="text-center py-4" style="color:var(--danger, #DC2626);">Error loading roles: ${escapeHtml(err.message)}</td></tr>`;
  }
}

async function createAdminSkillFromForm() {
  const name = (document.getElementById('admin-new-skill-name')?.value || '').trim();
  const category = (document.getElementById('admin-new-skill-category')?.value || '').trim() || 'resume_core';
  const aliasesRaw = (document.getElementById('admin-new-skill-aliases')?.value || '').trim();
  const minTarget = parseInt(document.getElementById('admin-new-skill-target')?.value || '20', 10) || 20;
  if (!name) return showToast('Enter a canonical skill name.', 'warning');

  const aliases = aliasesRaw ? aliasesRaw.split(',').map(x => x.trim()).filter(Boolean) : [];
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ canonical_name: name, category, min_target_questions: minTarget, is_active: true, aliases })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Failed to add skill');
    showToast(`Skill '${name}' created in MySQL.`, 'success');
    document.getElementById('admin-new-skill-name').value = '';
    document.getElementById('admin-new-skill-aliases').value = '';
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function addAdminSkillSynonym(skillId) {
  const inp = document.getElementById(`admin-add-alias-input-${skillId}`);
  const alias = (inp?.value || '').trim();
  if (!alias) return showToast('Enter an alias first.', 'warning');
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills/${skillId}/synonyms`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ alias })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Failed to add alias');
    showToast(`Synonym '${alias}' added.`, 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function deleteAdminSkillSynonym(synId) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/synonyms/${synId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Failed to delete synonym');
    showToast('Synonym removed.', 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function toggleAdminSkillActive(skillId, nextState) {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills/${skillId}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ is_active: nextState })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Failed to update skill');
    showToast('Skill status updated.', 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function deleteAdminSkill(skillId, name) {
  if (!confirm(`Delete canonical skill '${name}' and its aliases from MySQL?`)) return;
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills/${skillId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Delete failed');
    showToast(`Skill '${name}' deleted.`, 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function createAdminRoleFromForm() {
  const canonical_role = (document.getElementById('admin-new-role-name')?.value || '').trim();
  const ui_chip_label = (document.getElementById('admin-new-role-chip')?.value || '').trim();
  const dsRaw = (document.getElementById('admin-new-role-ds')?.value || '').trim();
  const kwsRaw = (document.getElementById('admin-new-role-kws')?.value || '').trim();
  if (!canonical_role || !ui_chip_label) return showToast('Role name and chip label are required.', 'warning');
  const dataset_roles = dsRaw ? dsRaw.split(',').map(x => x.trim()).filter(Boolean) : [canonical_role];
  const keywords = kwsRaw ? kwsRaw.split(',').map(x => x.trim()).filter(Boolean) : [];
  try {
    const res = await fetch(`${API_BASE_URL}/admin/roles`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ canonical_role, ui_chip_label, dataset_roles, fallback_roles: ['Software Engineer'], keywords, is_active: true })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Failed to add role');
    showToast(`Role '${canonical_role}' created.`, 'success');
    document.getElementById('admin-new-role-name').value = '';
    document.getElementById('admin-new-role-chip').value = '';
    document.getElementById('admin-new-role-ds').value = '';
    document.getElementById('admin-new-role-kws').value = '';
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function saveAdminRoleKeywords(roleId) {
  const raw = document.getElementById(`admin-role-kws-${roleId}`)?.value || '';
  const keywords = raw.split(',').map(x => x.trim()).filter(Boolean);
  try {
    const res = await fetch(`${API_BASE_URL}/admin/roles/${roleId}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ keywords })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Update failed');
    showToast('Role skill keywords saved to MySQL.', 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function deleteAdminRole(roleId, name) {
  if (!confirm(`Delete role mapping '${name}'?`)) return;
  try {
    const res = await fetch(`${API_BASE_URL}/admin/roles/${roleId}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Delete failed');
    showToast(`Role '${name}' deleted.`, 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function syncSkillsRolesFromYaml() {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills-roles/sync-from-yaml`, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    showToast('Reseeded skills, synonyms & roles from config YAML into MySQL.', 'success');
    loadAdminSkillsRoles();
  } catch (err) {
    showToast(err.message, 'error');
  }
}

async function exportSkillsRolesYaml() {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/skills-roles/export-yaml`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const blob = new Blob([`# skill_synonyms.yaml\n${data.skill_synonyms_yaml}\n# role_mapping.yaml\n${data.role_mapping_yaml}`], { type: 'text/yaml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'skills_roles_export.yaml';
    a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

function _recomputeAdminMixRowBadge(expLvl, diffLvl) {
  const e = parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-easy`)?.value || '0') || 0;
  const m = parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-medium`)?.value || '0') || 0;
  const h = parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-hard`)?.value || '0') || 0;
  const sum = e + m + h;
  const badge = document.getElementById(`mix-sum-${expLvl}-${diffLvl}`);
  if (badge) {
    const ok = Math.abs(sum - 100) < 0.01;
    badge.textContent = `${sum.toFixed(0)}%`;
    badge.className = `status-pill ${ok ? 'status-active' : 'status-inactive'}`;
  }
}

function _recomputeAdminWeightBadges() {
  const tSum = ['wt-tech-tfidf', 'wt-tech-kw', 'wt-tech-len'].reduce((acc, id) => acc + (parseFloat(document.getElementById(id)?.value || '0') || 0), 0);
  const bSum = ['wt-beh-tfidf', 'wt-beh-kw', 'wt-beh-len', 'wt-beh-star'].reduce((acc, id) => acc + (parseFloat(document.getElementById(id)?.value || '0') || 0), 0);
  const tEl = document.getElementById('admin-tech-weights-sum-badge');
  const bEl = document.getElementById('admin-beh-weights-sum-badge');
  if (tEl) tEl.textContent = `Sum: ${tSum.toFixed(2)} ${Math.abs(tSum - 1.0) <= 0.001 ? '✓' : '(!= 1.00)'}`;
  if (bEl) bEl.textContent = `Sum: ${bSum.toFixed(2)} ${Math.abs(bSum - 1.0) <= 0.001 ? '✓' : '(!= 1.00)'}`;
}

async function loadAdminSettings() {
  const mixTbody = document.getElementById('admin-settings-mix-tbody');
  const banner = document.getElementById('admin-settings-status-banner');
  const txt = document.getElementById('admin-settings-status-text');
  if (mixTbody) mixTbody.innerHTML = '<tr><td colspan="6" class="text-center py-4">Loading settings from MySQL...</td></tr>';
  if (banner) banner.classList.add('hidden');
  try {
    const res = await fetch(`${API_BASE_URL}/admin/settings`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    adminSettingsCache = data;

    const mix = data.difficulty_mix || {};
    const expOrder = ['entry', 'mid', 'senior', 'lead'];
    const diffOrder = ['beginner', 'medium', 'hard'];
    const rowsHtml = [];

    expOrder.forEach(expLvl => {
      const lvls = mix[expLvl] || {};
      diffOrder.forEach(diffLvl => {
        const cell = lvls[diffLvl] || { easy: 0, medium: 0, hard: 0 };
        const sum = Number(cell.easy || 0) + Number(cell.medium || 0) + Number(cell.hard || 0);
        const ok = Math.abs(sum - 100) < 0.01;
        rowsHtml.push(`
          <tr>
            <td style="text-transform:capitalize;"><strong>${escapeHtml(expLvl)}</strong></td>
            <td style="text-transform:capitalize;">${escapeHtml(diffLvl)}</td>
            <td><input type="number" min="0" max="100" step="1" id="mix-${expLvl}-${diffLvl}-easy" class="admin-search-input" value="${Number(cell.easy || 0)}" style="max-width:90px;" oninput="_recomputeAdminMixRowBadge('${expLvl}','${diffLvl}')" /></td>
            <td><input type="number" min="0" max="100" step="1" id="mix-${expLvl}-${diffLvl}-medium" class="admin-search-input" value="${Number(cell.medium || 0)}" style="max-width:90px;" oninput="_recomputeAdminMixRowBadge('${expLvl}','${diffLvl}')" /></td>
            <td><input type="number" min="0" max="100" step="1" id="mix-${expLvl}-${diffLvl}-hard" class="admin-search-input" value="${Number(cell.hard || 0)}" style="max-width:90px;" oninput="_recomputeAdminMixRowBadge('${expLvl}','${diffLvl}')" /></td>
            <td><span id="mix-sum-${expLvl}-${diffLvl}" class="status-pill ${ok ? 'status-active' : 'status-inactive'}">${sum.toFixed(0)}%</span></td>
          </tr>
        `);
      });
    });
    if (mixTbody) mixTbody.innerHTML = rowsHtml.join('');

    const tw = data.technical_weights || {};
    const bw = data.behavioral_weights || {};
    const setVal = (id, v) => { const el = document.getElementById(id); if (el) el.value = v ?? 0; };
    setVal('wt-tech-tfidf', tw.tfidf_similarity);
    setVal('wt-tech-kw', tw.keyword_coverage);
    setVal('wt-tech-len', tw.length_completeness);
    setVal('wt-beh-tfidf', bw.tfidf_similarity);
    setVal('wt-beh-kw', bw.keyword_coverage);
    setVal('wt-beh-len', bw.length_completeness);
    setVal('wt-beh-star', bw.star_structure);
    _recomputeAdminWeightBadges();
  } catch (err) {
    if (mixTbody) mixTbody.innerHTML = `<tr><td colspan="6" class="text-center py-4">Failed to load settings: ${escapeHtml(err.message)}</td></tr>`;
  }
}

async function saveAdminSettingsToDb() {
  const banner = document.getElementById('admin-settings-status-banner');
  const txt = document.getElementById('admin-settings-status-text');
  const expOrder = ['entry', 'mid', 'senior', 'lead'];
  const diffOrder = ['beginner', 'medium', 'hard'];
  const difficulty_mix = {};

  expOrder.forEach(expLvl => {
    difficulty_mix[expLvl] = {};
    diffOrder.forEach(diffLvl => {
      difficulty_mix[expLvl][diffLvl] = {
        easy: parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-easy`)?.value || '0') || 0,
        medium: parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-medium`)?.value || '0') || 0,
        hard: parseFloat(document.getElementById(`mix-${expLvl}-${diffLvl}-hard`)?.value || '0') || 0,
      };
    });
  });

  const technical_weights = {
    tfidf_similarity: parseFloat(document.getElementById('wt-tech-tfidf')?.value || '0') || 0,
    keyword_coverage: parseFloat(document.getElementById('wt-tech-kw')?.value || '0') || 0,
    length_completeness: parseFloat(document.getElementById('wt-tech-len')?.value || '0') || 0,
  };
  const behavioral_weights = {
    tfidf_similarity: parseFloat(document.getElementById('wt-beh-tfidf')?.value || '0') || 0,
    keyword_coverage: parseFloat(document.getElementById('wt-beh-kw')?.value || '0') || 0,
    length_completeness: parseFloat(document.getElementById('wt-beh-len')?.value || '0') || 0,
    star_structure: parseFloat(document.getElementById('wt-beh-star')?.value || '0') || 0,
  };

  try {
    const res = await fetch(`${API_BASE_URL}/admin/settings`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ difficulty_mix, technical_weights, behavioral_weights })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || `Validation failed (${res.status})`);
    if (banner) banner.className = 'admin-state-banner loading';
    if (txt) txt.textContent = 'Settings validated and saved to MySQL — active immediately in selector & semantic evaluator.';
    showToast('Settings updated in MySQL.', 'success');
    loadAdminSettings();
  } catch (err) {
    if (banner) banner.className = 'admin-state-banner error';
    if (txt) txt.textContent = err.message;
    showToast(err.message, 'error');
  }
}

async function exportAdminSettingsYaml() {
  try {
    const res = await fetch(`${API_BASE_URL}/admin/settings/export-yaml`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    const blob = new Blob([`# difficulty_mix.yaml\n${data.difficulty_mix_yaml}\n# scoring_weights.yaml\n${data.scoring_weights_yaml}`], { type: 'text/yaml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'settings_export.yaml';
    a.click();
    URL.revokeObjectURL(url);
  } catch (err) {
    showToast(err.message, 'error');
  }
}

let adminAuditItemsCache = [];

function getAuditActionBadgeClass(action) {
  const act = String(action || '').toUpperCase();
  if (act.includes('DELETE') || act.includes('DEACTIVATE') || act.includes('REMOVE')) return 'badge-danger-subtle';
  if (act.includes('CREATE') || act.includes('ADD') || act.includes('ACTIVATE') || act.includes('IMPORT')) return 'badge-success-subtle';
  if (act.includes('UPDATE') || act.includes('EDIT') || act.includes('TOGGLE') || act.includes('RETRAIN')) return 'badge-warning-subtle';
  return 'badge-primary-subtle';
}

function openAuditDetailModal(entryId) {
  const entry = adminAuditItemsCache.find(it => String(it.id) === String(entryId));
  const modal = document.getElementById('admin-audit-detail-modal');
  const body = document.getElementById('audit-modal-body');
  const sub = document.getElementById('audit-modal-sub');
  const copyBtn = document.getElementById('btn-audit-modal-copy');
  if (!modal || !body || !entry) return;

  const ts = entry.created_at ? new Date(entry.created_at).toLocaleString() : '—';
  const prettyJson = JSON.stringify(entry.details || {}, null, 2);
  if (sub) sub.textContent = `Entry #${entry.id} • ${ts}`;

  body.innerHTML = `
    <div class="audit-detail-meta-grid">
      <div class="audit-detail-meta-item">
        <span class="audit-meta-label">Admin</span>
        <span class="audit-meta-val">${escapeHtml(entry.admin_email || '—')}</span>
      </div>
      <div class="audit-detail-meta-item">
        <span class="audit-meta-label">Action</span>
        <span class="audit-meta-val"><span class="badge ${getAuditActionBadgeClass(entry.action)}">${escapeHtml(entry.action || '—')}</span></span>
      </div>
      <div class="audit-detail-meta-item">
        <span class="audit-meta-label">Entity</span>
        <span class="audit-meta-val"><code>${escapeHtml(entry.entity || '—')}</code></span>
      </div>
      <div class="audit-detail-meta-item">
        <span class="audit-meta-label">Target ID</span>
        <span class="audit-meta-val"><code>${escapeHtml(String(entry.target_id ?? '—'))}</code></span>
      </div>
    </div>
    <div class="audit-detail-json-wrap">
      <span class="audit-meta-label">Event Details (JSON)</span>
      <pre class="audit-json-pre">${escapeHtml(prettyJson)}</pre>
    </div>
  `;

  if (copyBtn) {
    copyBtn.onclick = async () => {
      try {
        await navigator.clipboard.writeText(prettyJson);
        showToast('Audit JSON copied to clipboard.', 'success');
      } catch (e) {
        showToast('Could not copy JSON.', 'warning');
      }
    };
  }
  modal.classList.remove('hidden');
}

function closeAuditDetailModal() {
  const modal = document.getElementById('admin-audit-detail-modal');
  if (modal) modal.classList.add('hidden');
}

async function loadAdminAuditLogs(page = 1) {
  adminAuditCurrentPage = page;
  const tbody = document.getElementById('admin-audit-tbody');
  if (tbody) {
    tbody.innerHTML = Array.from({ length: 5 }).map(() => `
      <tr class="admin-skeleton-row">
        <td><div class="skeleton-bar" style="width:42px;"></div></td>
        <td><div class="skeleton-bar" style="width:130px;"></div></td>
        <td><div class="skeleton-bar" style="width:150px;"></div></td>
        <td><div class="skeleton-bar" style="width:120px;"></div></td>
        <td><div class="skeleton-bar" style="width:75px;"></div></td>
        <td><div class="skeleton-bar" style="width:80px;"></div></td>
        <td><div class="skeleton-bar" style="width:170px;"></div></td>
        <td><div class="skeleton-bar" style="width:88px;margin-left:auto;"></div></td>
      </tr>
    `).join('');
  }
  const adm = document.getElementById('admin-audit-admin-filter')?.value || '';
  const act = document.getElementById('admin-audit-action-filter')?.value || 'All';
  const ent = document.getElementById('admin-audit-entity-filter')?.value || 'All';
  const sd = document.getElementById('admin-audit-start-date')?.value || '';
  const ed = document.getElementById('admin-audit-end-date')?.value || '';

  const params = new URLSearchParams({ page: String(page), page_size: '20' });
  if (adm.trim()) params.set('admin', adm.trim());
  if (act && act !== 'All') params.set('action', act);
  if (ent && ent !== 'All') params.set('entity', ent);
  if (sd) params.set('start_date', sd);
  if (ed) params.set('end_date', ed);

  try {
    const res = await fetch(`${API_BASE_URL}/admin/audit-logs?${params.toString()}`, {
      method: 'GET',
      headers: getAuthHeaders()
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    adminAuditTotalCount = data.total_count || 0;

    const actSel = document.getElementById('admin-audit-action-filter');
    if (actSel && Array.isArray(data.available_actions)) {
      const cur = actSel.value || 'All';
      actSel.innerHTML = `<option value="All">All Actions</option>` + data.available_actions.map(a => `<option value="${escapeHtml(a)}"${a === cur ? ' selected' : ''}>${escapeHtml(a)}</option>`).join('');
    }
    const entSel = document.getElementById('admin-audit-entity-filter');
    if (entSel && Array.isArray(data.available_entities)) {
      const curE = entSel.value || 'All';
      entSel.innerHTML = `<option value="All">All Entities</option>` + data.available_entities.map(e => `<option value="${escapeHtml(e)}"${e === curE ? ' selected' : ''}>${escapeHtml(e)}</option>`).join('');
    }

    const totalBadge = document.getElementById('admin-audit-total-badge');
    if (totalBadge) totalBadge.textContent = `${adminAuditTotalCount.toLocaleString()} entries`;

    const items = data.items || [];
    adminAuditItemsCache = items;

    // Update 5 Audit Summary KPIs
    const nowMs = Date.now();
    let createCnt = 0, updateCnt = 0, deleteCnt = 0, recentCnt = 0;
    items.forEach(it => {
      const a = String(it.action || '').toUpperCase();
      if (a.includes('CREATE') || a.includes('ADD') || a.includes('IMPORT')) createCnt++;
      if (a.includes('UPDATE') || a.includes('EDIT') || a.includes('TOGGLE') || a.includes('RETRAIN')) updateCnt++;
      if (a.includes('DELETE') || a.includes('DEACTIVATE') || a.includes('REMOVE')) deleteCnt++;
      if (it.created_at && (nowMs - new Date(it.created_at).getTime()) <= 86400000) recentCnt++;
    });
    const setKpi = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = String(val); };
    setKpi('audit-kpi-total', adminAuditTotalCount.toLocaleString());
    setKpi('audit-kpi-creates', createCnt);
    setKpi('audit-kpi-updates', updateCnt);
    setKpi('audit-kpi-deletes', deleteCnt);
    setKpi('audit-kpi-recent', recentCnt);

    if (tbody) {
      if (!items.length) {
        tbody.innerHTML = '<tr><td colspan="8" class="admin-empty-cell">No audit entries match current filters.</td></tr>';
      } else {
        tbody.innerHTML = items.map(it => {
          const ts = it.created_at ? new Date(it.created_at).toLocaleString() : '—';
          const detStr = it.details ? JSON.stringify(it.details) : '{}';
          const badgeCls = getAuditActionBadgeClass(it.action);
          return `
            <tr>
              <td><span class="audit-id-pill">#${it.id}</span></td>
              <td class="audit-ts-cell">${escapeHtml(ts)}</td>
              <td class="audit-admin-cell">${escapeHtml(it.admin_email || '')}</td>
              <td><span class="badge ${badgeCls}">${escapeHtml(it.action || '')}</span></td>
              <td><code class="audit-entity-code">${escapeHtml(it.entity || '')}</code></td>
              <td class="audit-target-cell">${escapeHtml(String(it.target_id ?? '—'))}</td>
              <td><div class="audit-details-preview" title="${escapeHtml(detStr)}">${escapeHtml(detStr)}</div></td>
              <td style="text-align:right;">
                <button type="button" class="btn btn-outline btn-xs btn-audit-view" data-audit-id="${it.id}">View Details</button>
              </td>
            </tr>
          `;
        }).join('');
        tbody.querySelectorAll('.btn-audit-view').forEach(btn => {
          btn.onclick = () => openAuditDetailModal(btn.getAttribute('data-audit-id'));
        });
      }
    }

    const pInfo = document.getElementById('admin-audit-page-info');
    if (pInfo) pInfo.textContent = `Page ${page} (${adminAuditTotalCount} entries total)`;
    const pBtn = document.getElementById('btn-admin-audit-prev');
    const nBtn = document.getElementById('btn-admin-audit-next');
    if (pBtn) pBtn.disabled = page <= 1;
    if (nBtn) nBtn.disabled = (page * 20) >= adminAuditTotalCount;
  } catch (err) {
    if (tbody) tbody.innerHTML = `<tr><td colspan="8" class="admin-error-cell">Failed to load audit logs: ${escapeHtml(err.message)}</td></tr>`;
  }
}

function closeMobileNav() {
  const drawer = document.getElementById('mobile-nav-drawer');
  if (drawer) drawer.classList.add('hidden');
}

/* ==========================================================================
   STANDALONE CANDIDATE PROFILE PAGE LOGIC (#view-profile)
   ========================================================================== */

let isProfileFormDirty = false;

function markProfileFormDirty() {
  isProfileFormDirty = true;
  const saveBtn = document.getElementById('btn-save-profile-page');
  const statusText = document.getElementById('prof-form-status-text');
  if (saveBtn) saveBtn.disabled = false;
  if (statusText) statusText.innerHTML = '<span style="color: var(--primary, #5B4BFF); font-weight: 500;">Unsaved changes</span>';
}

function clearProfileFormDirty() {
  isProfileFormDirty = false;
  const saveBtn = document.getElementById('btn-save-profile-page');
  const statusText = document.getElementById('prof-form-status-text');
  if (saveBtn) saveBtn.disabled = true;
  if (statusText) statusText.innerHTML = '<span>All changes saved to your candidate account.</span>';
}

function setupTagInput(containerId, chipsListId, inputId, hiddenInputId, counterId, itemLabel) {
  const container = document.getElementById(containerId);
  const chipsList = document.getElementById(chipsListId);
  const textInput = document.getElementById(inputId);
  const hiddenInput = document.getElementById(hiddenInputId);
  const counter = document.getElementById(counterId);
  if (!container || !chipsList || !textInput || !hiddenInput) return;

  function getTags() {
    return (hiddenInput.value || '').split(',').map(s => s.trim()).filter(Boolean);
  }

  function setTags(tags) {
    const seen = new Set();
    const unique = [];
    tags.forEach(t => {
      const lower = t.toLowerCase();
      if (!seen.has(lower) && t.length > 0) {
        seen.add(lower);
        unique.push(t);
      }
    });
    hiddenInput.value = unique.join(', ');
    render();
    markProfileFormDirty();
  }

  function render() {
    const tags = getTags();
    chipsList.innerHTML = '';
    tags.forEach((tag, idx) => {
      const chip = document.createElement('span');
      chip.className = 'tag-chip-item';
      chip.innerHTML = `
        <span>${escapeHtml(tag)}</span>
        <button type="button" class="tag-chip-remove" aria-label="Remove ${escapeHtml(tag)}" title="Remove ${escapeHtml(tag)}">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      `;
      chip.querySelector('.tag-chip-remove').onclick = (e) => {
        e.stopPropagation();
        const current = getTags();
        current.splice(idx, 1);
        setTags(current);
      };
      chipsList.appendChild(chip);
    });
    if (counter) counter.textContent = `${tags.length} ${itemLabel}${tags.length === 1 ? '' : 's'}`;
  }

  function addTag(val) {
    if (!val) return;
    const pieces = val.split(/[, \n]+/).map(s => s.trim()).filter(Boolean);
    if (!pieces.length) return;
    const current = getTags();
    setTags([...current, ...pieces]);
    textInput.value = '';
  }

  textInput.onkeydown = (e) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      addTag(textInput.value);
    } else if (e.key === 'Backspace' && !textInput.value) {
      const current = getTags();
      if (current.length) {
        current.pop();
        setTags(current);
      }
    }
  };

  textInput.onblur = () => {
    if (textInput.value.trim()) {
      addTag(textInput.value.trim());
    }
  };

  textInput.onpaste = (e) => {
    const pasteText = (e.clipboardData || window.clipboardData).getData('text');
    if (pasteText && (pasteText.includes(',') || pasteText.includes('\n'))) {
      e.preventDefault();
      addTag(pasteText);
    }
  };

  container.onclick = () => textInput.focus();
  render();
}

async function initProfilePage() {
  if (!authToken) return;

  // 1. Fetch fresh profile and authenticated user identity
  if (!userProfile) {
    await loadUserProfile();
  }
  if (!currentUser) {
    try {
      const meRes = await fetch(`${API_BASE_URL}/auth/me`, { headers: getAuthHeaders() });
      if (meRes.ok) currentUser = await meRes.json();
    } catch (e) {
      console.warn('Failed to fetch /auth/me in initProfilePage:', e);
    }
  }

  // 2. Canonical Identity: Authenticated User Object
  const userName = (currentUser && (currentUser.full_name || currentUser.name)) || (userProfile && userProfile.name) || 'Candidate';
  const userEmail = (currentUser && currentUser.email) || 'candidate@example.com';
  const userRole = (userProfile && userProfile.target_role) || 'Software Engineer';
  const userExp = (userProfile && userProfile.experience_type) || 'Mid Level';
  const userDiff = (userProfile && userProfile.interview_difficulty) || 'Intermediate';
  const userEdu = (userProfile && userProfile.education) || '';
  const userCollege = (userProfile && userProfile.college) || '';
  const userYears = (userProfile && userProfile.years_of_experience !== undefined) ? parseFloat(userProfile.years_of_experience) : 1.5;
  const userSkills = (userProfile && userProfile.skills) ? userProfile.skills : '';
  const userLangs = (userProfile && userProfile.programming_languages) ? userProfile.programming_languages : '';
  const userProjects = (userProfile && userProfile.projects) ? userProfile.projects : '';
  const userAvatar = (userProfile && userProfile.avatar_url) || (currentUser && currentUser.avatar_url) || 'assets/illustrations/candidate_avatar.png';

  // Summary Card elements
  const nameDisp = document.getElementById('profile-page-name-display');
  if (nameDisp) nameDisp.textContent = userName;

  const emailDisp = document.getElementById('profile-page-email-display');
  if (emailDisp) emailDisp.textContent = userEmail;

  const roleBadge = document.getElementById('profile-page-role-badge');
  if (roleBadge) roleBadge.textContent = userRole;

  const expBadge = document.getElementById('profile-page-exp-badge');
  if (expBadge) expBadge.textContent = userExp;

  const diffDisp = document.getElementById('profile-page-diff-display');
  if (diffDisp) diffDisp.textContent = userDiff;

  const eduDisp = document.getElementById('profile-page-edu-display');
  if (eduDisp) {
    const formattedEdu = formatDegreeString(userEdu);
    if (formattedEdu && userCollege) eduDisp.textContent = `${formattedEdu} · ${userCollege}`;
    else if (formattedEdu || userCollege) eduDisp.textContent = formattedEdu || userCollege;
    else eduDisp.textContent = 'Not specified';
  }

  // Update Avatar
  const profAvatar = document.getElementById('profile-page-avatar');
  if (profAvatar) profAvatar.src = userAvatar;

  // 3. Populate Form Inputs & Ensure Select Options Include Saved Values
  const inName = document.getElementById('prof-page-name');
  if (inName) inName.value = userName;

  const inRole = document.getElementById('prof-page-target-role');
  if (inRole) {
    let foundRole = Array.from(inRole.options).some(o => o.value.toLowerCase() === (userRole || '').toLowerCase());
    if (!foundRole && userRole) {
      const opt = document.createElement('option');
      opt.value = userRole;
      opt.textContent = userRole;
      inRole.appendChild(opt);
    }
    inRole.value = userRole;
  }

  const inExp = document.getElementById('prof-page-exp-type');
  if (inExp) {
    let foundExp = Array.from(inExp.options).some(o => o.value.toLowerCase() === (userExp || '').toLowerCase());
    if (!foundExp && userExp) {
      const opt = document.createElement('option');
      opt.value = userExp;
      opt.textContent = userExp;
      inExp.appendChild(opt);
    }
    inExp.value = userExp;
  }

  const inYears = document.getElementById('prof-page-years-exp');
  if (inYears) inYears.value = userYears;

  const inDiff = document.getElementById('prof-page-difficulty');
  if (inDiff) inDiff.value = userDiff;

  const inSkillsHidden = document.getElementById('prof-page-skills');
  if (inSkillsHidden) inSkillsHidden.value = userSkills;

  const inLangsHidden = document.getElementById('prof-page-languages');
  if (inLangsHidden) inLangsHidden.value = userLangs;

  const inProjects = document.getElementById('prof-page-projects');
  if (inProjects) inProjects.value = userProjects;

  const inEdu = document.getElementById('prof-page-education');
  if (inEdu) inEdu.value = formatDegreeString(userEdu);

  const inCollege = document.getElementById('prof-page-college');
  if (inCollege) inCollege.value = userCollege;

  // Initialize Interactive Tag Inputs
  setupTagInput('prof-skills-taginput-box', 'prof-skills-chips-list', 'prof-tag-input-skills', 'prof-page-skills', 'prof-skills-count', 'skill');
  setupTagInput('prof-langs-taginput-box', 'prof-langs-chips-list', 'prof-tag-input-langs', 'prof-page-languages', 'prof-langs-count', 'language');

  // Track Form Changes for Dirty State
  ['prof-page-name', 'prof-page-target-role', 'prof-page-exp-type', 'prof-page-years-exp', 'prof-page-difficulty', 'prof-page-projects', 'prof-page-education', 'prof-page-college'].forEach(id => {
    const el = document.getElementById(id);
    if (el) {
      el.oninput = () => markProfileFormDirty();
      el.onchange = () => markProfileFormDirty();
    }
  });

  // Soft hint for Years of Experience vs Experience Level
  function checkExpConflict() {
    const hint = document.getElementById('prof-years-hint');
    if (!hint || !inExp || !inYears) return;
    const lvl = inExp.value;
    const yrs = parseFloat(inYears.value) || 0;
    if (lvl === 'Mid Level' && (yrs < 1.5 || yrs > 5.0)) {
      hint.textContent = 'Mid level is typically 2–4 years (soft hint)';
      hint.style.display = 'block';
    } else if (lvl === 'Senior' && yrs < 4.0) {
      hint.textContent = 'Senior roles typically require 5+ years';
      hint.style.display = 'block';
    } else if (lvl === 'Fresher' && yrs > 1.5) {
      hint.textContent = 'Fresher level is typically 0–1 years';
      hint.style.display = 'block';
    } else {
      hint.textContent = '';
      hint.style.display = 'none';
    }
  }
  if (inYears) inYears.addEventListener('input', checkExpConflict);
  if (inExp) inExp.addEventListener('change', checkExpConflict);
  checkExpConflict();

  clearProfileFormDirty();

  // 4. Attached Resume Information
  const hasResume = !!(userProfile && userProfile.resume_filename);
  const fnameEl = document.getElementById('profile-attached-filename');
  if (fnameEl) fnameEl.textContent = hasResume ? userProfile.resume_filename : 'No resume uploaded yet';

  const resStatus = document.getElementById('profile-resume-status-badge');
  if (resStatus) {
    if (hasResume) {
      resStatus.textContent = 'Active · parsed';
      resStatus.className = 'badge-custom badge-success';
    } else {
      resStatus.textContent = 'Not uploaded';
      resStatus.className = 'badge-custom badge-neutral';
    }
  }

  const attachedActions = document.getElementById('profile-attached-actions');
  if (attachedActions) {
    attachedActions.style.display = hasResume ? 'flex' : 'none';
  }

  // Bind Replace button to file dialog
  const replaceBtn = document.getElementById('btn-replace-attached-resume');
  const resumeFileInput = document.getElementById('profile-page-resume-file');
  if (replaceBtn && resumeFileInput) {
    replaceBtn.onclick = () => resumeFileInput.click();
  }

  // Bind Remove Resume with Accessible Modal Dialog
  const removeResumeBtn = document.getElementById('btn-remove-attached-resume');
  const removeModal = document.getElementById('resume-remove-modal');
  const cancelRemoveBtn = document.getElementById('btn-cancel-remove-resume');
  const confirmRemoveBtn = document.getElementById('btn-confirm-remove-resume');

  if (removeResumeBtn && removeModal) {
    removeResumeBtn.onclick = () => {
      removeModal.classList.remove('hidden');
      if (cancelRemoveBtn) cancelRemoveBtn.focus();
    };
  }

  if (cancelRemoveBtn && removeModal) {
    cancelRemoveBtn.onclick = () => removeModal.classList.add('hidden');
  }

  if (confirmRemoveBtn && removeModal) {
    confirmRemoveBtn.onclick = async () => {
      removeModal.classList.add('hidden');
      try {
        const delRes = await fetch(`${API_BASE_URL}/profile/resume`, {
          method: 'DELETE',
          headers: getAuthHeaders()
        });
        if (!delRes.ok) throw new Error('Failed to remove resume');
        const data = await delRes.json();
        userProfile = data.profile || data;
        showToast('Attached resume removed successfully.', 'success');
        initProfilePage();
        updateDashboardStats();
      } catch (err) {
        showToast(`Error removing resume: ${err.message}`, 'error');
      }
    };
  }

  // Close modal on Escape key
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && removeModal && !removeModal.classList.contains('hidden')) {
      removeModal.classList.add('hidden');
    }
  });

  // Bind Change Avatar button
  const changeAvatarBtn = document.getElementById('btn-change-avatar');
  const avatarFileInput = document.getElementById('profile-avatar-file-input');
  if (changeAvatarBtn && avatarFileInput && !changeAvatarBtn._bound) {
    changeAvatarBtn._bound = true;
    changeAvatarBtn.onclick = () => avatarFileInput.click();
    avatarFileInput.onchange = async (e) => {
      if (e.target.files && e.target.files.length > 0) {
        await handleProfileAvatarUpload(e.target.files[0]);
        e.target.value = '';
      }
    };
  }

  // Render AI-Detected Skills Cloud (A7 Deduplicated)
  renderProfileSkillsCloud(userSkills, userLangs);

  // 5. Bind Form Submission
  const form = document.getElementById('profile-page-form');
  if (form && !form._bound) {
    form._bound = true;
    form.addEventListener('submit', async (e) => {
      e.preventDefault();

      const nameVal = document.getElementById('prof-page-name')?.value.trim();
      if (!nameVal) {
        showToast('Please enter your full name.', 'warning');
        return;
      }

      const yearsVal = parseFloat(document.getElementById('prof-page-years-exp')?.value);
      if (isNaN(yearsVal) || yearsVal < 0 || yearsVal > 50) {
        showToast('Years of experience must be a valid number between 0 and 50.', 'warning');
        return;
      }

      const saveBtn = document.getElementById('btn-save-profile-page');
      const spinner = document.getElementById('save-spinner');
      const btnText = document.getElementById('save-btn-text');
      if (saveBtn) {
        saveBtn.disabled = true;
        if (spinner) spinner.classList.remove('hidden');
        if (btnText) btnText.textContent = 'Saving...';
      }

      const payload = {
        name: nameVal,
        target_role: document.getElementById('prof-page-target-role')?.value.trim() || 'Software Engineer',
        experience_type: document.getElementById('prof-page-exp-type')?.value || 'Mid Level',
        years_of_experience: yearsVal,
        interview_difficulty: document.getElementById('prof-page-difficulty')?.value || 'Intermediate',
        skills: document.getElementById('prof-page-skills')?.value.trim() || '',
        programming_languages: document.getElementById('prof-page-languages')?.value.trim() || '',
        projects: document.getElementById('prof-page-projects')?.value.trim() || '',
        education: document.getElementById('prof-page-education')?.value.trim() || '',
        college: document.getElementById('prof-page-college')?.value.trim() || ''
      };

      try {
        const res = await fetch(`${API_BASE_URL}/profile`, {
          method: 'PUT',
          headers: getAuthHeaders(),
          body: JSON.stringify(payload)
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || `Profile update failed (${res.status})`);
        }
        userProfile = await res.json();
        if (currentUser) {
          currentUser.full_name = payload.name;
        }
        showToast('Profile saved successfully!', 'success');
        clearProfileFormDirty();
        updateAuthWidget();
        initProfilePage();
        updateDashboardStats();
      } catch (err) {
        showToast(`Error saving profile: ${err.message}`, 'error');
      } finally {
        if (saveBtn) {
          saveBtn.disabled = !isProfileFormDirty;
          if (spinner) spinner.classList.add('hidden');
          if (btnText) btnText.textContent = 'Save changes';
        }
      }
    });
  }

  // Bind Reset button
  const resetBtn = document.getElementById('btn-reset-profile-page');
  if (resetBtn && !resetBtn._bound) {
    resetBtn._bound = true;
    resetBtn.onclick = async () => {
      if (isProfileFormDirty) {
        if (!confirm('Discard all unsaved changes to your profile?')) return;
      }
      userProfile = await loadUserProfile();
      initProfilePage();
      showToast('Profile restored to saved state.', 'info');
    };
  }

  // 6. Resume Dropzone Upload
  const dropzone = document.getElementById('profile-page-resume-dropzone');
  const fileInput = document.getElementById('profile-page-resume-file');
  if (dropzone && fileInput && !dropzone._bound) {
    dropzone._bound = true;
    dropzone.addEventListener('click', () => fileInput.click());
    dropzone.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        fileInput.click();
      }
    });
    fileInput.addEventListener('change', async (e) => {
      if (e.target.files && e.target.files.length > 0) {
        await handleProfilePageResumeUpload(e.target.files[0]);
        e.target.value = '';
      }
    });

    ['dragenter', 'dragover'].forEach(evt => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.add('dragover');
      });
    });

    ['dragleave', 'drop'].forEach(evt => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropzone.classList.remove('dragover');
      });
    });

    dropzone.addEventListener('drop', async (e) => {
      const dt = e.dataTransfer;
      if (dt && dt.files && dt.files.length > 0) {
        await handleProfilePageResumeUpload(dt.files[0]);
      }
    });
  }

  // 7. Navigation Buttons
  const backBtn = document.getElementById('btn-profile-back-dash');
  if (backBtn) backBtn.onclick = () => navigateToView('dashboard');

  const toAnalyticsBtn = document.getElementById('btn-profile-to-analytics');
  if (toAnalyticsBtn) toAnalyticsBtn.onclick = () => navigateToView('analytics');

  const profStartInterviewBtn = document.getElementById('btn-profile-start-interview');
  if (profStartInterviewBtn) profStartInterviewBtn.onclick = () => openInterviewSetup();
}

function renderProfileSkillsCloud(skillsString, langsString) {
  const container = document.getElementById('profile-page-skills-tags');
  const heading = document.getElementById('ai-detected-skills-heading');
  const showMoreBtn = document.getElementById('btn-show-more-skills');
  if (!container) return;

  const raw = [...(langsString || '').split(','), ...(skillsString || '').split(',')];
  const seen = new Set();
  const deduped = [];
  raw.forEach(s => {
    const trimmed = s.trim();
    if (trimmed && !seen.has(trimmed.toLowerCase())) {
      seen.add(trimmed.toLowerCase());
      deduped.push(trimmed);
    }
  });

  if (heading) {
    heading.textContent = `AI-detected skills (${deduped.length})`;
  }

  if (deduped.length === 0) {
    container.innerHTML = '<span class="chip-neutral chip-placeholder">Upload a resume or save skills to populate tags</span>';
    if (showMoreBtn) showMoreBtn.classList.add('hidden');
    return;
  }

  let expanded = showMoreBtn ? showMoreBtn.getAttribute('aria-expanded') === 'true' : false;
  const limit = expanded ? deduped.length : 12;
  const visible = deduped.slice(0, limit);

  container.innerHTML = visible.map(skill => `<span class="chip-neutral">${escapeHtml(skill)}</span>`).join('');

  if (showMoreBtn) {
    if (deduped.length > 12) {
      showMoreBtn.classList.remove('hidden');
      const remaining = deduped.length - 12;
      showMoreBtn.querySelector('span').textContent = expanded ? 'Show fewer skills' : `Show ${remaining} more`;
      showMoreBtn.onclick = () => {
        const nextState = !expanded;
        showMoreBtn.setAttribute('aria-expanded', String(nextState));
        renderProfileSkillsCloud(skillsString, langsString);
      };
    } else {
      showMoreBtn.classList.add('hidden');
    }
  }
}


async function handleProfileAvatarUpload(file) {
  if (!file) return;
  const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp'];
  if (!validTypes.includes(file.type.toLowerCase())) {
    showToast('Invalid image type. Please select a PNG, JPG, or WebP file.', 'warning');
    return;
  }
  if (file.size > 5 * 1024 * 1024) {
    showToast('Image file too large. Maximum size is 5MB.', 'warning');
    return;
  }

  showToast('Uploading profile avatar...', 'info');

  try {
    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${API_BASE_URL}/profile/avatar`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: formData
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Avatar upload failed (${res.status})`);
    }

    const data = await res.json();
    if (userProfile) {
      userProfile.avatar_url = data.avatar_url;
    }

    const profAvatar = document.getElementById('profile-page-avatar');
    if (profAvatar) profAvatar.src = data.avatar_url;
    const mainAvatar = document.getElementById('profile-avatar-img');
    if (mainAvatar) mainAvatar.src = data.avatar_url;
    const navMini = document.getElementById('nav-user-avatar-mini');
    if (navMini) navMini.src = data.avatar_url;
    const npmdAvatar = document.getElementById('npmd-avatar-img');
    if (npmdAvatar) npmdAvatar.src = data.avatar_url;

    showToast('Profile avatar updated successfully!', 'success');
  } catch (err) {
    showToast(`Avatar upload error: ${err.message}`, 'error');
  }
}

async function handleProfilePageResumeUpload(file) {
  if (!file) return;
  const validExts = ['.pdf', '.docx', '.txt'];
  const ext = '.' + file.name.split('.').pop().toLowerCase();
  if (!validExts.includes(ext)) {
    showToast(`Invalid file type (${ext}). Please upload a .pdf, .docx, or .txt file.`, 'warning');
    return;
  }
  if (file.size > 10 * 1024 * 1024) {
    showToast('Resume file is too large. Maximum size is 10MB.', 'warning');
    return;
  }

  const idle = document.getElementById('prd-idle-content');
  const loading = document.getElementById('prd-loading-content');
  if (idle) idle.classList.add('hidden');
  if (loading) loading.classList.remove('hidden');

  const banner = document.getElementById('profile-parsing-status-banner');
  if (banner) {
    banner.classList.remove('hidden');
    banner.innerHTML = `
      <div class="banner-loading">
        <span style="display:inline-block;animation:spin 1s linear infinite">⏳</span>
        <span>Extracting skills, languages, and technical experience with AI parser...</span>
      </div>
    `;
  }

  try {
    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${API_BASE_URL}/profile/resume`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: formData
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Upload failed (${res.status})`);
    }

    const data = await res.json();
    userProfile = data.profile;

    const detectedSkills = (data.parsed_resume && data.parsed_resume.skills) ? data.parsed_resume.skills.length : 0;
    const detectedLangs = (data.parsed_resume && data.parsed_resume.programming_languages) ? data.parsed_resume.programming_languages.length : 0;

    if (banner) {
      banner.innerHTML = `
        <div class="banner-success">
          <span>✓</span>
          <span>Resume "<strong>${escapeHtml(data.filename)}</strong>" parsed successfully: ${detectedSkills} technical skills and ${detectedLangs} languages extracted.</span>
        </div>
      `;
    }

    showToast(`Resume "${data.filename}" uploaded and parsed successfully!`, 'success');
    initProfilePage();
    updateDashboardStats();
  } catch (err) {
    if (banner) {
      banner.innerHTML = `
        <div class="banner-error">
          <span>✕</span>
          <span>Resume parsing failed: ${escapeHtml(err.message)}</span>
        </div>
      `;
    }
    showToast(`Resume upload error: ${err.message}`, 'error');
  } finally {
    if (loading) loading.classList.add('hidden');
    if (idle) idle.classList.remove('hidden');
  }
}

/* ==========================================================================
   STANDALONE PERFORMANCE ANALYTICS PAGE LOGIC (#view-analytics)
   ========================================================================== */

function initAnalyticsPage() {
  const backBtn = document.getElementById('btn-analytics-back-dash');
  if (backBtn) backBtn.onclick = () => navigateToView('dashboard');

  const toProfileBtn = document.getElementById('btn-analytics-to-profile');
  if (toProfileBtn) toProfileBtn.onclick = () => navigateToView('profile');

  initProfileAnalyticsPage();
}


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

  // Topbar Theme Toggle Button is already bound once in initTheme

  // Live Answer Word Counter
  const liveInput = document.getElementById('live-answer-input');
  const wordCountEl = document.getElementById('ltp-word-count');
  if (liveInput && wordCountEl) {
    liveInput.addEventListener('input', () => {
      const words = liveInput.value.trim().split(/\s+/).filter(Boolean).length;
      wordCountEl.textContent = `${words} words`;
    });
  }
}

/**
 * Safely assigns a role value to #setup-role-select. If the role string
 * does not exist in the fixed dropdown options, normalizes common aliases
 * or appends a matching <option> so the dropdown never renders blank.
 */
function setSetupRoleValue(rawRole) {
  const cleaned = String(rawRole || '').trim();
  const chips = document.querySelectorAll('.setup-role-quick-chips .role-chip');
  if (!cleaned) {
    chips.forEach(c => {
      c.classList.remove('active');
      c.setAttribute('aria-checked', 'false');
    });
    currentInterviewConfig.target_role = '';
    return '';
  }

  const aliasMap = {
    'full stack engineer': 'Full Stack Developer',
    'fullstack developer': 'Full Stack Developer',
    'fullstack engineer': 'Full Stack Developer',
    'backend engineer': 'Backend Developer',
    'frontend engineer': 'Frontend Developer',
    'ml engineer': 'Data Scientist',
    'machine learning engineer': 'Data Scientist',
    'data analyst': 'Data Scientist',
    'sde': 'Software Engineer',
    'swe': 'Software Engineer',
    'site reliability engineer': 'DevOps Engineer',
    'sre': 'DevOps Engineer'
  };
  const normalized = aliasMap[cleaned.toLowerCase()] || cleaned;

  chips.forEach(c => {
    const isMatch = (c.dataset.role || '').toLowerCase() === normalized.toLowerCase();
    c.classList.toggle('active', isMatch);
    c.setAttribute('aria-checked', isMatch ? 'true' : 'false');
  });

  currentInterviewConfig.target_role = normalized;
  return normalized;
}

/**
 * Deterministically infers target role from parsed resume skills and metadata.
 * Matches config/role_mapping.yaml rules (e.g. Python+Django+PHP+Laravel+MySQL -> Backend Developer).
 */
function inferRoleFromResume(parsed) {
  if (!parsed || typeof parsed !== 'object') return null;

  const skills = (parsed.skills || []).map(s => String(s).toLowerCase());
  const textBlob = [
    skills.join(' '),
    String(parsed.profile_summary || '')
  ].join(' ').toLowerCase();

  if (!textBlob.trim()) {
    return (parsed.detected_role || parsed.target_role || 'Backend Developer').trim();
  }

  const feKws = ['html', 'html5', 'css', 'css3', 'javascript', 'typescript', 'react', 'angular', 'vue', 'next.js', 'tailwind', 'bootstrap', 'jquery'];
  const beKws = ['python', 'django', 'fastapi', 'flask', 'java', 'spring', 'c#', 'asp.net', 'php', 'laravel', 'node.js', 'express', 'mysql', 'postgresql', 'oracle', 'mongodb', 'redis', 'rest', 'sql'];
  const dsKws = ['machine learning', 'deep learning', 'data analysis', 'scikit-learn', 'pandas', 'numpy', 'pytorch', 'tensorflow', 'nlp', 'matplotlib', 'seaborn'];
  const devopsKws = ['docker', 'kubernetes', 'ci/cd', 'aws', 'azure', 'gcp', 'linux', 'terraform', 'nginx', 'cybersecurity'];
  const sweKws = ['oop', 'data structures', 'algorithms', 'git', 'c++', 'system design'];

  const countHits = (kws) => kws.filter(k => skills.some(s => s === k) || textBlob.includes(k)).length;
  const feHits = countHits(feKws);
  const beHits = countHits(beKws);
  const dsHits = countHits(dsKws);
  const devopsHits = countHits(devopsKws);
  const sweHits = countHits(sweKws);

  if (feHits >= 2 && beHits >= 2) return 'Full Stack Developer';

  const candidates = [
    ['Backend Developer', beHits],
    ['Frontend Developer', feHits],
    ['Data Scientist', dsHits],
    ['DevOps Engineer', devopsHits],
    ['Software Engineer', sweHits],
  ];
  candidates.sort((a, b) => b[1] - a[1]);
  if (candidates[0][1] > 0) return candidates[0][0];

  return (parsed.detected_role || parsed.target_role || 'Software Engineer').trim();
}

function renderConfusionMatrixHtmlTable(cmData) {
  if (!cmData || !Array.isArray(cmData.matrix) || !Array.isArray(cmData.labels)) return '';
  const labels = cmData.labels;
  const matrix = cmData.matrix;
  let html = '<table class="ml-cm-table"><thead><tr><th>True \\ Pred</th>';
  labels.forEach(l => { html += `<th>${escapeHtml(l)}</th>`; });
  html += '</tr></thead><tbody>';
  matrix.forEach((row, i) => {
    html += `<tr><th>${escapeHtml(labels[i] || '')}</th>`;
    row.forEach((val, j) => {
      const style = i === j ? 'font-weight:700;background:rgba(22,119,255,0.08);' : '';
      html += `<td style="${style}">${Number(val)}</td>`;
    });
    html += '</tr>';
  });
  html += '</tbody></table>';
  return html;
}

/**
 * Fetches and renders honest ML Engine metrics, split summaries, lift vs rule baseline,
 * and confusion matrices (images + numeric tables).
 */
async function initMlMetricsPage() {
  const refreshBtn = document.getElementById('btn-ml-metrics-refresh');
  if (refreshBtn && !refreshBtn._bound) {
    refreshBtn._bound = true;
    refreshBtn.onclick = () => initMlMetricsPage();
  }

  const disclosuresEl = document.getElementById('ml-disclosures-list');
  const splitsGrid = document.getElementById('ml-metrics-splits-grid');
  const diffTableBody = document.querySelector('#ml-metrics-diff-table tbody');
  const catTableBody = document.querySelector('#ml-metrics-cat-table tbody');
  const cmDiffMeta = document.getElementById('cm-diff-meta');
  const cmCatMeta = document.getElementById('cm-cat-meta');
  const cmDiffImg = document.getElementById('cm-diff-img');
  const cmCatImg = document.getElementById('cm-cat-img');
  const cmDiffWrap = document.getElementById('cm-diff-table-wrap');
  const cmCatWrap = document.getElementById('cm-cat-table-wrap');
  const goldCard = document.getElementById('ml-gold-eval-card');
  const goldBody = document.getElementById('ml-gold-eval-body');

  try {
    const res = await fetch(`${API_BASE_URL}/ml/metrics`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();

    if (disclosuresEl && Array.isArray(data.disclosures)) {
      disclosuresEl.innerHTML = data.disclosures.map(d => `<li>${escapeHtml(d)}</li>`).join('');
    }

    const sp = data.dataset_splits || {};
    const counts = sp.splits || {};
    const catDist = sp.category_distribution || {};
    const dupRemoved = (sp.exact_duplicates_removed || 0) + (sp.near_duplicates_removed || 0);
    if (splitsGrid) {
      splitsGrid.innerHTML = `
        <div class="ml-split-tile"><span class="ml-split-label">Raw Merged Input</span><strong class="ml-split-val">${sp.raw_count ?? '--'}</strong><span class="ml-split-sub">${catDist.technical ?? 0} tech + ${catDist.behavioral ?? 0} beh clean</span></div>
        <div class="ml-split-tile"><span class="ml-split-label">Near-Duplicates Dropped</span><strong class="ml-split-val">${dupRemoved}</strong><span class="ml-split-sub">TF-IDF cosine &ge; ${sp.near_dup_tfidf_threshold ?? 0.85}</span></div>
        <div class="ml-split-tile"><span class="ml-split-label">Clean Total Pool</span><strong class="ml-split-val">${sp.clean_unique_count ?? '--'}</strong><span class="ml-split-sub">Train ${counts.train ?? 0} / Val ${counts.val ?? 0} / Test ${counts.test ?? 0}</span></div>
        <div class="ml-split-tile"><span class="ml-split-label">Max Cross-Split Sim</span><strong class="ml-split-val">${sp.max_cross_split_tfidf_cosine?.train_test ?? '--'}</strong><span class="ml-split-sub">Zero leak (&lt; 0.85)</span></div>
      `;
    }

    const compObj = data.classifier_comparison || {};
    const bestDiffModel = compObj.difficulty_summary?.best_model || data.stage4_metadata?.difficulty?.best_model || '';
    const bestCatModel = compObj.category_summary?.best_model || data.stage4_metadata?.domain_category?.best_model || '';
    const renderRows = (rows, tbody, taskName, bestModelName) => {
      if (!tbody) return;
      const subset = (rows || []).filter(r => r.task === taskName || (taskName === 'category' && r.task === 'domain_category'));
      if (subset.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8">No measured rows available.</td></tr>';
        return;
      }
      tbody.innerHTML = subset.map(r => {
        const isBest = Boolean(bestModelName && r.model === bestModelName);
        const cvTxt = r.cv_5fold_f1_macro !== null && r.cv_5fold_f1_macro !== undefined
          ? Number(r.cv_5fold_f1_macro).toFixed(4) : '--';
        const liftVal = Number(r.lift_acc_vs_rule || 0);
        const liftTxt = r.model && r.model.startsWith('Rule-Only')
          ? '0.00%' : `${liftVal >= 0 ? '+' : ''}${(liftVal * 100).toFixed(2)}%`;
        return `
          <tr class="${isBest ? 'is-best-row' : ''}">
            <td>${escapeHtml(r.model || '')}</td>
            <td>${cvTxt}</td>
            <td>${Number(r.val_f1_macro || 0).toFixed(4)}</td>
            <td>${(Number(r.val_accuracy || 0) * 100).toFixed(2)}%</td>
            <td>${Number(r.test_f1_macro || 0).toFixed(4)}</td>
            <td>${(Number(r.test_accuracy || 0) * 100).toFixed(2)}%</td>
            <td>${liftTxt}</td>
            <td>${isBest ? '<span class="badge badge-success-subtle">Selected</span>' : (r.model && r.model.startsWith('Rule-Only') ? 'Baseline' : 'Evaluated')}</td>
          </tr>
        `;
      }).join('');
    };

    const compRows = Array.isArray(compObj) ? compObj : (compObj.comparison_table || []);
    renderRows(compRows, diffTableBody, 'difficulty', bestDiffModel);
    renderRows(compRows, catTableBody, 'category', bestCatModel);

    const diffCm = data.confusion_matrices?.difficulty;
    if (cmDiffMeta && diffCm?.data) {
      const cr = diffCm.data.classification_report || {};
      const acc = Number(cr.accuracy ?? compObj.difficulty_summary?.test_metrics?.accuracy ?? 0);
      const mf1 = Number(cr['macro avg']?.['f1-score'] ?? compObj.difficulty_summary?.test_metrics?.f1_macro ?? 0);
      const nTest = cr['macro avg']?.support ?? 265;
      cmDiffMeta.textContent = `Best: ${diffCm.data.best_model} · Technical Test n=${nTest} · Acc ${(acc * 100).toFixed(2)}% · Macro F1 ${mf1.toFixed(4)} (Weak Labels)`;
    }
    if (cmDiffImg && diffCm?.image_url) cmDiffImg.src = diffCm.image_url;
    if (cmDiffWrap && diffCm?.data) cmDiffWrap.innerHTML = renderConfusionMatrixHtmlTable(diffCm.data);

    const cmScorerMeta = document.getElementById('cm-scorer-meta');
    const cmScorerWrap = document.getElementById('cm-scorer-table-wrap');
    if (cmScorerMeta && data.answer_scorer) {
      const sc = data.answer_scorer;
      const tm = sc.test_metrics || {};
      const thr = sc.configured_thresholds || { full_threshold: 0.85, partial_threshold: 0.60 };
      cmScorerMeta.textContent = `Model: ${sc.model_name || 'all-MiniLM-L6-v2'} · Test n=${tm.n_pairs ?? 0} pairs · Pearson r=${tm.pearson_r ?? '--'} · Spearman r=${tm.spearman_r ?? '--'} · MAE=${tm.mae ?? '--'} · Band Acc=${tm.band_accuracy != null ? (Number(tm.band_accuracy) * 100).toFixed(2) + '%' : '--'}`;
      if (cmScorerWrap && tm.cosine_stats_by_band) {
        const bands = tm.cosine_stats_by_band;
        cmScorerWrap.innerHTML = `<table class="ml-cm-table"><thead><tr><th>Band</th><th>Threshold</th><th>Pairs</th><th>Mean Cosine</th></tr></thead><tbody>` +
          `<tr><td>Full</td><td>&ge; ${thr.full_threshold}</td><td>${bands.Full?.count ?? 0}</td><td>${bands.Full?.mean_cosine ?? '--'}</td></tr>` +
          `<tr><td>Partial</td><td>${thr.partial_threshold} – ${thr.full_threshold}</td><td>${bands.Partial?.count ?? 0}</td><td>${bands.Partial?.mean_cosine ?? '--'}</td></tr>` +
          `<tr><td>Low</td><td>&lt; ${thr.partial_threshold}</td><td>${bands.Low?.count ?? 0}</td><td>${bands.Low?.mean_cosine ?? '--'}</td></tr>` +
          `</tbody></table>`;
      }
    }

    if (goldCard && goldBody) {
      if (data.gold_evaluation && data.gold_evaluation.status === 'evaluated') {
        const gm = data.gold_evaluation.metrics || {};
        goldBody.innerHTML = `<p>Technical Gold Test (n=${data.gold_evaluation.n_labelled_technical}): Accuracy ${(Number(gm.accuracy || 0) * 100).toFixed(2)}%, Macro-F1 ${Number(gm.f1_macro || 0).toFixed(4)}</p>`;
        goldCard.classList.remove('hidden');
      } else {
        goldCard.classList.add('hidden');
      }
    }
  } catch (err) {
    console.warn('Failed loading ML metrics:', err);
    if (disclosuresEl) {
      disclosuresEl.innerHTML = '<li>Unable to fetch ML evaluation metrics from backend API. Ensure FastAPI is running.</li>';
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  initPracticeRoomModalAndTopbarListeners();
});
