# Script to build and replace Profile and Analytics HTML markup in frontend/index.html

profile_markup = """    <!-- ==========================================================================
         PAGE A: CANDIDATE PROFILE & CREDENTIALS (#view-profile)
         ========================================================================== -->
    <div class="view-panel" id="view-profile">
      <div class="profile-page-wrapper page-container">

        <!-- A1. Header Row -->
        <header class="page-top-header">
          <div class="header-action-row">
            <button type="button" class="btn btn-ghost btn-h40" id="btn-profile-back-dash" title="Return to Candidate Dashboard">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <polyline points="15 18 9 12 15 6"></polyline>
              </svg>
              <span>Back to dashboard</span>
            </button>
            <div class="header-actions-right">
              <button type="button" class="btn btn-secondary btn-h40" id="btn-profile-to-analytics" title="Go to Performance Analytics">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <line x1="18" y1="20" x2="18" y2="10"></line>
                  <line x1="12" y1="20" x2="12" y2="4"></line>
                  <line x1="6" y1="20" x2="6" y2="14"></line>
                </svg>
                <span>View analytics</span>
              </button>
              <button type="button" class="btn btn-primary btn-h40" id="btn-profile-start-interview" title="Start Mock Interview with this Profile">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <polygon points="5 3 19 12 5 21 5 3"></polygon>
                </svg>
                <span>Start interview</span>
              </button>
            </div>
          </div>
          <div class="header-title-block">
            <h1 class="page-main-title">Candidate profile & credentials</h1>
            <p class="page-main-subtitle">Manage your personal details, target role, technical skills, and resume personalization.</p>
          </div>
        </header>

        <!-- A2. 12-Column Grid -->
        <div class="profile-12col-grid">

          <!-- Left 4 Cols: Profile Summary Card + Attached Resume Card -->
          <div class="profile-col-left">

            <!-- A3. Profile Summary Card -->
            <section class="card-base profile-summary-card" aria-labelledby="profile-summary-heading">
              <div class="profile-summary-header">
                <div class="avatar-88-wrapper">
                  <img src="assets/illustrations/hero_character.png" alt="Candidate profile photo" class="avatar-88-img" id="profile-page-avatar" onerror="this.src='assets/illustrations/hero_character.png'" />
                  <button type="button" class="avatar-camera-btn" id="btn-change-avatar" aria-label="Change profile photo" title="Upload new photo">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
                      <circle cx="12" cy="13" r="4"></circle>
                    </svg>
                  </button>
                  <input type="file" id="profile-avatar-file-input" accept="image/png,image/jpeg,image/webp" class="visually-hidden" />
                </div>
                <div class="summary-identity-info">
                  <div class="summary-name-row">
                    <h2 class="summary-user-name" id="profile-page-name-display">Candidate</h2>
                    <span class="verified-icon-chip" title="Verified candidate account" aria-label="Verified candidate">
                      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                        <polyline points="22 4 12 14.01 9 11.01"></polyline>
                      </svg>
                    </span>
                  </div>
                  <p class="summary-user-email" id="profile-page-email-display">candidate@example.com</p>
                  <div class="summary-badges-row">
                    <span class="badge-custom badge-primary" id="profile-page-role-badge">Java / Backend developer</span>
                    <span class="badge-custom badge-neutral" id="profile-page-exp-badge">Mid level</span>
                  </div>
                </div>
              </div>

              <hr class="summary-hairline-divider" />

              <dl class="summary-def-list">
                <div class="def-row">
                  <dt class="def-label">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <circle cx="12" cy="12" r="10"></circle>
                      <polyline points="12 6 12 12 16 14"></polyline>
                    </svg>
                    <span>Account status</span>
                  </dt>
                  <dd class="def-value" id="profile-page-joined">Active candidate</dd>
                </div>
                <div class="def-row">
                  <dt class="def-label">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                    </svg>
                    <span>Interview difficulty</span>
                  </dt>
                  <dd class="def-value" id="profile-page-diff-display">Intermediate</dd>
                </div>
                <div class="def-row def-row-wrap">
                  <dt class="def-label">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M22 10v6M2 10l10-5 10 5-10 5z"></path>
                      <path d="M6 12v5c3 3 9 3 12 0v-5"></path>
                    </svg>
                    <span>Degree / field</span>
                  </dt>
                  <dd class="def-value def-value-multiline" id="profile-page-edu-display">Computer Science</dd>
                </div>
              </dl>
            </section>

            <!-- A6. Attached Resume Card -->
            <section class="card-base profile-resume-card" aria-labelledby="resume-card-title">
              <div class="card-header-reusable">
                <div class="card-header-left">
                  <div class="card-header-icon-tile icon-tile-purple">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                      <polyline points="14 2 14 8 20 8"></polyline>
                      <line x1="16" y1="13" x2="8" y2="13"></line>
                      <line x1="16" y1="17" x2="8" y2="17"></line>
                      <polyline points="10 9 9 9 8 9"></polyline>
                    </svg>
                  </div>
                  <div>
                    <h3 class="card-header-title" id="resume-card-title">Attached resume</h3>
                    <p class="card-header-desc">Personalizes mock interview questions to your background</p>
                  </div>
                </div>
                <span class="badge-custom badge-success" id="profile-resume-status-badge">Active · parsed</span>
              </div>

              <!-- File Row -->
              <div class="resume-file-row" id="profile-attached-file-box">
                <div class="rfr-info-wrap">
                  <div class="rfr-doc-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"></path>
                      <polyline points="13 2 13 9 20 9"></polyline>
                    </svg>
                  </div>
                  <div class="rfr-meta">
                    <strong class="rfr-filename" id="profile-attached-filename">No resume uploaded yet</strong>
                    <span class="rfr-sub" id="profile-attached-sub">Upload your resume to extract skills</span>
                  </div>
                </div>
                <div class="rfr-actions" id="profile-attached-actions">
                  <button type="button" class="btn btn-ghost btn-sm" id="btn-replace-attached-resume" title="Upload replacement resume">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"></path>
                    </svg>
                    <span>Replace</span>
                  </button>
                  <button type="button" class="btn btn-ghost-danger btn-sm" id="btn-remove-attached-resume" title="Remove attached resume">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <polyline points="3 6 5 6 21 6"></polyline>
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    </svg>
                    <span>Remove</span>
                  </button>
                </div>
              </div>

              <!-- Upload / Parsing Status Banner -->
              <div class="profile-parsing-banner hidden" id="profile-parsing-status-banner" role="status" aria-live="polite">
                <span class="loading-spinner-sm" aria-hidden="true"></span>
                <span id="ppb-text">Parsing resume and extracting skills with AI...</span>
              </div>

              <!-- Accessible Dropzone -->
              <div class="resume-dropzone-box" id="profile-page-resume-dropzone" role="button" tabindex="0" aria-label="Drop new resume here or browse files">
                <input type="file" id="profile-page-resume-file" accept=".pdf,.docx,.txt" class="visually-hidden" aria-hidden="true" />
                <div class="dropzone-idle-view" id="prd-idle-content">
                  <div class="dropzone-icon-circle">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                      <polyline points="17 8 12 3 7 8"></polyline>
                      <line x1="12" y1="3" x2="12" y2="15"></line>
                    </svg>
                  </div>
                  <strong class="dropzone-primary-text">Drop a new resume here or browse</strong>
                  <span class="dropzone-hint-text">PDF, DOCX or TXT, up to 10 MB</span>
                </div>
                <div class="dropzone-loading-view hidden" id="prd-loading-content">
                  <span class="loading-spinner-md" aria-hidden="true"></span>
                  <span class="dropzone-loading-text">Parsing resume and extracting skills with AI...</span>
                </div>
              </div>

              <!-- A7. AI-Detected Skills -->
              <div class="ai-detected-skills-section">
                <div class="skills-section-header">
                  <h4 class="skills-section-title" id="ai-detected-skills-heading">AI-detected skills (0)</h4>
                  <span class="badge-custom badge-neutral" id="ai-skills-sync-badge">Auto-deduplicated</span>
                </div>
                <div class="ai-skills-chips-wrapper" id="profile-page-skills-tags" aria-labelledby="ai-detected-skills-heading">
                  <span class="chip-neutral chip-placeholder">Upload a resume or save skills to populate tags</span>
                </div>
                <button type="button" class="btn btn-ghost btn-sm btn-show-more-skills hidden" id="btn-show-more-skills" aria-expanded="false">
                  <span>Show more skills</span>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polyline points="6 9 12 15 18 9"></polyline>
                  </svg>
                </button>
              </div>
            </section>

          </div>

          <!-- Right 8 Cols: Form Card with 3 Sections & Sticky Bottom Bar -->
          <div class="profile-col-right">
            <section class="card-base profile-form-card" aria-labelledby="profile-form-heading">
              <div class="card-header-reusable">
                <div class="card-header-left">
                  <div class="card-header-icon-tile icon-tile-primary">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                      <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                    </svg>
                  </div>
                  <div>
                    <h2 class="card-header-title" id="profile-form-heading">Personal & technical details</h2>
                    <p class="card-header-desc">Keep your details up to date to personalize interview questions, rubrics, and reports.</p>
                  </div>
                </div>
                <span class="badge-custom badge-primary">Authenticated profile</span>
              </div>

              <form id="profile-page-form" class="profile-main-form" novalidate>

                <!-- Group 1: Personal Details -->
                <div class="form-group-section">
                  <h3 class="form-section-title">Personal details</h3>
                  <div class="form-grid-2">
                    <div class="form-field">
                      <label for="prof-page-name" class="form-label">Full name <span class="required-star">*</span></label>
                      <input type="text" id="prof-page-name" class="form-control" placeholder="Candidate Name" required autocomplete="name" />
                      <span class="field-error-msg" id="prof-name-error" aria-live="polite"></span>
                    </div>
                    <div class="form-field">
                      <label for="prof-page-target-role" class="form-label">Target job role <span class="required-star">*</span></label>
                      <div class="select-wrapper">
                        <select id="prof-page-target-role" class="form-control" required>
                          <option value="Java / Backend Developer">Java / Backend Developer</option>
                          <option value="Software Engineer">Software Engineer</option>
                          <option value="Frontend Developer">Frontend Developer</option>
                          <option value="Backend Developer">Backend Developer</option>
                          <option value="Full Stack Developer">Full Stack Developer</option>
                          <option value="Machine Learning Engineer">Machine Learning Engineer</option>
                          <option value="Data Scientist">Data Scientist</option>
                          <option value="DevOps Engineer">DevOps Engineer</option>
                          <option value="Product Manager">Product Manager</option>
                          <option value="Other">Other</option>
                        </select>
                        <svg class="select-chevron-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"></polyline></svg>
                      </div>
                      <span class="field-error-msg" id="prof-role-error" aria-live="polite"></span>
                    </div>
                  </div>

                  <div class="form-grid-3">
                    <div class="form-field">
                      <label for="prof-page-exp-type" class="form-label">Experience level <span class="required-star">*</span></label>
                      <div class="select-wrapper">
                        <select id="prof-page-exp-type" class="form-control" required>
                          <option value="Fresher">Fresher</option>
                          <option value="Mid Level">Mid level</option>
                          <option value="Senior">Senior</option>
                          <option value="Student">Student</option>
                          <option value="Entry Level">Entry level</option>
                        </select>
                        <svg class="select-chevron-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"></polyline></svg>
                      </div>
                    </div>
                    <div class="form-field">
                      <label for="prof-page-years-exp" class="form-label">Years of experience</label>
                      <input type="number" step="0.5" min="0" max="50" id="prof-page-years-exp" class="form-control tabular-nums" placeholder="1.5" />
                      <span class="field-soft-hint" id="prof-years-hint">Mid level is usually 2–4 years</span>
                    </div>
                    <div class="form-field">
                      <label for="prof-page-difficulty" class="form-label">Interview difficulty</label>
                      <div class="select-wrapper">
                        <select id="prof-page-difficulty" class="form-control">
                          <option value="Beginner">Beginner</option>
                          <option value="Intermediate" selected>Intermediate</option>
                          <option value="Advanced">Advanced</option>
                        </select>
                        <svg class="select-chevron-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"></polyline></svg>
                      </div>
                    </div>
                  </div>
                </div>

                <hr class="form-hairline-divider" />

                <!-- Group 2: Technical Skills & Projects -->
                <div class="form-group-section">
                  <h3 class="form-section-title">Technical skills</h3>

                  <!-- Skills Tag Input -->
                  <div class="form-field">
                    <div class="label-with-counter">
                      <label for="prof-tag-input-skills" class="form-label">Skills & technologies <span class="required-star">*</span></label>
                      <span class="tag-counter" id="prof-skills-count" aria-live="polite">0 skills</span>
                    </div>
                    <div class="tag-input-container" id="prof-skills-taginput-box">
                      <div class="tag-chips-list" id="prof-skills-chips-list"></div>
                      <input type="text" id="prof-tag-input-skills" class="tag-text-input" placeholder="Add a skill (press Enter or comma)..." />
                    </div>
                    <input type="hidden" id="prof-page-skills" required />
                    <span class="field-helper-text">Press Enter or comma to add. Case-insensitive and automatically deduplicated.</span>
                  </div>

                  <!-- Languages Tag Input -->
                  <div class="form-field">
                    <div class="label-with-counter">
                      <label for="prof-tag-input-langs" class="form-label">Programming languages</label>
                      <span class="tag-counter" id="prof-langs-count" aria-live="polite">0 languages</span>
                    </div>
                    <div class="tag-input-container" id="prof-langs-taginput-box">
                      <div class="tag-chips-list" id="prof-langs-chips-list"></div>
                      <input type="text" id="prof-tag-input-langs" class="tag-text-input" placeholder="Add a language (press Enter or comma)..." />
                    </div>
                    <input type="hidden" id="prof-page-languages" />
                    <span class="field-helper-text">Add languages you want to be evaluated on (e.g. Java, Python, SQL, JavaScript).</span>
                  </div>

                  <!-- Key Projects Textarea -->
                  <div class="form-field">
                    <label for="prof-page-projects" class="form-label">Key projects / technical highlights</label>
                    <textarea id="prof-page-projects" class="form-control form-textarea-120" rows="4" placeholder="Describe 1-3 flagship projects, architectural decisions, and technologies used..."></textarea>
                    <span class="field-helper-text">The AI interviewer references these projects during scenario and architecture questions.</span>
                  </div>
                </div>

                <hr class="form-hairline-divider" />

                <!-- Group 3: Education -->
                <div class="form-group-section">
                  <h3 class="form-section-title">Education</h3>
                  <div class="form-grid-2">
                    <div class="form-field">
                      <label for="prof-page-education" class="form-label">Degree / field of study</label>
                      <input type="text" id="prof-page-education" class="form-control" placeholder="e.g. Bachelor of Computer Applications (BCA)" />
                      <span class="field-helper-text">Include degree title and expected completion year if applicable.</span>
                    </div>
                    <div class="form-field">
                      <label for="prof-page-college" class="form-label">College / university</label>
                      <input type="text" id="prof-page-college" class="form-control" placeholder="e.g. Navgujarat College of Computer Applications" />
                      <span class="field-helper-text">Your alma mater or current institution.</span>
                    </div>
                  </div>
                </div>

                <!-- A5. Sticky Action Bar at Bottom of Form Card -->
                <div class="profile-sticky-action-bar">
                  <div class="action-bar-status-text" id="prof-form-status-text" aria-live="polite">
                    <span>All changes saved to your candidate account.</span>
                  </div>
                  <div class="action-bar-buttons">
                    <button type="button" class="btn btn-ghost btn-h40" id="btn-reset-profile-page" title="Discard unsaved changes">
                      <span>Reset</span>
                    </button>
                    <button type="submit" class="btn btn-primary btn-h40" id="btn-save-profile-page" disabled>
                      <span class="btn-spinner hidden" id="save-spinner" aria-hidden="true"></span>
                      <span id="save-btn-text">Save changes</span>
                    </button>
                  </div>
                </div>

              </form>
            </section>
          </div>

        </div>

      </div>
    </div>

    <!-- Resume Remove Confirmation Dialog -->
    <div class="custom-modal-overlay hidden" id="resume-remove-modal" role="dialog" aria-modal="true" aria-labelledby="resume-remove-title" aria-describedby="resume-remove-desc">
      <div class="custom-modal-card">
        <div class="modal-icon-tile icon-tile-danger">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <polyline points="3 6 5 6 21 6"></polyline>
            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
          </svg>
        </div>
        <h3 class="modal-title" id="resume-remove-title">Remove this resume?</h3>
        <p class="modal-desc" id="resume-remove-desc">Personalized questions will use your profile details only. You can re-upload your resume at any time.</p>
        <div class="modal-actions-row">
          <button type="button" class="btn btn-ghost btn-h40" id="btn-cancel-remove-resume">Cancel</button>
          <button type="button" class="btn btn-danger btn-h40" id="btn-confirm-remove-resume">Remove resume</button>
        </div>
      </div>
    </div>

    <!-- ==========================================================================
         PAGE B: PERFORMANCE ANALYTICS (#view-analytics)
         ========================================================================== -->
    <div class="view-panel" id="view-analytics">
      <div class="profile-analytics-wrapper page-container">

        <!-- Action Row Above Hero -->
        <div class="analytics-top-nav-row">
          <button type="button" class="btn btn-ghost btn-h40" id="btn-analytics-back-dash" title="Return to Candidate Dashboard">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <polyline points="15 18 9 12 15 6"></polyline>
            </svg>
            <span>Back to dashboard</span>
          </button>
          <button type="button" class="btn btn-secondary btn-h40" id="btn-analytics-to-profile" title="Manage Candidate Profile">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
              <circle cx="12" cy="7" r="4"></circle>
            </svg>
            <span>Edit profile</span>
          </button>
        </div>

        <!-- B2. Hero Card (2 Columns) -->
        <section class="card-base analytics-hero-card" aria-labelledby="analytics-hero-heading">
          <div class="hero-left-col">
            <div class="hero-avatar-identity">
              <div class="avatar-72-wrapper">
                <img src="assets/illustrations/hero_character.png" alt="Candidate profile photo" class="avatar-72-img" id="profile-avatar-img" onerror="this.src='assets/illustrations/hero_character.png'" />
                <span class="avatar-verified-mini" id="avatar-verified-check" title="Verified candidate" aria-label="Verified candidate">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polyline points="20 6 9 17 4 12"></polyline>
                  </svg>
                </span>
              </div>
              <div class="hero-identity-meta">
                <div class="hero-name-row">
                  <h1 class="hero-candidate-name" id="profile-user-name">Candidate</h1>
                  <span class="badge-custom badge-verified" id="profile-verified-badge">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                      <polyline points="20 6 9 17 4 12"></polyline>
                    </svg>
                    <span>Verified</span>
                  </span>
                </div>
                <p class="hero-degree-line" id="profile-user-subtitle">Bachelor of Computer Applications (BCA) · Expected 2026</p>
                <div class="hero-stat-chips-row">
                  <div class="hero-chip">
                    <span class="chip-label">Joined</span>
                    <strong class="chip-val" id="profile-joined-date">Recent</strong>
                  </div>
                  <div class="hero-chip">
                    <span class="chip-label">Interviews</span>
                    <strong class="chip-val tabular-nums" id="profile-interviews-count">0</strong>
                  </div>
                  <div class="hero-chip">
                    <span class="chip-label">Best score</span>
                    <strong class="chip-val tabular-nums" id="profile-best-score">—</strong>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="hero-right-col">
            <div class="hero-illustration-box">
              <img src="assets/illustrations/profile_analytics_laptop_trophy.png" alt="Interview analytics and performance progress" class="hero-illustration-img" id="profile-scene-img" />
              <p class="hero-informational-note">Consistent practice builds interview mastery and calm confidence.</p>
            </div>
          </div>
        </section>

        <!-- B3. Toolbar Row: Download Full Report & Date Filter -->
        <div class="analytics-toolbar-row">
          <button type="button" class="btn btn-secondary btn-h40" id="btn-download-full-report" title="Generate and download official PDF analytics report">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="7 10 12 15 17 10"></polyline>
              <line x1="12" y1="15" x2="12" y2="3"></line>
            </svg>
            <span>Download full report</span>
          </button>

          <div class="toolbar-filter-group" role="region" aria-label="Performance date range filter">
            <div class="segmented-control" role="radiogroup" aria-label="Date range">
              <button type="button" class="segment-btn" id="pill-7d" data-days="7" role="radio" aria-checked="false">7D</button>
              <button type="button" class="segment-btn active" id="pill-30d" data-days="30" role="radio" aria-checked="true">30D</button>
              <button type="button" class="segment-btn" id="pill-90d" data-days="90" role="radio" aria-checked="false">90D</button>
              <button type="button" class="segment-btn" id="pill-all" data-days="all" role="radio" aria-checked="false">All</button>
            </div>
            <div class="select-wrapper select-compact">
              <select id="profile-date-filter" class="form-control form-control-sm" aria-label="Select performance time window">
                <option value="7">Last 7 days</option>
                <option value="30" selected>Last 30 days</option>
                <option value="90">Last 90 days</option>
                <option value="all">All time</option>
              </select>
              <svg class="select-chevron-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="6 9 12 15 18 9"></polyline></svg>
            </div>
          </div>
        </div>

        <!-- B4. Stat Cards (4 Equal Cards) -->
        <div class="analytics-stat-grid-4">

          <!-- Card 1: Overall Score with 56px SVG Ring -->
          <div class="card-base stat-metric-card stat-metric-overall">
            <div class="stat-card-header">
              <div class="score-ring-56-wrap">
                <svg viewBox="0 0 36 36" class="score-ring-56-svg" aria-hidden="true">
                  <path class="score-ring-bg" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke-width="3.5" />
                  <path class="score-ring-fill" id="card-donut-fill" stroke-dasharray="100, 100" stroke-dashoffset="100" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke-width="3.5" stroke-linecap="round" />
                </svg>
              </div>
              <span class="stat-card-label">Overall score</span>
            </div>
            <div class="stat-card-body">
              <div class="stat-card-value tabular-nums" id="card-overall-score">—</div>
              <div class="stat-card-delta" id="trend-overall-val">No change yet</div>
            </div>
          </div>

          <!-- Card 2: Total Interviews -->
          <div class="card-base stat-metric-card">
            <div class="stat-card-header">
              <div class="card-header-icon-tile icon-tile-sky">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <rect x="2" y="7" width="20" height="14" rx="2" ry="2"></rect>
                  <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"></path>
                </svg>
              </div>
              <span class="stat-card-label">Total interviews</span>
            </div>
            <div class="stat-card-body">
              <div class="stat-card-value tabular-nums" id="card-total-interviews">0</div>
              <div class="stat-card-delta" id="trend-interviews-val">0 total</div>
            </div>
          </div>

          <!-- Card 3: Total Practice Time -->
          <div class="card-base stat-metric-card">
            <div class="stat-card-header">
              <div class="card-header-icon-tile icon-tile-purple">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <circle cx="12" cy="12" r="10"></circle>
                  <polyline points="12 6 12 12 16 14"></polyline>
                </svg>
              </div>
              <span class="stat-card-label">Practice time</span>
            </div>
            <div class="stat-card-body">
              <div class="stat-card-value tabular-nums" id="card-total-time">0m</div>
              <div class="stat-card-delta" id="trend-time-val">Recorded practice</div>
            </div>
          </div>

          <!-- Card 4: Average Score -->
          <div class="card-base stat-metric-card">
            <div class="stat-card-header">
              <div class="card-header-icon-tile icon-tile-success">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                  <polyline points="22 4 12 14.01 9 11.01"></polyline>
                </svg>
              </div>
              <span class="stat-card-label">Average score</span>
            </div>
            <div class="stat-card-body">
              <div class="stat-card-value tabular-nums" id="card-avg-score">—</div>
              <div class="stat-card-delta" id="trend-avg-val">No change yet</div>
            </div>
          </div>

        </div>

        <!-- B5. Insight Banner (Informational Only, NO button) -->
        <section class="card-base insight-banner-card" id="analytics-insight-banner" aria-label="Performance trend insight">
          <div class="insight-banner-content">
            <div class="card-header-icon-tile icon-tile-primary">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline>
                <polyline points="17 6 23 6 23 12"></polyline>
              </svg>
            </div>
            <div class="insight-banner-text-block">
              <strong class="insight-banner-heading">Performance trend</strong>
              <p class="insight-banner-msg" id="peb-message-text">Complete a few more interviews to unlock trends and personalized insights.</p>
            </div>
          </div>
        </section>

        <!-- B6. Charts Row (Radar & Score Trend) -->
        <div class="analytics-charts-grid" id="profile-analytics-charts">

          <!-- Radar Chart Card -->
          <section class="card-base chart-card" aria-labelledby="radar-chart-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-primary">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polygon points="12 2 2 12 12 22 22 12"></polygon>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="radar-chart-title">Competency radar</h3>
                  <p class="card-header-desc">Core skills benchmarked against baseline standards</p>
                </div>
              </div>
            </div>
            <div class="radar-chart-layout">
              <div class="radar-canvas-wrap">
                <canvas id="perf-radar-canvas" role="img" aria-label="Competency radar chart depicting scores across five interview dimensions"></canvas>
              </div>
              <div class="radar-axis-legend" id="radar-axis-legend">
                <div class="legend-row">
                  <span class="legend-dot dot-primary"></span>
                  <span class="legend-name">Your score</span>
                </div>
                <div class="legend-row">
                  <span class="legend-dot dot-neutral-dashed"></span>
                  <span class="legend-name">Target benchmark (70%)</span>
                </div>
              </div>
            </div>
          </section>

          <!-- Score Trend Card -->
          <section class="card-base chart-card" aria-labelledby="trend-chart-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-sky">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <line x1="18" y1="20" x2="18" y2="10"></line>
                    <line x1="12" y1="20" x2="12" y2="4"></line>
                    <line x1="6" y1="20" x2="6" y2="14"></line>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="trend-chart-title">Score trend over time</h3>
                  <p class="card-header-desc">Overall evaluation scores per completed session</p>
                </div>
              </div>
              <span class="badge-custom badge-primary" id="trend-callout-badge" style="display: none;">
                Latest: <strong id="trend-callout-val" class="tabular-nums">0.0%</strong>
              </span>
            </div>
            <div class="trend-chart-layout">
              <div class="trend-canvas-wrap">
                <canvas id="score-trend-canvas" role="img" aria-label="Chronological line chart showing score progress across completed interviews"></canvas>
              </div>
              <div class="chart-empty-hint hidden" id="trend-empty-hint">
                <p>Complete 2 or more interviews to see your trend curve over time.</p>
              </div>
            </div>
          </section>

        </div>

        <!-- B7. Detailed Metrics & Top Skills -->
        <div class="analytics-metrics-skills-grid">

          <!-- 5 Mini Metrics -->
          <section class="card-base metrics-detail-card" aria-labelledby="detailed-metrics-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-purple">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <rect x="3" y="3" width="7" height="7"></rect>
                    <rect x="14" y="3" width="7" height="7"></rect>
                    <rect x="14" y="14" width="7" height="7"></rect>
                    <rect x="3" y="14" width="7" height="7"></rect>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="detailed-metrics-title">Detailed metrics</h3>
                  <p class="card-header-desc">Granular scores across technical and delivery criteria</p>
                </div>
              </div>
            </div>

            <div class="detailed-metrics-tiles-grid">
              <div class="metric-mini-tile">
                <div class="mmt-icon-tile">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                </div>
                <div class="mmt-val tabular-nums" id="det-metric-quality">—</div>
                <div class="mmt-label">Answer quality</div>
              </div>
              <div class="metric-mini-tile">
                <div class="mmt-icon-tile">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path></svg>
                </div>
                <div class="mmt-val tabular-nums" id="det-metric-comm">—</div>
                <div class="mmt-label">Communication</div>
              </div>
              <div class="metric-mini-tile">
                <div class="mmt-icon-tile">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                </div>
                <div class="mmt-val tabular-nums" id="det-metric-visual">—</div>
                <div class="mmt-label">Visual presence</div>
              </div>
              <div class="metric-mini-tile">
                <div class="mmt-icon-tile">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
                </div>
                <div class="mmt-val tabular-nums" id="det-metric-qp">—</div>
                <div class="mmt-label">Question accuracy</div>
              </div>
              <div class="metric-mini-tile">
                <div class="mmt-icon-tile">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon></svg>
                </div>
                <div class="mmt-val tabular-nums" id="det-metric-conf">—</div>
                <div class="mmt-label">Confidence</div>
              </div>
            </div>
          </section>

          <!-- Top Skills Progress -->
          <section class="card-base skills-progress-card" aria-labelledby="top-skills-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-primary">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="top-skills-title">Top skills</h3>
                  <p class="card-header-desc">Ranked competency proficiencies from evaluations</p>
                </div>
              </div>
            </div>

            <div class="skills-progress-list" id="profile-skills-list">
              <div class="skill-progress-row">
                <div class="spr-header">
                  <span class="spr-name">Communication</span>
                  <span class="spr-val tabular-nums" id="skill-val-comm">No data yet</span>
                </div>
                <div class="spr-bar-track">
                  <div class="spr-bar-fill" id="skill-bar-comm" style="width: 0%;"></div>
                </div>
              </div>
              <div class="skill-progress-row">
                <div class="spr-header">
                  <span class="spr-name">Technical knowledge</span>
                  <span class="spr-val tabular-nums" id="skill-val-tech">No data yet</span>
                </div>
                <div class="spr-bar-track">
                  <div class="spr-bar-fill" id="skill-bar-tech" style="width: 0%;"></div>
                </div>
              </div>
              <div class="skill-progress-row">
                <div class="spr-header">
                  <span class="spr-name">Problem solving</span>
                  <span class="spr-val tabular-nums" id="skill-val-prob">No data yet</span>
                </div>
                <div class="spr-bar-track">
                  <div class="spr-bar-fill" id="skill-bar-prob" style="width: 0%;"></div>
                </div>
              </div>
              <div class="skill-progress-row">
                <div class="spr-header">
                  <span class="spr-name">Confidence</span>
                  <span class="spr-val tabular-nums" id="skill-val-conf">No data yet</span>
                </div>
                <div class="spr-bar-track">
                  <div class="spr-bar-fill" id="skill-bar-conf" style="width: 0%;"></div>
                </div>
              </div>
            </div>
          </section>

        </div>

        <!-- B8 & B9. Recent Reports & AI Insights (Equal Height Grid) -->
        <div class="analytics-reports-insights-grid">

          <!-- B8. Recent Interview Reports -->
          <section class="card-base reports-card-equal" aria-labelledby="recent-reports-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-sky">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="recent-reports-title">Recent interview reports</h3>
                  <p class="card-header-desc">Review full rubrics, transcripts, and downloadable PDFs</p>
                </div>
              </div>
              <button type="button" class="btn btn-ghost btn-sm" id="btn-recent-reports-view-all">View all</button>
            </div>

            <div class="reports-list-container" id="profile-recent-reports-list">
              <div class="reports-empty-state">
                <p>No interview sessions recorded yet.</p>
              </div>
            </div>
          </section>

          <!-- B9. AI Insights -->
          <section class="card-base insights-card-equal" aria-labelledby="ai-insights-title">
            <div class="card-header-reusable">
              <div class="card-header-left">
                <div class="card-header-icon-tile icon-tile-purple">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <circle cx="12" cy="12" r="10"></circle>
                    <line x1="12" y1="16" x2="12" y2="12"></line>
                    <line x1="12" y1="8" x2="12.01" y2="8"></line>
                  </svg>
                </div>
                <div>
                  <h3 class="card-header-title" id="ai-insights-title">AI insights</h3>
                  <p class="card-header-desc">Key diagnostic observations from your latest session</p>
                </div>
              </div>
            </div>

            <div class="ai-insights-rows-list" id="profile-ai-insights-list">
              <div class="empty-insights-state">
                <p>Complete an interview session to generate diagnostic AI insights.</p>
              </div>
            </div>
          </section>

        </div>

        <!-- B10. Recommendations Row (12 Cols, 3 Equal Cards) -->
        <section class="analytics-recommendations-section" aria-labelledby="recs-section-title">
          <div class="section-title-wrap">
            <h3 class="section-title-text" id="recs-section-title">Personalized recommendations</h3>
            <p class="section-subtitle-text">Targeted action items to accelerate your interview readiness</p>
          </div>

          <div class="recommendations-3col-grid" id="profile-recommendations-list">
            <div class="card-base rec-card-equal">
              <div class="card-header-icon-tile icon-tile-primary">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <circle cx="12" cy="12" r="10"></circle>
                  <circle cx="12" cy="12" r="6"></circle>
                  <circle cx="12" cy="12" r="2"></circle>
                </svg>
              </div>
              <h4 class="rec-card-title">Establish baseline</h4>
              <p class="rec-card-desc">Start with an Easy or Medium interview in your target role to establish a baseline score.</p>
            </div>
            <div class="card-base rec-card-equal">
              <div class="card-header-icon-tile icon-tile-sky">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M12 2a7 7 0 0 1 7 7c0 2.38-1.19 4.47-3 5.74V17a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1v-2.26C6.19 13.47 5 11.38 5 9a7 7 0 0 1 7-7z"></path>
                  <line x1="9" y1="21" x2="15" y2="21"></line>
                </svg>
              </div>
              <h4 class="rec-card-title">Articulate architecture</h4>
              <p class="rec-card-desc">Speak clearly into your microphone and articulate your architectural and algorithmic thought process.</p>
            </div>
            <div class="card-base rec-card-equal">
              <div class="card-header-icon-tile icon-tile-success">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
                  <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
                </svg>
              </div>
              <h4 class="rec-card-title">Review core patterns</h4>
              <p class="rec-card-desc">Review key data structures, algorithms, and system design patterns for your target domain.</p>
            </div>
          </div>
        </section>

        <!-- B11. Single CTA Strip at Bottom (Fully Inside Container) -->
        <section class="card-base single-cta-strip-card" aria-label="Start interview call to action">
          <div class="cta-strip-content">
            <div class="cta-strip-text">
              <h3 class="cta-strip-title">Ready for your next mock interview?</h3>
              <p class="cta-strip-subtitle">Practice role-specific technical questions with real-time AI speech, vision, and concept evaluation.</p>
            </div>
            <button type="button" class="btn btn-primary btn-h40" id="btn-profile-cta-start">
              <span>Start interview</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <polyline points="9 18 15 12 9 6"></polyline>
              </svg>
            </button>
          </div>
        </section>

      </div>
    </div>
"""

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

start_marker = '<div class="view-panel" id="view-profile">'
end_marker = '<div class="view-panel" id="view-interview-setup">'

start_pos = html.find(start_marker)
end_pos = html.find(end_marker)

if start_pos == -1 or end_pos == -1:
    raise ValueError(f"Markers not found: start_pos={start_pos}, end_pos={end_pos}")

new_html = html[:start_pos] + profile_markup + html[end_pos:]

with open('frontend/index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print("Successfully replaced Profile and Analytics markup in frontend/index.html!")
