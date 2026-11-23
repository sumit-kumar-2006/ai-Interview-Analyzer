# Script to update Profile and Analytics logic in frontend/script.js

with open('frontend/script.js', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update renderProfilePageData (lines around 8446 to 8735)
old_render_start = 'function renderProfilePageData(data) {'
old_render_end = '// Fallback computation when /profile/analytics is not reached'

new_render_code = """function formatDegreeString(deg) {
  if (!deg) return '';
  return deg.replace(/\\)(Expected|\\d{4})/gi, ') · $1');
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
  const candidateAvatarUrl = prof.avatar_url || (userProfile && userProfile.avatar_url) || (currentUser && currentUser.avatar_url) || 'assets/illustrations/hero_character.png';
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
    const avgRadarScores = hasData ? [70, 70, 70, 70, 70] : [0, 0, 0, 0, 0];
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
"""

r_start = code.find(old_render_start)
r_end = code.find(old_render_end)

if r_start != -1 and r_end != -1:
    code = code[:r_start] + new_render_code + "\n\n" + code[r_end:]
    print("Replaced renderProfilePageData successfully!")
else:
    print(f"Could not find render markers: r_start={r_start}, r_end={r_end}")

# 2. Update initProfilePage (lines around 10499 to 10820)
old_init_start = 'async function initProfilePage() {'
old_init_end = 'async function handleProfileAvatarUpload(file) {'

new_init_code = """let isProfileFormDirty = false;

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
    const pieces = val.split(/[,\n]/).map(s => s.trim()).filter(Boolean);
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
    if (pasteText && (pasteText.includes(',') || pasteText.includes('\\n'))) {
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
  const userAvatar = (userProfile && userProfile.avatar_url) || (currentUser && currentUser.avatar_url) || 'assets/illustrations/hero_character.png';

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
"""

i_start = code.find(old_init_start)
i_end = code.find(old_init_end)

if i_start != -1 and i_end != -1:
    code = code[:i_start] + new_init_code + "\n\n" + code[i_end:]
    print("Replaced initProfilePage successfully!")
else:
    print(f"Could not find init markers: i_start={i_start}, i_end={i_end}")

with open('frontend/script.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("Updated frontend/script.js successfully!")
