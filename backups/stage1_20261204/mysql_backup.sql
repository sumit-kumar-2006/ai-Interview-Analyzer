-- MySQL Stage 1 Backup (2026-12-04T14:00:50.671688Z)
SET FOREIGN_KEY_CHECKS=0;

DROP TABLE IF EXISTS `audit_log`;
CREATE TABLE `audit_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `admin_user_id` int(11) DEFAULT NULL,
  `admin_email` varchar(255) NOT NULL,
  `action` varchar(100) NOT NULL,
  `target_type` varchar(64) NOT NULL,
  `target_id` varchar(64) DEFAULT NULL,
  `details_json` longtext DEFAULT NULL,
  `ip_address` varchar(64) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_audit_admin_user` (`admin_user_id`),
  KEY `idx_audit_admin_email` (`admin_email`),
  KEY `idx_audit_action` (`action`),
  KEY `idx_audit_target_type` (`target_type`),
  KEY `idx_audit_created_at` (`created_at`),
  CONSTRAINT `fk_audit_admin_user` FOREIGN KEY (`admin_user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=858 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `dataset_imports`;
CREATE TABLE `dataset_imports` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `import_key` varchar(128) NOT NULL,
  `dataset_name` varchar(150) NOT NULL,
  `source_type` varchar(50) NOT NULL,
  `source_path` varchar(500) DEFAULT NULL,
  `source_license` varchar(120) DEFAULT NULL,
  `rows_read` int(11) NOT NULL DEFAULT 0,
  `rows_imported` int(11) NOT NULL DEFAULT 0,
  `rows_updated` int(11) NOT NULL DEFAULT 0,
  `rows_skipped` int(11) NOT NULL DEFAULT 0,
  `dedup_threshold` float DEFAULT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'completed',
  `summary_json` longtext DEFAULT NULL,
  `uploaded_by` int(11) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `import_key` (`import_key`),
  KEY `idx_di_name` (`dataset_name`),
  KEY `idx_di_source_type` (`source_type`),
  KEY `idx_di_status` (`status`),
  KEY `idx_di_uploaded_by` (`uploaded_by`),
  KEY `idx_di_created_at` (`created_at`),
  CONSTRAINT `fk_di_uploaded_by` FOREIGN KEY (`uploaded_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=18 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `interviews`;
CREATE TABLE `interviews` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `resume_filename` varchar(255) DEFAULT NULL,
  `parsed_resume` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`parsed_resume`)),
  `created_at` datetime NOT NULL,
  `completed_at` datetime DEFAULT NULL,
  `duration_seconds` float DEFAULT NULL,
  `overall_score` float DEFAULT NULL,
  `questions_answered` int(11) NOT NULL,
  `questions_skipped` int(11) NOT NULL,
  `target_role` varchar(255) DEFAULT NULL,
  `experience_level` varchar(100) DEFAULT NULL,
  `technical_score` float DEFAULT NULL,
  `communication_score` float DEFAULT NULL,
  `interview_type` varchar(50) DEFAULT NULL,
  `difficulty` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_interviews_user_id` (`user_id`),
  KEY `ix_interviews_id` (`id`),
  KEY `idx_interviews_type` (`interview_type`),
  KEY `idx_interviews_diff` (`difficulty`),
  CONSTRAINT `1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=928 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `ml_models`;
