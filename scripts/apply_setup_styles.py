new_setup_css = """/* --------------------------------------------------------------------------
   9. INTERVIEW SETUP WORKSPACE STYLES (MODERN SAAS DESIGN SYSTEM 2026)
   Continuous Background, Unified 1200px Container, Resilient OptionCard System
   -------------------------------------------------------------------------- */

#view-interview-setup {
  background: transparent !important;
  position: relative;
  min-height: calc(100vh - 80px);
  overflow-x: hidden;
  padding-bottom: 48px;
}

/* Atmospheric Ambient Glows */
.setup-ambient-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
  filter: blur(90px);
  z-index: 0;
  opacity: 0.55;
}

.setup-glow-top-right {
  top: 20px;
  right: -100px;
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, rgba(121, 47, 255, 0.12) 0%, rgba(37, 139, 255, 0.08) 60%, transparent 80%);
}

.setup-glow-bottom-left {
  bottom: 80px;
  left: -80px;
  width: 460px;
  height: 460px;
  background: radial-gradient(circle, rgba(37, 139, 255, 0.1) 0%, rgba(16, 185, 129, 0.06) 60%, transparent 80%);
}

.setup-wrapper {
  position: relative;
  z-index: 1;
  max-width: 1200px;
  width: 100%;
  margin: 0 auto;
  padding: 0 24px;
}

/* Two-Column Hero Header */
.setup-hero-split {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 32px;
  padding-top: 12px;
  margin-bottom: 24px;
}

.setup-hero-content {
  flex: 1;
  max-width: 680px;
}

.btn-setup-back {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 16px;
  border-radius: 10px;
  border: 1px solid var(--border-color, #E2E8F0);
  background: transparent;
  color: var(--text-secondary, #64748B);
  font-family: inherit;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  margin-bottom: 12px;
  transition: all 0.2s ease;
}

.btn-setup-back:hover {
  background: var(--bg-surface-elevated, #F8FAFC);
  color: var(--primary, #1677FF);
  border-color: var(--primary, #1677FF);
  transform: translateX(-2px);
}

.setup-hero-title {
  font-family: var(--font-heading, 'Bricolage Grotesque', sans-serif);
  font-size: 2.25rem;
  font-weight: 700;
  color: var(--text-primary, #0F172A);
  letter-spacing: -0.025em;
  line-height: 1.2;
  margin: 0 0 6px 0;
}

.setup-hero-subtitle {
  font-size: 1rem;
  font-weight: 400;
  color: var(--text-secondary, #64748B);
  margin: 0;
  line-height: 1.5;
}

.setup-hero-stage {
  flex-shrink: 0;
  position: relative;
}

.setup-laptop-stage-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.setup-speech-bubble {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 9999px;
  background: var(--bg-surface-elevated, #FFFFFF);
  border: 1px solid var(--border-color, #E2E8F0);
  box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  white-space: nowrap;
  animation: floatBubble 3.5s ease-in-out infinite;
}

@keyframes floatBubble {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}

.setup-hero-laptop-img {
  width: 220px;
  height: auto;
  display: block;
  filter: drop-shadow(0 14px 24px rgba(15, 23, 42, 0.12));
  transition: transform 0.3s ease;
}

.setup-hero-laptop-img:hover {
  transform: translateY(-2px) scale(1.02);
}

/* Main Grid Layout */
.setup-main-grid {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 24px;
  align-items: start;
}

.setup-config-col {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.setup-config-subgrid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  align-items: stretch;
}

.setup-config-subgrid > .setup-card {
  margin: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* Setup Card */
.setup-card {
  background: var(--bg-surface, #FFFFFF);
  border: 1px solid var(--border-color, #E2E8F0);
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.setup-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  margin-bottom: 18px;
}

.setup-card-header-left {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

.setup-card-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.setup-card-icon.icon-blue {
  background: rgba(22, 119, 255, 0.1);
  color: var(--primary, #1677FF);
}

.setup-card-icon.icon-purple {
  background: rgba(121, 47, 255, 0.1);
  color: #792FFF;
}

.setup-card-title {
  font-family: var(--font-heading, 'Bricolage Grotesque', sans-serif);
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--text-primary, #0F172A);
  margin: 0 0 2px 0;
  line-height: 1.3;
}

.setup-card-hint {
  font-size: 0.8125rem;
  color: var(--text-secondary, #64748B);
  margin: 0;
  line-height: 1.4;
}

.badge-ai-personalized {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  background: rgba(16, 185, 129, 0.1);
  color: #10B981;
  border: 1px solid rgba(16, 185, 129, 0.25);
  white-space: nowrap;
}

.badge-standard {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  background: var(--bg-surface-elevated, #F1F5F9);
  color: var(--text-secondary, #64748B);
  border: 1px solid var(--border-color, #E2E8F0);
  white-space: nowrap;
}

/* Dropzone */
.setup-resume-dropzone {
  border: 2px dashed var(--border-color, #CBD5E1);
  border-radius: 14px;
  padding: 28px 20px;
  text-align: center;
  cursor: pointer;
  background: var(--bg-surface-elevated, #F8FAFC);
  transition: all 0.2s ease;
}

.setup-resume-dropzone:hover,
.setup-resume-dropzone.dragover {
  border-color: var(--primary, #1677FF);
  background: rgba(22, 119, 255, 0.04);
}

.dropzone-icon-circle {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(22, 119, 255, 0.1);
  color: var(--primary, #1677FF);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 10px auto;
}

.dropzone-prompt {
  display: block;
  font-size: 0.9375rem;
  color: var(--text-primary, #0F172A);
  margin-bottom: 4px;
}

.dropzone-prompt .text-primary-link {
  color: var(--primary, #1677FF);
  text-decoration: underline;
}

.dropzone-sub {
  display: block;
  font-size: 0.78125rem;
  color: var(--text-secondary, #64748B);
}

/* Parsed Resume Preview */
.setup-resume-preview {
  background: var(--bg-surface-elevated, #F8FAFC);
  border: 1px solid var(--border-color, #E2E8F0);
  border-radius: 14px;
  padding: 18px 20px;
}

.preview-top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-color, #E2E8F0);
}

.preview-doc-meta {
  display: flex;
  align-items: center;
  gap: 14px;
}

.preview-file-tile {
  position: relative;
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: rgba(22, 119, 255, 0.1);
  color: var(--primary, #1677FF);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.preview-check-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #10B981;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.65rem;
  font-weight: 800;
  border: 2px solid var(--bg-surface-elevated, #FFFFFF);
}

.preview-text-group {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.prp-filename {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  word-break: break-all;
}

.prp-meta-stats {
  font-size: 0.8125rem;
  color: var(--text-secondary, #64748B);
}

.btn-change-resume {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 8px;
  border: 1px solid var(--border-color, #CBD5E1);
  background: var(--bg-surface, #FFFFFF);
  color: var(--text-primary, #0F172A);
  font-family: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-change-resume:hover {
  background: var(--bg-surface-elevated, #F1F5F9);
  border-color: var(--primary, #1677FF);
  color: var(--primary, #1677FF);
}

/* Skills Section */
.setup-skills-section {
  margin-top: 14px;
}

.setup-skills-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.ssh-label {
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--text-secondary, #64748B);
}

.ssh-badge {
  font-size: 0.6875rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 9999px;
  background: rgba(16, 185, 129, 0.1);
  color: #10B981;
}

.setup-skills-chips-wrapper {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.skill-tag-chip {
  display: inline-flex;
  align-items: center;
  height: 32px;
  padding: 0 12px;
  border-radius: 9999px;
  font-size: 0.8125rem;
  font-weight: 500;
  background: rgba(22, 119, 255, 0.08);
  border: 1px solid rgba(22, 119, 255, 0.2);
  color: var(--primary, #1677FF);
  transition: all 0.15s ease;
}

.skill-tag-chip:hover {
  background: rgba(22, 119, 255, 0.15);
  border-color: var(--primary, #1677FF);
}

/* Featured Projects */
.setup-featured-projects-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 14px;
  padding: 10px 14px;
  background: var(--bg-surface, #FFFFFF);
  border: 1px solid var(--border-color, #E2E8F0);
  border-radius: 10px;
  flex-wrap: wrap;
}

.sfp-icon {
  color: var(--primary, #1677FF);
  display: flex;
  align-items: center;
}

.sfp-label {
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--text-secondary, #64748B);
}

.sfp-chips {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.sfp-chip {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 6px;
  background: rgba(22, 119, 255, 0.08);
  border: 1px solid rgba(22, 119, 255, 0.15);
  color: var(--primary, #1677FF);
  font-size: 0.8125rem;
  font-weight: 600;
}

/* Accordion */
.setup-skills-accordion {
  margin-top: 12px;
  border-top: 1px dashed var(--border-color, #E2E8F0);
  padding-top: 10px;
}

.setup-accordion-toggle {
  width: 100%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: transparent;
  border: none;
  padding: 6px 0;
  cursor: pointer;
  font-family: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--text-secondary, #64748B);
  transition: color 0.2s ease;
}

.setup-accordion-toggle:hover {
  color: var(--primary, #1677FF);
}

.chevron-icon {
  transition: transform 0.25s ease;
}

.setup-accordion-toggle.active .chevron-icon {
  transform: rotate(180deg);
}

.setup-accordion-body {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.setup-accordion-body.open {
  max-height: 120px;
}

.setup-skills-edit-bar {
  display: flex;
  gap: 8px;
  padding: 10px 0 4px 0;
}

.setup-input-skills {
  flex: 1;
  height: 38px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--border-color, #CBD5E1);
  background: var(--bg-surface, #FFFFFF);
  color: var(--text-primary, #0F172A);
  font-family: inherit;
  font-size: 0.8125rem;
}

.setup-input-skills:focus {
  outline: none;
  border-color: var(--primary, #1677FF);
  box-shadow: 0 0 0 3px rgba(22, 119, 255, 0.15);
}

/* Target Role Card */
.setup-field-label {
  display: block;
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--text-secondary, #64748B);
  margin-bottom: 6px;
}

.select-wrapper {
  position: relative;
  width: 100%;
}

.setup-custom-dropdown {
  width: 100%;
  height: 44px;
  appearance: none;
  -webkit-appearance: none;
  background: var(--bg-surface-elevated, #F8FAFC);
  border: 1.5px solid var(--border-color, #CBD5E1);
  border-radius: 10px;
  padding: 0 36px 0 14px;
  font-family: inherit;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  cursor: pointer;
  transition: all 0.2s ease;
}

.setup-custom-dropdown:focus {
  outline: none;
  border-color: var(--primary, #1677FF);
  box-shadow: 0 0 0 3px rgba(22, 119, 255, 0.15);
}

.select-chevron {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
  color: var(--text-secondary, #64748B);
}

.setup-role-quick-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
}

.role-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 32px;
  padding: 0 12px;
  border-radius: 9999px;
  background: var(--bg-surface-elevated, #F1F5F9);
  border: 1px solid var(--border-color, #E2E8F0);
  color: var(--text-secondary, #64748B);
  font-family: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.role-chip .role-chip-check {
  font-size: 0.75rem;
  font-weight: 800;
  display: none;
}

.role-chip:hover {
  background: var(--border-color, #E2E8F0);
  color: var(--text-primary, #0F172A);
}

.role-chip.active {
  background: rgba(22, 119, 255, 0.1);
  border-color: var(--primary, #1677FF);
  color: var(--primary, #1677FF);
}

.role-chip.active .role-chip-check {
  display: inline;
}

/* Reusable OptionCard System */
.setup-opt-card,
.setup-type-card {
  position: relative;
  background: var(--bg-surface, #FFFFFF);
  border: 1px solid var(--border-color, #E2E8F0);
  border-radius: 12px;
  padding: 14px 38px 14px 14px;
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  user-select: none;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.setup-opt-card:hover,
.setup-type-card:hover {
  border-color: var(--primary, #1677FF);
  background: var(--bg-surface-elevated, #F8FAFC);
  box-shadow: 0 4px 12px rgba(22, 119, 255, 0.08);
  transform: translateY(-1px);
}

.setup-opt-card.active,
.setup-type-card.active {
  border: 2px solid var(--primary, #1677FF);
  background: rgba(22, 119, 255, 0.06);
  padding: 13px 37px 13px 13px;
}

.opt-check-bubble {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--primary, #1677FF);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  visibility: hidden;
  transform: scale(0.7);
  transition: all 0.2s ease;
  pointer-events: none;
}

.setup-opt-card.active .opt-check-bubble,
.setup-type-card.active .opt-check-bubble {
  opacity: 1;
  visibility: visible;
  transform: scale(1);
}

.soc-title {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  line-height: 1.3;
}

.soc-sub {
  font-size: 0.78125rem;
  color: var(--text-secondary, #64748B);
  line-height: 1.35;
  margin-top: 2px;
}

/* Grids */
.setup-grid-4 {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.option-pill-grid.trio {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.setup-type-grid-horizontal {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.stc-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.stc-icon-box {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: rgba(22, 119, 255, 0.1);
  color: var(--primary, #1677FF);
  display: flex;
  align-items: center;
  justify-content: center;
}

.stc-title {
  font-size: 0.9375rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  margin-bottom: 4px;
}

.stc-desc {
  font-size: 0.8125rem;
  color: var(--text-secondary, #64748B);
  line-height: 1.4;
  margin: 0;
}

.setup-mode-grid-horizontal {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.setup-mode-card {
  padding: 16px 40px 16px 16px;
}

.smc-header {
  margin-bottom: 4px;
}

.smc-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.smc-icon {
  color: var(--primary, #1677FF);
  flex-shrink: 0;
}

/* Sticky Summary Sidebar */
.setup-summary-col {
  position: sticky;
  top: 96px;
  align-self: start;
  max-height: calc(100vh - 120px);
  overflow-y: auto;
}

.summary-sticky-card {
  background: var(--bg-surface, #FFFFFF);
  border: 1px solid var(--border-color, #E2E8F0);
  border-radius: 16px;
  padding: 22px;
  box-shadow: 0 4px 20px rgba(15, 23, 42, 0.05);
}

.ssc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--border-color, #E2E8F0);
  margin-bottom: 16px;
}

.ssc-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.ssc-icon-wrap {
  color: var(--primary, #1677FF);
  display: flex;
  align-items: center;
}

.ssc-title {
  font-family: var(--font-heading, 'Bricolage Grotesque', sans-serif);
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--text-primary, #0F172A);
  margin: 0;
  white-space: nowrap;
}

.ssc-header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.ssc-live-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 8px;
  border-radius: 9999px;
  background: rgba(16, 185, 129, 0.12);
  color: #10B981;
  font-size: 0.6875rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.live-pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #10B981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.25);
  animation: pulse-dot 1.8s infinite;
}

.ssc-chevron {
  display: none;
}

.ssc-body-rows {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 16px;
}

.ssc-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border-color, #F1F5F9);
}

.ssc-row-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.8125rem;
  color: var(--text-secondary, #64748B);
}

.ssc-row-icon {
  width: 18px;
  height: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary, #1677FF);
}

.ssc-val {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--text-primary, #0F172A);
  text-align: right;
}

.sum-resume-val-wrap {
  display: flex;
  align-items: center;
  gap: 6px;
}

.res-truncate {
  max-width: 130px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.btn-view-resume-eye {
  background: transparent;
  border: none;
  cursor: pointer;
  color: var(--text-secondary, #64748B);
  display: flex;
  align-items: center;
  padding: 2px;
}

.btn-view-resume-eye:hover {
  color: var(--primary, #1677FF);
}

.personalized-info-box {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 10px;
  background: rgba(22, 119, 255, 0.06);
  border: 1px solid rgba(22, 119, 255, 0.15);
  margin-bottom: 16px;
}

.pib-sparkle {
  font-size: 1rem;
  flex-shrink: 0;
}

.pib-text p {
  font-size: 0.78125rem;
  line-height: 1.4;
  color: var(--primary, #1677FF);
  margin: 0;
}

.summary-status-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 10px;
  margin-bottom: 12px;
  font-size: 0.8125rem;
  font-weight: 600;
  background: rgba(16, 185, 129, 0.1);
  border: 1px solid rgba(16, 185, 129, 0.25);
  color: #10B981;
}

.summary-status-badge.invalid {
  background: rgba(245, 158, 11, 0.1);
  border-color: rgba(245, 158, 11, 0.25);
  color: #D97706;
}

.ssb-pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #10B981;
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.2);
}

.summary-status-badge.invalid .ssb-pulse-dot {
  background: #F59E0B;
  box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.2);
}

.btn-summary-continue {
  width: 100%;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: linear-gradient(135deg, #1677FF 0%, #792FFF 100%);
  border: none;
  border-radius: 12px;
  color: #FFFFFF;
  font-family: inherit;
  font-size: 0.9375rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 8px 20px rgba(22, 119, 255, 0.3);
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  margin-bottom: 8px;
}

.btn-summary-continue:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 12px 28px rgba(121, 47, 255, 0.4);
}

.btn-summary-continue:disabled {
  opacity: 0.55;
  cursor: not-allowed;
  box-shadow: none;
  transform: none;
}

.ssc-action-note {
  font-size: 0.75rem;
  color: var(--text-secondary, #64748B);
  text-align: center;
  margin: 0;
}

/* Mobile Sticky Bottom Bar */
.setup-mobile-sticky-bar {
  display: none;
}

@media (max-width: 1024px) {
  .setup-main-grid {
    grid-template-columns: 1fr;
  }
  .setup-summary-col {
    position: static;
    max-height: none;
    overflow-y: visible;
  }
  .setup-mobile-sticky-bar {
    display: block;
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 100;
    background: var(--bg-surface-elevated, #FFFFFF);
    border-top: 1px solid var(--border-color, #E2E8F0);
    padding: 12px 20px;
    box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.08);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
  }
  .smsb-inner {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .smsb-info {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.8125rem;
    font-weight: 600;
    color: var(--text-primary, #0F172A);
  }
  .smsb-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    animation: pulse-dot 1.8s infinite;
  }
  .smsb-btn {
    height: 44px;
    padding: 0 20px;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border-radius: 10px;
    font-size: 0.875rem;
    font-weight: 700;
    white-space: nowrap;
    background: linear-gradient(135deg, #1677FF 0%, #792FFF 100%);
    color: #FFFFFF;
    border: none;
    box-shadow: 0 4px 14px rgba(22, 119, 255, 0.25);
  }
}

@media (max-width: 768px) {
  .setup-hero-split {
    flex-direction: column-reverse;
    align-items: flex-start;
    gap: 20px;
  }
  .setup-hero-stage {
    align-self: center;
  }
  .setup-config-subgrid {
    grid-template-columns: 1fr;
  }
  .setup-type-grid-horizontal {
    grid-template-columns: 1fr;
  }
  .setup-mode-grid-horizontal {
    grid-template-columns: 1fr;
  }
  .option-pill-grid.trio {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .setup-hero-title {
    font-size: 1.75rem;
  }
  .setup-grid-4 {
    grid-template-columns: 1fr;
  }
}

/* Dark Theme Overrides */
[data-theme="dark"] #view-interview-setup {
  color: var(--text-primary, #F8FAFC);
}

[data-theme="dark"] .setup-card,
[data-theme="dark"] .summary-sticky-card {
  background: var(--bg-surface, #111C44);
  border-color: var(--border-color, rgba(255, 255, 255, 0.1));
}

[data-theme="dark"] .setup-hero-title {
  color: #F8FAFC;
}

[data-theme="dark"] .btn-setup-back {
  background: rgba(255, 255, 255, 0.04);
  border-color: rgba(255, 255, 255, 0.12);
  color: #CBD5E1;
}

[data-theme="dark"] .btn-setup-back:hover {
  background: rgba(255, 255, 255, 0.08);
  border-color: var(--primary, #1677FF);
  color: #60A5FA;
}

[data-theme="dark"] .setup-speech-bubble {
  background: #111C44;
  border-color: rgba(255, 255, 255, 0.12);
  color: #F8FAFC;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
}

[data-theme="dark"] .setup-resume-dropzone {
  background: rgba(255, 255, 255, 0.02);
  border-color: rgba(255, 255, 255, 0.14);
}

[data-theme="dark"] .setup-resume-preview {
  background: rgba(255, 255, 255, 0.03);
  border-color: rgba(255, 255, 255, 0.08);
}

[data-theme="dark"] .btn-change-resume {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.12);
  color: #F8FAFC;
}

[data-theme="dark"] .btn-change-resume:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #60A5FA;
}

[data-theme="dark"] .setup-featured-projects-row {
  background: rgba(255, 255, 255, 0.03);
  border-color: rgba(255, 255, 255, 0.08);
}

[data-theme="dark"] .sfp-chip {
  background: rgba(37, 99, 235, 0.2);
  border-color: rgba(59, 130, 246, 0.35);
  color: #93C5FD;
}

[data-theme="dark"] .setup-custom-dropdown {
  background: #0B1437;
  border-color: rgba(255, 255, 255, 0.14);
  color: #F8FAFC;
}

[data-theme="dark"] .role-chip {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.12);
  color: #CBD5E1;
}

[data-theme="dark"] .role-chip:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #F8FAFC;
}

[data-theme="dark"] .role-chip.active {
  background: rgba(22, 119, 255, 0.2);
  border-color: #1677FF;
  color: #60A5FA;
}

[data-theme="dark"] .setup-opt-card,
[data-theme="dark"] .setup-type-card {
  background: rgba(255, 255, 255, 0.03);
  border-color: rgba(255, 255, 255, 0.08);
}

[data-theme="dark"] .setup-opt-card:hover,
[data-theme="dark"] .setup-type-card:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: var(--primary, #1677FF);
}

[data-theme="dark"] .setup-opt-card.active,
[data-theme="dark"] .setup-type-card.active {
  background: rgba(22, 119, 255, 0.14);
  border-color: #1677FF;
}

[data-theme="dark"] .soc-title,
[data-theme="dark"] .stc-title,
[data-theme="dark"] .ssc-val,
[data-theme="dark"] .prp-filename {
  color: #F8FAFC;
}

[data-theme="dark"] .soc-sub,
[data-theme="dark"] .stc-desc,
[data-theme="dark"] .ssc-row-label,
[data-theme="dark"] .prp-meta-stats {
  color: #94A3B8;
}

[data-theme="dark"] .personalized-info-box {
  background: rgba(22, 119, 255, 0.12);
  border-color: rgba(22, 119, 255, 0.25);
}

[data-theme="dark"] .pib-text p {
  color: #93C5FD;
}

[data-theme="dark"] .setup-mobile-sticky-bar {
  background: #111C44;
  border-top-color: rgba(255, 255, 255, 0.1);
}
"""

with open('frontend/style.css', 'r', encoding='utf-8') as f:
    text = f.read()

start_idx = text.find('/* --------------------------------------------------------------------------\n   9. INTERVIEW SETUP WORKSPACE STYLES')
end_idx = text.find('/* --------------------------------------------------------------------------\n   10. CAMERA & MICROPHONE DEVICE CHECK')

if start_idx == -1 or end_idx == -1:
    print('Error: Could not locate main setup block!')
    exit(1)

# Step 1: Replace main block
text = text[:start_idx] + new_setup_css + "\n\n" + text[end_idx:]

# Step 2: Remove legacy override block
start_override = text.find('/* ==========================================================================\n   SMART SCROLL & ZERO-FRICTION INTERVIEW SETUP REDESIGN')
end_override = text.find('/* ==========================================================================\n   ENHANCED INTERVIEW PROCESS LOADING & ROOM INITIALIZATION')

if start_override != -1 and end_override != -1:
    print(f'Removing legacy override block from {start_override} to {end_override}')
    text = text[:start_override] + text[end_override:]
else:
    print('Warning: Legacy override block not found, skipping.')

with open('frontend/style.css', 'w', encoding='utf-8') as f:
    f.write(text)

print('Successfully applied setup CSS!')
