# Script to update CSS in frontend/style.css for Profile and Analytics pages

new_profile_analytics_css = """/* ==========================================================================
   2026 LIGHT SAAS DESIGN SYSTEM — CANDIDATE PROFILE & ANALYTICS PAGES
   ========================================================================== */

/* Shared Page Container & Wrapper */
.profile-page-wrapper,
.profile-analytics-wrapper {
  position: relative;
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px 24px 48px;
  box-sizing: border-box;
}

#view-profile,
#view-analytics {
  position: relative;
  width: 100%;
}

/* Page Top Header */
.page-top-header {
  margin-bottom: 24px;
}

.header-action-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  gap: 12px;
}

.header-actions-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.page-main-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: clamp(24px, 2.5vw, 30px);
  font-weight: 700;
  color: var(--text, #1B1B3A);
  letter-spacing: -0.02em;
  margin: 0 0 6px 0;
  line-height: 1.25;
}

.page-main-subtitle {
  font-size: 15px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.5;
}

/* Card Base Component */
.card-base {
  background: var(--surface, #FFFFFF);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  border-radius: 24px;
  box-shadow: 0 10px 30px rgba(30, 20, 90, 0.05);
  box-sizing: border-box;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

[data-theme="dark"] .card-base {
  background: var(--surface, #161933);
  border-color: var(--border, rgba(255, 255, 255, 0.10));
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
}

/* Reusable Card Header */
.card-header-reusable {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.card-header-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.card-header-icon-tile {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.icon-tile-primary {
  background: color-mix(in srgb, var(--primary, #5B4BFF) 14%, transparent);
  color: var(--primary, #5B4BFF);
}

.icon-tile-sky {
  background: color-mix(in srgb, var(--sky, #2BB5E8) 14%, transparent);
  color: var(--sky, #2BB5E8);
}

.icon-tile-purple {
  background: color-mix(in srgb, #8B5CF6 14%, transparent);
  color: #8B5CF6;
}

.icon-tile-success {
  background: color-mix(in srgb, var(--success, #10A56B) 14%, transparent);
  color: var(--success, #10A56B);
}

.icon-tile-danger {
  background: color-mix(in srgb, var(--danger, #D93F3F) 14%, transparent);
  color: var(--danger, #D93F3F);
}

.card-header-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 18px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0 0 2px 0;
  letter-spacing: -0.01em;
}

.card-header-desc {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.4;
}

/* Reusable Badges */
.badge-custom {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}

.badge-primary {
  background: color-mix(in srgb, var(--primary, #5B4BFF) 12%, transparent);
  color: var(--primary, #5B4BFF);
  border: 1px solid color-mix(in srgb, var(--primary, #5B4BFF) 24%, transparent);
}

.badge-success {
  background: color-mix(in srgb, var(--success, #10A56B) 12%, transparent);
  color: var(--success, #10A56B);
  border: 1px solid color-mix(in srgb, var(--success, #10A56B) 24%, transparent);
}

.badge-neutral {
  background: var(--surface-2, #F2EFFA);
  color: var(--text, #1B1B3A);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
}

.badge-verified {
  background: color-mix(in srgb, var(--success, #10A56B) 14%, transparent);
  color: var(--success, #10A56B);
  border: 1px solid color-mix(in srgb, var(--success, #10A56B) 25%, transparent);
  font-size: 12.5px;
  padding: 3px 10px;
}

/* Standard Buttons 40px Height */
.btn-h40 {
  height: 40px !important;
  padding: 0 18px !important;
  border-radius: 12px !important;
  font-size: 14px !important;
  font-weight: 600 !important;
  display: inline-flex !important;
  align-items: center !important;
  gap: 8px !important;
  white-space: nowrap !important;
  cursor: pointer !important;
  transition: all 0.18s ease !important;
  text-decoration: none !important;
  box-sizing: border-box !important;
}

.btn-ghost {
  background: transparent;
  color: var(--text, #1B1B3A);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.12));
}

.btn-ghost:hover {
  background: var(--surface-2, #F2EFFA);
  border-color: var(--border, rgba(27, 27, 58, 0.20));
  transform: translateY(-1px);
}

.btn-ghost-danger {
  background: transparent;
  color: var(--danger, #D93F3F);
  border: 1px solid color-mix(in srgb, var(--danger, #D93F3F) 25%, transparent);
}

.btn-ghost-danger:hover {
  background: color-mix(in srgb, var(--danger, #D93F3F) 10%, transparent);
  border-color: var(--danger, #D93F3F);
}

/* Tabular Numerals for UI Numbers */
.tabular-nums {
  font-variant-numeric: tabular-nums;
}

/* ==========================================================================
   PAGE A: CANDIDATE PROFILE SPECIFIC STYLES
   ========================================================================== */

.profile-12col-grid {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 24px;
  align-items: start;
}

.profile-col-left {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.profile-col-right {
  display: flex;
  flex-direction: column;
}

/* A3. Profile Summary Card */
.profile-summary-card {
  padding: 24px;
}

.profile-summary-header {
  display: flex;
  align-items: center;
  gap: 18px;
}

.avatar-88-wrapper {
  position: relative;
  width: 88px;
  height: 88px;
  flex-shrink: 0;
}

.avatar-88-img {
  width: 88px;
  height: 88px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--primary, #5B4BFF);
  box-shadow: 0 4px 16px color-mix(in srgb, var(--primary, #5B4BFF) 25%, transparent);
  background: var(--surface-2, #F2EFFA);
}

.avatar-camera-btn {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--primary, #5B4BFF);
  color: #FFFFFF;
  border: 2px solid var(--surface, #FFFFFF);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.15s ease, background 0.15s ease;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
}

.avatar-camera-btn:hover {
  transform: scale(1.1);
  background: color-mix(in srgb, var(--primary, #5B4BFF) 85%, #000);
}

.summary-identity-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
  flex: 1;
}

.summary-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.summary-user-name {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 22px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0;
  letter-spacing: -0.015em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.verified-icon-chip {
  color: var(--success, #10A56B);
  display: inline-flex;
  align-items: center;
  flex-shrink: 0;
}

.summary-user-email {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.summary-badges-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 4px;
}

.summary-hairline-divider {
  border: none;
  height: 1px;
  background: var(--border, rgba(27, 27, 58, 0.10));
  margin: 20px 0;
}

.summary-def-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin: 0;
}

.def-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-size: 14px;
}

.def-row-wrap {
  align-items: flex-start;
}

.def-label {
  color: var(--muted, #5A5E75);
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
}

.def-value {
  color: var(--text, #1B1B3A);
  font-weight: 600;
  margin: 0;
  text-align: right;
  word-break: break-word;
}

.def-value-multiline {
  line-height: 1.4;
  max-width: 200px;
}

/* A6. Attached Resume Card */
.profile-resume-card {
  padding: 24px;
}

.resume-file-row {
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  border-radius: 14px;
  padding: 12px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.rfr-info-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}

.rfr-doc-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: color-mix(in srgb, var(--primary, #5B4BFF) 15%, transparent);
  color: var(--primary, #5B4BFF);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.rfr-meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.rfr-filename {
  font-size: 14px;
  font-weight: 600;
  color: var(--text, #1B1B3A);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rfr-sub {
  font-size: 12.5px;
  color: var(--muted, #5A5E75);
}

.rfr-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.resume-dropzone-box {
  border: 2px dashed var(--border, rgba(27, 27, 58, 0.18));
  border-radius: 16px;
  padding: 22px 16px;
  text-align: center;
  cursor: pointer;
  background: var(--surface, #FFFFFF);
  transition: all 0.2s ease;
  margin-bottom: 20px;
}

.resume-dropzone-box:hover,
.resume-dropzone-box.dragover {
  border-color: var(--primary, #5B4BFF);
  background: color-mix(in srgb, var(--primary, #5B4BFF) 4%, transparent);
}

.dropzone-icon-circle {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: color-mix(in srgb, var(--primary, #5B4BFF) 12%, transparent);
  color: var(--primary, #5B4BFF);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 10px;
}

.dropzone-primary-text {
  display: block;
  font-size: 14.5px;
  font-weight: 600;
  color: var(--text, #1B1B3A);
  margin-bottom: 4px;
}

.dropzone-hint-text {
  display: block;
  font-size: 13px;
  color: var(--muted, #5A5E75);
}

.profile-parsing-banner {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 12px;
  background: color-mix(in srgb, var(--primary, #5B4BFF) 10%, transparent);
  border: 1px solid color-mix(in srgb, var(--primary, #5B4BFF) 25%, transparent);
  color: var(--primary, #5B4BFF);
  font-size: 13.5px;
  font-weight: 500;
  margin-bottom: 16px;
}

.loading-spinner-sm {
  width: 16px;
  height: 16px;
  border: 2px solid color-mix(in srgb, var(--primary, #5B4BFF) 30%, transparent);
  border-top-color: var(--primary, #5B4BFF);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  flex-shrink: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* A7. AI-Detected Skills Cloud */
.ai-detected-skills-section {
  border-top: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  padding-top: 18px;
}

.skills-section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.skills-section-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 15px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0;
}

.ai-skills-chips-wrapper {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}

.chip-neutral {
  display: inline-flex;
  align-items: center;
  padding: 5px 12px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text, #1B1B3A);
  transition: all 0.15s ease;
}

.chip-placeholder {
  color: var(--muted, #5A5E75);
  font-size: 13px;
}

.btn-show-more-skills {
  padding: 4px 10px !important;
  font-size: 13px !important;
  color: var(--primary, #5B4BFF) !important;
  margin-top: 4px;
}

/* A4. Form Styling & Controls */
.profile-form-card {
  padding: 28px;
  display: flex;
  flex-direction: column;
}

.form-group-section {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-section-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 16px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0;
  letter-spacing: -0.01em;
}

.form-hairline-divider {
  border: none;
  height: 1px;
  background: var(--border, rgba(27, 27, 58, 0.10));
  margin: 24px 0;
}

.form-grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.form-grid-3 {
  display: grid;
  grid-template-columns: 1.2fr 1fr 1fr;
  gap: 18px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text, #1B1B3A);
}

.required-star {
  color: var(--danger, #D93F3F);
}

.form-control {
  height: 44px;
  padding: 0 14px;
  background: var(--surface, #FFFFFF);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.14));
  border-radius: 12px;
  font-size: 14.5px;
  color: var(--text, #1B1B3A);
  font-family: var(--font-body, "DM Sans", sans-serif);
  outline: none;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
  box-sizing: border-box;
  width: 100%;
}

.form-control:focus {
  border-color: var(--primary, #5B4BFF);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary, #5B4BFF) 18%, transparent);
}

.select-wrapper {
  position: relative;
  width: 100%;
}

.select-wrapper select.form-control {
  appearance: none;
  -webkit-appearance: none;
  padding-right: 36px;
  cursor: pointer;
}

.select-chevron-icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
  color: var(--muted, #5A5E75);
}

.form-textarea-120 {
  min-height: 120px !important;
  height: auto !important;
  padding: 12px 14px !important;
  resize: vertical !important;
  line-height: 1.5 !important;
}

.field-helper-text {
  font-size: 13px;
  color: var(--muted, #5A5E75);
  line-height: 1.4;
}

.field-soft-hint {
  font-size: 12.5px;
  color: var(--warning, #D98A00);
}

.field-error-msg {
  font-size: 12.5px;
  color: var(--danger, #D93F3F);
  font-weight: 500;
  min-height: 16px;
}

.label-with-counter {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tag-counter {
  font-size: 12.5px;
  color: var(--muted, #5A5E75);
}

/* Interactive Tag Input Component */
.tag-input-container {
  min-height: 44px;
  padding: 5px 8px;
  background: var(--surface, #FFFFFF);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.14));
  border-radius: 12px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  cursor: text;
  box-sizing: border-box;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.tag-input-container:focus-within {
  border-color: var(--primary, #5B4BFF);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary, #5B4BFF) 18%, transparent);
}

.tag-chips-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.tag-chip-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  font-size: 13px;
  font-weight: 500;
  color: var(--text, #1B1B3A);
}

.tag-chip-remove {
  background: transparent;
  border: none;
  color: var(--muted, #5A5E75);
  cursor: pointer;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  width: 16px;
  height: 16px;
  transition: color 0.15s ease, background 0.15s ease;
}

.tag-chip-remove:hover {
  color: var(--danger, #D93F3F);
  background: color-mix(in srgb, var(--danger, #D93F3F) 15%, transparent);
}

.tag-text-input {
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  color: var(--text, #1B1B3A);
  font-family: var(--font-body, "DM Sans", sans-serif);
  flex: 1;
  min-width: 140px;
  padding: 4px 6px;
}

/* A5. Sticky Action Bar */
.profile-sticky-action-bar {
  position: sticky;
  bottom: 0;
  background: var(--surface, #FFFFFF);
  border-top: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  margin: 28px -28px -28px;
  padding: 16px 28px;
  border-bottom-left-radius: 24px;
  border-bottom-right-radius: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  z-index: 10;
}

[data-theme="dark"] .profile-sticky-action-bar {
  background: var(--surface, #161933);
}

.action-bar-status-text {
  font-size: 13.5px;
  color: var(--muted, #5A5E75);
}

.action-bar-buttons {
  display: flex;
  align-items: center;
  gap: 10px;
}

/* ==========================================================================
   PAGE B: ANALYTICS SPECIFIC STYLES
   ========================================================================== */

.analytics-top-nav-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

/* B2. Hero Card */
.analytics-hero-card {
  padding: 28px;
  display: grid;
  grid-template-columns: 1fr 280px;
  gap: 24px;
  align-items: center;
  margin-bottom: 20px;
}

.hero-left-col {
  display: flex;
  flex-direction: column;
}

.hero-avatar-identity {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-72-wrapper {
  position: relative;
  width: 72px;
  height: 72px;
  flex-shrink: 0;
}

.avatar-72-img {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--primary, #5B4BFF);
  background: var(--surface-2, #F2EFFA);
}

.avatar-verified-mini {
  position: absolute;
  bottom: -2px;
  right: -2px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--success, #10A56B);
  color: #FFFFFF;
  border: 2px solid var(--surface, #FFFFFF);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-identity-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.hero-name-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.hero-candidate-name {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 28px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0;
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.hero-degree-line {
  font-size: 14.5px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.4;
}

.hero-stat-chips-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 6px;
}

.hero-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
  font-size: 13px;
}

.chip-label {
  color: var(--muted, #5A5E75);
}

.chip-val {
  color: var(--text, #1B1B3A);
  font-weight: 600;
}

.hero-right-col {
  display: flex;
  justify-content: center;
}

.hero-illustration-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.hero-illustration-img {
  width: 170px;
  height: auto;
  max-height: 130px;
  object-fit: contain;
  margin-bottom: 8px;
}

.hero-informational-note {
  font-size: 12.5px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.4;
  max-width: 220px;
}

/* B3. Toolbar Row */
.analytics-toolbar-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  margin-bottom: 20px;
}

.toolbar-filter-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.segmented-control {
  display: inline-flex;
  padding: 3px;
  border-radius: 12px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.10));
}

.segment-btn {
  height: 34px;
  padding: 0 14px;
  border-radius: 9px;
  border: none;
  background: transparent;
  font-size: 13px;
  font-weight: 600;
  color: var(--muted, #5A5E75);
  cursor: pointer;
  transition: all 0.15s ease;
}

.segment-btn.active {
  background: var(--surface, #FFFFFF);
  color: var(--text, #1B1B3A);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.06);
}

[data-theme="dark"] .segment-btn.active {
  background: var(--surface, #161933);
}

.select-compact {
  width: 150px;
}

.form-control-sm {
  height: 40px !important;
  font-size: 13.5px !important;
}

/* B4. 4 Stat Cards */
.analytics-stat-grid-4 {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-metric-card {
  padding: 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 130px;
}

.stat-card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.stat-card-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--muted, #5A5E75);
}

.score-ring-56-wrap {
  width: 44px;
  height: 44px;
  flex-shrink: 0;
}

.score-ring-56-svg {
  width: 44px;
  height: 44px;
}

.score-ring-bg {
  stroke: var(--surface-2, #F2EFFA);
}

.score-ring-fill {
  stroke: var(--primary, #5B4BFF);
  transition: stroke-dashoffset 0.6s ease;
}

.stat-card-body {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-card-value {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 32px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  line-height: 1.1;
  letter-spacing: -0.02em;
}

.stat-card-delta {
  font-size: 13px;
  color: var(--muted, #5A5E75);
  font-weight: 500;
}

/* B5. Insight Banner (Informational Only) */
.insight-banner-card {
  padding: 16px 20px;
  margin-bottom: 20px;
  background: color-mix(in srgb, var(--primary, #5B4BFF) 4%, var(--surface, #FFFFFF));
  border: 1px solid color-mix(in srgb, var(--primary, #5B4BFF) 20%, transparent);
}

.insight-banner-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.insight-banner-text-block {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.insight-banner-heading {
  font-size: 14px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
}

.insight-banner-msg {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.4;
}

/* B6. Charts Grid */
.analytics-charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.chart-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  min-height: 400px;
}

.radar-chart-layout {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex: 1;
}

.radar-canvas-wrap {
  position: relative;
  width: 100%;
  max-width: 320px;
  height: 300px;
  margin: 0 auto;
}

.radar-axis-legend {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-left: 12px;
}

.legend-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--muted, #5A5E75);
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.dot-primary {
  background: var(--primary, #5B4BFF);
}

.dot-neutral-dashed {
  background: var(--muted, #5A5E75);
}

.trend-chart-layout {
  position: relative;
  width: 100%;
  height: 280px;
  flex: 1;
}

.trend-canvas-wrap {
  width: 100%;
  height: 100%;
}

.chart-empty-hint {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: var(--muted, #5A5E75);
  font-size: 14px;
  background: color-mix(in srgb, var(--surface, #FFFFFF) 80%, transparent);
}

/* B7. Detailed Metrics & Top Skills */
.analytics-metrics-skills-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.metrics-detail-card,
.skills-progress-card {
  padding: 24px;
}

.detailed-metrics-tiles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(95px, 1fr));
  gap: 12px;
}

.metric-mini-tile {
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.08));
  border-radius: 14px;
  padding: 12px 10px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.mmt-icon-tile {
  color: var(--primary, #5B4BFF);
}

.mmt-val {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 22px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  line-height: 1.1;
}

.mmt-label {
  font-size: 12.5px;
  color: var(--muted, #5A5E75);
  min-height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 1.25;
}

.skills-progress-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.skill-progress-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.spr-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 14px;
}

.spr-name {
  color: var(--text, #1B1B3A);
  font-weight: 600;
}

.spr-val {
  color: var(--muted, #5A5E75);
  font-weight: 600;
}

.spr-bar-track {
  height: 8px;
  border-radius: 999px;
  background: var(--surface-2, #F2EFFA);
  overflow: hidden;
}

.spr-bar-fill {
  height: 100%;
  border-radius: 999px;
  background: var(--primary, #5B4BFF);
  transition: width 0.5s ease;
}

/* B8 & B9. Recent Reports & AI Insights (Equal Height Grid) */
.analytics-reports-insights-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  align-items: stretch;
  margin-bottom: 24px;
}

.reports-card-equal,
.insights-card-equal {
  padding: 24px;
  display: flex;
  flex-direction: column;
}

.reports-list-container {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.recent-report-row-reusable {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 14px;
  border-radius: 14px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.08));
  cursor: pointer;
  transition: all 0.15s ease;
  min-height: 56px;
  box-sizing: border-box;
}

.recent-report-row-reusable:hover {
  background: color-mix(in srgb, var(--primary, #5B4BFF) 8%, var(--surface, #FFFFFF));
  border-color: color-mix(in srgb, var(--primary, #5B4BFF) 25%, transparent);
}

.rrr-left-col {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
  flex: 1;
}

.rrr-icon-tile {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: color-mix(in srgb, var(--sky, #2BB5E8) 15%, transparent);
  color: var(--sky, #2BB5E8);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.rrr-text-meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.rrr-role-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text, #1B1B3A);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rrr-session-time {
  font-size: 12.5px;
  color: var(--muted, #5A5E75);
}

.rrr-right-col {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.reports-empty-state,
.empty-insights-state {
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 32px 16px;
  color: var(--muted, #5A5E75);
  font-size: 14px;
  flex: 1;
}

.ai-insights-rows-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex: 1;
}

.insight-item-row {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 14px;
  border-radius: 14px;
  background: var(--surface-2, #F2EFFA);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.08));
}

.insight-icon-circle {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 1px;
}

.insight-text-content {
  font-size: 14.5px;
  color: var(--text, #1B1B3A);
  line-height: 1.45;
  margin: 0;
}

/* B10. Recommendations Section */
.analytics-recommendations-section {
  margin-bottom: 24px;
}

.section-title-wrap {
  margin-bottom: 16px;
}

.section-title-text {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 18px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0 0 4px 0;
}

.section-subtitle-text {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
}

.recommendations-3col-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.rec-card-equal {
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rec-card-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 16px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0;
}

.rec-card-desc {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.5;
}

/* B11. Single CTA Strip (Fully Inside Container) */
.single-cta-strip-card {
  padding: 24px 28px;
  background: linear-gradient(135deg, color-mix(in srgb, var(--primary, #5B4BFF) 10%, var(--surface, #FFFFFF)) 0%, var(--surface, #FFFFFF) 100%);
  border: 1px solid color-mix(in srgb, var(--primary, #5B4BFF) 22%, transparent);
}

.cta-strip-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}

.cta-strip-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 20px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0 0 4px 0;
  letter-spacing: -0.015em;
}

.cta-strip-subtitle {
  font-size: 14px;
  color: var(--muted, #5A5E75);
  margin: 0;
  line-height: 1.4;
}

/* Custom Accessible Modal */
.custom-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 2000;
  background: rgba(13, 15, 31, 0.6);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.custom-modal-overlay.hidden {
  display: none !important;
}

.custom-modal-card {
  background: var(--surface, #FFFFFF);
  border: 1px solid var(--border, rgba(27, 27, 58, 0.12));
  border-radius: 24px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.25);
  max-width: 440px;
  width: 100%;
  padding: 28px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}

[data-theme="dark"] .custom-modal-card {
  background: var(--surface, #161933);
}

.modal-icon-tile {
  width: 52px;
  height: 52px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.modal-title {
  font-family: var(--font-heading, "Bricolage Grotesque", sans-serif);
  font-size: 20px;
  font-weight: 700;
  color: var(--text, #1B1B3A);
  margin: 0 0 8px 0;
}

.modal-desc {
  font-size: 14.5px;
  color: var(--muted, #5A5E75);
  margin: 0 0 24px 0;
  line-height: 1.45;
}

.modal-actions-row {
  display: flex;
  gap: 12px;
  width: 100%;
  justify-content: center;
}

.modal-actions-row .btn {
  flex: 1;
  justify-content: center;
}

/* ==========================================================================
   RESPONSIVE BREAKPOINTS (1024px, 768px, 480px, 360px)
   ========================================================================== */

@media (max-width: 1024px) {
  .profile-12col-grid {
    grid-template-columns: 1fr;
  }
  .analytics-hero-card {
    grid-template-columns: 1fr;
  }
  .hero-right-col {
    display: none;
  }
  .analytics-charts-grid {
    grid-template-columns: 1fr;
  }
  .analytics-metrics-skills-grid {
    grid-template-columns: 1fr;
  }
  .analytics-reports-insights-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .analytics-stat-grid-4 {
    grid-template-columns: repeat(2, 1fr);
  }
  .recommendations-3col-grid {
    grid-template-columns: 1fr;
  }
  .form-grid-2,
  .form-grid-3 {
    grid-template-columns: 1fr;
  }
  .cta-strip-content {
    flex-direction: column;
    align-items: flex-start;
  }
  .single-cta-strip-card .btn {
    width: 100%;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .profile-page-wrapper,
  .profile-analytics-wrapper {
    padding: 16px 16px 36px;
  }
  .analytics-stat-grid-4 {
    grid-template-columns: 1fr;
  }
  .header-action-row {
    flex-direction: column;
    align-items: flex-start;
  }
  .header-actions-right {
    width: 100%;
    justify-content: space-between;
  }
  .analytics-top-nav-row {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
  }
  .analytics-toolbar-row {
    flex-direction: column;
    align-items: stretch;
  }
  .toolbar-filter-group {
    width: 100%;
    justify-content: space-between;
  }
  .profile-summary-header {
    flex-direction: column;
    text-align: center;
  }
  .summary-name-row {
    justify-content: center;
  }
  .summary-badges-row {
    justify-content: center;
  }
  .hero-avatar-identity {
    flex-direction: column;
    text-align: center;
  }
  .hero-name-row {
    justify-content: center;
  }
  .hero-stat-chips-row {
    justify-content: center;
  }
  .profile-sticky-action-bar {
    flex-direction: column;
    align-items: stretch;
    margin: 20px -20px -20px;
    padding: 14px 20px;
  }
  .action-bar-buttons {
    width: 100%;
  }
  .action-bar-buttons .btn {
    flex: 1;
    justify-content: center;
  }
}
"""

with open('frontend/style.css', 'r', encoding='utf-8') as f:
    css = f.read()

# Replace legacy Profile styles around line 14835
prof_marker = '/* ==========================================================================\n   DEDICATED CANDIDATE PROFILE PAGE STYLES (#view-profile)\n   ========================================================================== */'
prof_end_marker = '/* ==========================================================================\n   ENHANCED INTERVIEW PROCESS LOADING & ROOM INITIALIZATION STYLES'

p_start = css.find(prof_marker)
p_end = css.find(prof_end_marker)

if p_start != -1 and p_end != -1:
    css = css[:p_start] + new_profile_analytics_css + "\n\n" + css[p_end:]
    print("Replaced dedicated profile styles block!")
else:
    print(f"Could not find exact markers: p_start={p_start}, p_end={p_end}")
    # Fallback: append
    css += "\n\n" + new_profile_analytics_css

with open('frontend/style.css', 'w', encoding='utf-8') as f:
    f.write(css)

print("Updated frontend/style.css successfully!")