CREATE TABLE `ml_models` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `model_key` varchar(128) NOT NULL,
  `task_name` varchar(64) NOT NULL,
  `model_name` varchar(128) NOT NULL,
  `model_family` varchar(128) NOT NULL DEFAULT 'classical_sklearn',
  `vectorizer_spec` varchar(255) NOT NULL,
  `artifact_path` varchar(255) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `is_weak_label` tinyint(1) NOT NULL DEFAULT 1,
  `test_accuracy` float DEFAULT NULL,
  `test_f1_macro` float DEFAULT NULL,
  `baseline_accuracy` float DEFAULT NULL,
  `lift_accuracy` float DEFAULT NULL,
  `confusion_matrix_json` longtext DEFAULT NULL,
  `disclosure_text` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `version` varchar(32) NOT NULL DEFAULT 'v1',
  `previous_version` varchar(32) DEFAULT NULL,
  `previous_artifact_path` varchar(255) DEFAULT NULL,
  `n_train` int(11) NOT NULL DEFAULT 0,
  `n_val` int(11) NOT NULL DEFAULT 0,
  `n_test` int(11) NOT NULL DEFAULT 0,
  `baseline_f1_macro` float DEFAULT NULL,
  `lift_f1_macro` float DEFAULT NULL,
  `gold_eval_json` longtext DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `model_key` (`model_key`),
  KEY `idx_mlm_task` (`task_name`),
  KEY `idx_mlm_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `ml_training_runs`;
CREATE TABLE `ml_training_runs` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `run_key` varchar(128) NOT NULL,
  `ml_model_id` int(11) DEFAULT NULL,
  `task_name` varchar(64) NOT NULL,
  `model_name` varchar(128) NOT NULL,
  `is_selected` tinyint(1) NOT NULL DEFAULT 0,
  `is_weak_label` tinyint(1) NOT NULL DEFAULT 1,
  `n_train` int(11) NOT NULL DEFAULT 0,
  `n_val` int(11) NOT NULL DEFAULT 0,
  `n_test` int(11) NOT NULL DEFAULT 0,
  `cv_5fold_f1_macro` float DEFAULT NULL,
  `val_accuracy` float DEFAULT NULL,
  `val_f1_macro` float DEFAULT NULL,
  `test_accuracy` float NOT NULL,
  `test_precision_macro` float DEFAULT NULL,
  `test_recall_macro` float DEFAULT NULL,
  `test_f1_macro` float NOT NULL,
  `lift_acc_vs_rule` float DEFAULT NULL,
  `lift_f1_vs_rule` float DEFAULT NULL,
  `best_params_json` text DEFAULT NULL,
  `per_class_test_json` longtext DEFAULT NULL,
  `confusion_matrix_json` longtext DEFAULT NULL,
  `warnings_json` longtext DEFAULT NULL,
  `gold_eval_json` longtext DEFAULT NULL,
  `fit_seconds` float DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `job_id` varchar(64) DEFAULT NULL,
  `status` varchar(32) NOT NULL DEFAULT 'completed',
  `error_message` text DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `run_key` (`run_key`),
  KEY `idx_mlr_model_id` (`ml_model_id`),
  KEY `idx_mlr_task` (`task_name`),
  KEY `idx_mlr_model_name` (`model_name`),
  KEY `idx_mlr_selected` (`is_selected`),
  KEY `idx_mlr_created_at` (`created_at`),
  KEY `idx_mlr_job_id` (`job_id`),
  KEY `idx_mlr_status` (`status`),
  CONSTRAINT `fk_mlr_model` FOREIGN KEY (`ml_model_id`) REFERENCES `ml_models` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=109 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `question_results`;
CREATE TABLE `question_results` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `interview_id` int(11) NOT NULL,
  `question_number` int(11) NOT NULL,
  `question` text NOT NULL,
  `reference_answer` text DEFAULT NULL,
  `transcript` text DEFAULT NULL,
  `final_score` float DEFAULT NULL,
  `semantic_similarity` float DEFAULT NULL,
  `relevance_score` float DEFAULT NULL,
  `concept_coverage` float DEFAULT NULL,
  `completeness` float DEFAULT NULL,
  `communication_score` float DEFAULT NULL,
  `ai_feedback` text DEFAULT NULL,
  `strengths` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`strengths`)),
  `areas_for_improvement` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`areas_for_improvement`)),
  `speech_analysis` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`speech_analysis`)),
  `visual_analysis` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`visual_analysis`)),
  `evaluation_spec` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`evaluation_spec`)),
  `correct_concepts` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`correct_concepts`)),
  `missing_concepts` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`missing_concepts`)),
  `incorrect_claims` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`incorrect_claims`)),
  `rubric_scores` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`rubric_scores`)),
  `attempt_count` int(11) DEFAULT 1,
  PRIMARY KEY (`id`),
  KEY `ix_question_results_interview_id` (`interview_id`),
  KEY `ix_question_results_id` (`id`),
  CONSTRAINT `1` FOREIGN KEY (`interview_id`) REFERENCES `interviews` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=516 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `questions`;
CREATE TABLE `questions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `source_id` varchar(64) NOT NULL,
  `question_text` text NOT NULL,
  `reference_answer` text NOT NULL,
  `skill` varchar(100) DEFAULT NULL,
  `role` varchar(100) DEFAULT NULL,
  `difficulty` varchar(50) DEFAULT NULL,
  `category` varchar(100) DEFAULT NULL,
  `source_dataset` varchar(100) NOT NULL,
  `source_version` varchar(50) NOT NULL DEFAULT '1.0',
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `interview_type` varchar(50) DEFAULT 'technical',
  `is_weak_label` tinyint(1) NOT NULL DEFAULT 1,
  `exposure_count` int(11) NOT NULL DEFAULT 0,
  `skills` text DEFAULT NULL,
  `split` varchar(20) DEFAULT NULL,
  `label_source` varchar(64) DEFAULT 'weak_rule',
  PRIMARY KEY (`id`),
  UNIQUE KEY `source_id` (`source_id`),
  KEY `idx_questions_source_id` (`source_id`),
  KEY `idx_questions_category` (`category`),
  KEY `idx_questions_role` (`role`),
  KEY `idx_questions_difficulty` (`difficulty`),
  KEY `idx_questions_skill` (`skill`),
  KEY `idx_questions_is_active` (`is_active`),
  KEY `idx_questions_interview_type` (`interview_type`),
  KEY `idx_questions_split` (`split`),
  KEY `idx_questions_label_source` (`label_source`),
  KEY `idx_questions_exposure` (`exposure_count`)
) ENGINE=InnoDB AUTO_INCREMENT=194433 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `roles`;
CREATE TABLE `roles` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `canonical_role` varchar(120) NOT NULL,
  `ui_chip_label` varchar(80) NOT NULL,
  `dataset_roles_json` longtext NOT NULL,
  `fallback_roles_json` longtext NOT NULL,
  `keywords_json` longtext NOT NULL,
  `question_count` int(11) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `requires_both_buckets` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `canonical_role` (`canonical_role`),
  UNIQUE KEY `ui_chip_label` (`ui_chip_label`),
  KEY `idx_roles_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `skill_synonyms`;
CREATE TABLE `skill_synonyms` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `skill_id` int(11) NOT NULL,
  `alias` varchar(120) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `alias` (`alias`),
  KEY `idx_ss_skill_id` (`skill_id`),
  CONSTRAINT `fk_ss_skill` FOREIGN KEY (`skill_id`) REFERENCES `skills` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=154 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `skills`;
CREATE TABLE `skills` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `canonical_name` varchar(100) NOT NULL,
  `category` varchar(100) DEFAULT NULL,
  `min_target_questions` int(11) NOT NULL DEFAULT 20,
  `question_count` int(11) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `canonical_name` (`canonical_name`),
  KEY `idx_skills_category` (`category`),
  KEY `idx_skills_active` (`is_active`)
) ENGINE=InnoDB AUTO_INCREMENT=65 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `system_settings`;
CREATE TABLE `system_settings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `setting_key` varchar(100) NOT NULL,
  `setting_value_json` longtext NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  `updated_by` int(11) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `setting_key` (`setting_key`),
  KEY `idx_sysset_updated_by` (`updated_by`),
  CONSTRAINT `fk_sysset_user` FOREIGN KEY (`updated_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `user_profiles`;
CREATE TABLE `user_profiles` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `name` varchar(255) DEFAULT NULL,
  `education` varchar(255) DEFAULT NULL,
  `college` varchar(255) DEFAULT NULL,
  `experience_type` varchar(100) DEFAULT NULL,
  `years_of_experience` float DEFAULT NULL,
  `target_role` varchar(255) DEFAULT NULL,
  `skills` text DEFAULT NULL,
  `programming_languages` text DEFAULT NULL,
  `projects` text DEFAULT NULL,
  `resume_text` text DEFAULT NULL,
  `resume_filename` varchar(255) DEFAULT NULL,
  `parsed_resume` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`parsed_resume`)),
  `job_description` text DEFAULT NULL,
  `interview_difficulty` varchar(50) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  `avatar_url` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_user_profiles_user_id` (`user_id`),
  KEY `ix_user_profiles_id` (`id`),
  CONSTRAINT `1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=96 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `user_question_history`;
CREATE TABLE `user_question_history` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `question_id` int(11) NOT NULL,
  `session_id` varchar(64) NOT NULL,
  `asked_at` datetime NOT NULL,
  `score` float DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_user_question_history_id` (`id`),
  KEY `ix_user_question_history_question_id` (`question_id`),
  KEY `ix_user_question_history_session_id` (`session_id`),
  KEY `ix_user_question_history_user_id` (`user_id`),
  KEY `ix_user_question_history_asked_at` (`asked_at`),
  CONSTRAINT `1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `2` FOREIGN KEY (`question_id`) REFERENCES `questions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=945 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `email` varchar(255) NOT NULL,
  `hashed_password` varchar(255) NOT NULL,
  `full_name` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `is_admin` tinyint(1) NOT NULL DEFAULT 0,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `deleted_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `ix_users_email` (`email`),
  KEY `ix_users_id` (`id`),
  KEY `idx_users_is_active` (`is_active`),
  KEY `idx_users_deleted_at` (`deleted_at`)
) ENGINE=InnoDB AUTO_INCREMENT=2827 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS=1;