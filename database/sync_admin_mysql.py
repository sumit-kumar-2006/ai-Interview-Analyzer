"""
================================================================================
ADMIN STEP 1-2: IDEMPOTENT MYSQL SYNC (QUESTIONS, SKILLS, ROLES, ML ARTIFACTS)
================================================================================

Idempotently syncs existing project artifacts into MySQL (`utf8mb4` only):
1. Question Dataset (`ml/ml_pipeline/unified_dataset.csv`) -> `questions` + `dataset_imports`
   (updates `label_source`, `split`, `skills`, `is_active`; preserves `exposure_count`)
2. Skills & Synonyms (`config/skill_synonyms.yaml` + resume skills) -> `skills` + `skill_synonyms`
   (calculates real active `question_count` per skill from MySQL `questions`)
3. Roles (`config/role_mapping.yaml`) -> `roles`
   (calculates real active `question_count` per UI role pool from MySQL `questions`)
4. Classical ML Artifacts (`ml/evaluation/classifier_model_comparison.json` &
   `ml/evaluation/confusion_matrix_*.json`) -> `ml_models` + `ml_training_runs`

Prints exact read / imported / updated / skipped counters. Safe to run repeatedly.
"""

import os
import sys
import re
import json
import hashlib
from typing import Dict, Any, List
import pandas as pd
import yaml
from sqlalchemy import text

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from backend.app.database import engine, SessionLocal, DB_NAME, get_mysql_connection
from backend.app.models import (
    Question,
    DatasetImport,
    MLModel,
    MLTrainingRun,
    Skill,
    SkillSynonym,
    Role,
    SystemSetting,
)
from ml.ml_pipeline.text_utils import clean_ml_text, normalize_skill
from database.migrate_admin_schema import run_admin_schema_migration

UNIFIED_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "unified_dataset.csv")
SUMMARY_JSON = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "unified_splits_summary.json")
SKILL_YAML = os.path.join(REPO_ROOT, "config", "skill_synonyms.yaml")
ROLE_YAML = os.path.join(REPO_ROOT, "config", "role_mapping.yaml")
DIFF_MIX_YAML = os.path.join(REPO_ROOT, "config", "difficulty_mix.yaml")
SCORING_YAML = os.path.join(REPO_ROOT, "config", "scoring_weights.yaml")
COMP_JSON = os.path.join(REPO_ROOT, "ml", "evaluation", "classifier_model_comparison.json")
CM_DIFF_JSON = os.path.join(REPO_ROOT, "ml", "evaluation", "confusion_matrix_difficulty.json")
CM_CAT_JSON = os.path.join(REPO_ROOT, "ml", "evaluation", "confusion_matrix_category.json")


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _label_source_for_row(row: pd.Series) -> str:
    diff_src = str(row.get("difficulty_source") or "").strip().lower()
    is_weak = str(row.get("is_weak_label") or "").strip().lower() in ("true", "1", "yes")
    cat = str(row.get("category") or "").strip().lower()
    if not is_weak and "human" in diff_src:
        return "human_gold"
    if cat == "behavioral":
        return "rule_behavioral"
    return diff_src[:64] if diff_src else "weak_rule"


def _norm_q_key(text: str) -> str:
    t = re.sub(r"[^\w\s]", " ", str(text or "").strip().lower())
    return re.sub(r"\s+", " ", t).strip()


def sync_questions_and_import_log() -> Dict[str, Any]:
    if not os.path.exists(UNIFIED_CSV):
        raise FileNotFoundError(f"Unified dataset missing at {UNIFIED_CSV}")

    df = pd.read_csv(UNIFIED_CSV)
    file_hash = _sha256_file(UNIFIED_CSV)
    import_key = f"unified_dataset_{file_hash[:16]}"

    rows_read = int(len(df))
    imported = 0
    updated = 0
    skipped = 0

    with SessionLocal() as db:
        all_existing = db.query(Question).all()
        existing_by_sid: Dict[str, Question] = {q.source_id: q for q in all_existing}
        existing_by_norm_q: Dict[str, Question] = {_norm_q_key(q.question_text): q for q in all_existing}
        seen_ids = set()

        for _, row in df.iterrows():
            sid = str(row["question_id"]).strip()
            q_text = str(row["question"]).strip()
            nq = _norm_q_key(q_text)
            ans_text = str(row["ideal_answer"]).strip()
            cat = str(row.get("domain_category") or "Technical").strip()
            itype = str(row.get("category") or "technical").strip().lower()
            diff = str(row.get("difficulty") or "Medium").strip().capitalize()
            role_val = str(row.get("role") or "Software Engineer").strip()
            topic = str(row.get("topic") or "General").strip()
            skills_raw = str(row.get("skills") or topic).strip()
            src_ds = str(row.get("source_dataset") or "unified").strip()
            split = str(row.get("split") or "train").strip()
            is_weak = str(row.get("is_weak_label") or "True").strip().lower() in ("true", "1", "yes")
            lbl_src = _label_source_for_row(row)

            q = existing_by_sid.get(sid) or existing_by_norm_q.get(nq)
            if q is None:
                q_new = Question(
                    source_id=sid,
                    question_text=q_text,
                    reference_answer=ans_text,
                    skill=topic[:100],
                    skills=skills_raw,
                    role=role_val[:100],
                    difficulty=diff[:50],
                    category=cat[:100],
                    interview_type=itype[:50],
                    is_weak_label=is_weak,
                    label_source=lbl_src,
                    exposure_count=0,
                    source_dataset=src_ds[:100],
                    source_version="2.0",
                    split=split[:20],
                    is_active=1,
                )
                db.add(q_new)
                db.flush()
                seen_ids.add(q_new.id)
                existing_by_sid[sid] = q_new
                existing_by_norm_q[nq] = q_new
                imported += 1
            else:
                seen_ids.add(q.id)
                changed = False
                checks = [
                    ("question_text", q_text),
                    ("reference_answer", ans_text),
                    ("skill", topic[:100]),
                    ("skills", skills_raw),
                    ("role", role_val[:100]),
                    ("difficulty", diff[:50]),
                    ("category", cat[:100]),
                    ("interview_type", itype[:50]),
                    ("is_weak_label", is_weak),
                    ("label_source", lbl_src),
                    ("split", split[:20]),
                    ("is_active", 1),
                ]
                for attr, val in checks:
                    if getattr(q, attr) != val:
                        setattr(q, attr, val)
                        changed = True
                if changed:
                    updated += 1
                else:
                    skipped += 1

        # Backfill any existing inactive DB rows that still have NULL label_source
        for q in all_existing:
            if q.id not in seen_ids and not q.label_source:
                q.label_source = "weak_rule" if q.is_weak_label else "legacy"
                updated += 1

        existing_imp = (
            db.query(DatasetImport).filter(DatasetImport.import_key == import_key).first()
        )
        summary_data = {}
        if os.path.exists(SUMMARY_JSON):
            with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
                summary_data = json.load(f)

        imp_status = "unchanged" if (existing_imp is not None and imported == 0 and updated == 0) else "completed"
        if existing_imp is None:
            db.add(
                DatasetImport(
                    import_key=import_key,
                    dataset_name="unified_dataset_v2",
                    source_type="unified_csv",
                    source_path="ml/ml_pipeline/unified_dataset.csv",
                    source_license="mixed (academic QA + GPL-3.0 behavioral)",
                    rows_read=rows_read,
                    rows_imported=imported,
                    rows_updated=updated,
                    rows_skipped=skipped,
                    dedup_threshold=0.85,
                    status="completed",
                    summary_json=summary_data,
                )
            )
            imp_imported = 1
            imp_skipped = 0
        else:
            imp_imported = 0
            imp_skipped = 1

        db.commit()

    return {
        "questions": {
            "rows_read": rows_read,
            "rows_imported": imported,
            "rows_updated": updated,
            "rows_skipped": skipped,
        },
        "dataset_imports": {
            "rows_read": 1,
            "rows_imported": imp_imported,
            "rows_skipped": imp_skipped,
            "import_key": import_key,
            "status": imp_status,
        },
    }


def _count_questions_for_skill(active_questions: List[Question], canon_skill: str) -> int:
    target_canon = normalize_skill(canon_skill).lower()
    target_clean = clean_ml_text(canon_skill)
    cnt = 0
    for q in active_questions:
        raw_tokens = [t.strip() for t in (q.skills or q.skill or "").replace(";", ",").split(",") if t.strip()]
        norm_tokens = {normalize_skill(t).lower() for t in raw_tokens}
        q_blob = clean_ml_text(f"{q.question_text} {q.skill or ''} {q.skills or ''}")
        if target_canon in norm_tokens or (len(target_clean) >= 3 and target_clean in q_blob):
            cnt += 1
    return cnt


def sync_skills_and_synonyms() -> Dict[str, Any]:
    if not os.path.exists(SKILL_YAML):
        raise FileNotFoundError(f"Skill synonyms YAML missing: {SKILL_YAML}")

    with open(SKILL_YAML, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    aliases_map: Dict[str, str] = cfg.get("aliases") or {}
    resume_skills_target = []
    if os.path.exists(SUMMARY_JSON):
        with open(SUMMARY_JSON, "r", encoding="utf-8") as f:
            resume_skills_target = list((json.load(f).get("resume_skills_coverage") or {}).keys())

    # Build canonical skill -> sorted aliases set
    canon_to_aliases: Dict[str, set] = {}
    for raw_alias, canon in aliases_map.items():
        c_str = str(canon).strip()
        a_str = str(raw_alias).strip().lower()
        canon_to_aliases.setdefault(c_str, set()).add(a_str)
    for rs in resume_skills_target:
        canon_to_aliases.setdefault(str(rs).strip(), set()).add(str(rs).strip().lower())

    skills_read = len(canon_to_aliases)
    skills_imported = 0
    skills_updated = 0
    skills_skipped = 0

    syn_read = sum(len(v) for v in canon_to_aliases.values())
    syn_imported = 0
    syn_updated = 0
    syn_skipped = 0

    with SessionLocal() as db:
        active_qs = db.query(Question).filter(Question.is_active == 1).all()
        existing_skills: Dict[str, Skill] = {s.canonical_name: s for s in db.query(Skill).all()}

        for canon_name, alias_set in sorted(canon_to_aliases.items()):
            q_cnt = _count_questions_for_skill(active_qs, canon_name)
            sk = existing_skills.get(canon_name)
            if sk is None:
                sk = Skill(
                    canonical_name=canon_name,
                    category="resume_core" if canon_name in resume_skills_target else "taxonomy",
                    min_target_questions=20,
                    question_count=q_cnt,
                    is_active=True,
                )
                db.add(sk)
                db.flush()
                existing_skills[canon_name] = sk
                skills_imported += 1
            else:
                changed = False
                expected_cat = "resume_core" if canon_name in resume_skills_target else "taxonomy"
                if sk.question_count != q_cnt:
                    sk.question_count = q_cnt
                    changed = True
                if sk.category != expected_cat:
                    sk.category = expected_cat
                    changed = True
                if changed:
                    skills_updated += 1
                else:
                    skills_skipped += 1

        db.flush()
        existing_syns: Dict[str, SkillSynonym] = {ss.alias: ss for ss in db.query(SkillSynonym).all()}

        for canon_name, alias_set in sorted(canon_to_aliases.items()):
            skill_id = existing_skills[canon_name].id
            for al in sorted(alias_set):
                row = existing_syns.get(al)
                if row is None:
                    new_ss = SkillSynonym(skill_id=skill_id, alias=al)
                    db.add(new_ss)
                    existing_syns[al] = new_ss
                    syn_imported += 1
                elif row.skill_id != skill_id:
                    row.skill_id = skill_id
                    syn_updated += 1
                else:
                    syn_skipped += 1

        db.commit()

    return {
        "skills": {
            "rows_read": skills_read,
            "rows_imported": skills_imported,
            "rows_updated": skills_updated,
            "rows_skipped": skills_skipped,
        },
        "skill_synonyms": {
            "rows_read": syn_read,
            "rows_imported": syn_imported,
            "rows_updated": syn_updated,
            "rows_skipped": syn_skipped,
        },
    }


def sync_roles() -> Dict[str, Any]:
    if not os.path.exists(ROLE_YAML):
        raise FileNotFoundError(f"Role mapping YAML missing: {ROLE_YAML}")

    with open(ROLE_YAML, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    ui_roles: Dict[str, Dict[str, Any]] = cfg.get("ui_roles") or {}
    rows_read = len(ui_roles)
    imported = 0
    updated = 0
    skipped = 0

    with SessionLocal() as db:
        active_qs = db.query(Question).filter(Question.is_active == 1).all()
        existing_roles: Dict[str, Role] = {r.canonical_role: r for r in db.query(Role).all()}

        for canon_role, spec in ui_roles.items():
            chip = str(spec.get("chip_label") or canon_role).strip()
            ds_roles = list(spec.get("dataset_roles") or [])
            fb_roles = list(spec.get("fallback_roles") or [])
            kws = list(spec.get("keywords") or [])
            req_both = bool(spec.get("requires_both_buckets", False))
            q_cnt = sum(1 for q in active_qs if q.role in ds_roles)

            r_obj = existing_roles.get(canon_role)
            if r_obj is None:
                db.add(
                    Role(
                        canonical_role=canon_role,
                        ui_chip_label=chip,
                        dataset_roles_json=ds_roles,
                        fallback_roles_json=fb_roles,
                        keywords_json=kws,
                        requires_both_buckets=req_both,
                        question_count=q_cnt,
                        is_active=True,
                    )
                )
                imported += 1
            else:
                changed = False
                checks = [
                    ("ui_chip_label", chip),
                    ("dataset_roles_json", ds_roles),
                    ("fallback_roles_json", fb_roles),
                    ("keywords_json", kws),
                    ("requires_both_buckets", req_both),
                    ("question_count", q_cnt),
                    ("is_active", True),
                ]
                for attr, val in checks:
                    if getattr(r_obj, attr) != val:
                        setattr(r_obj, attr, val)
                        changed = True
                if changed:
                    updated += 1
                else:
                    skipped += 1

        db.commit()

    return {
        "roles": {
            "rows_read": rows_read,
            "rows_imported": imported,
            "rows_updated": updated,
            "rows_skipped": skipped,
        }
    }


def sync_ml_models_and_runs() -> Dict[str, Any]:
    if not os.path.exists(COMP_JSON):
        raise FileNotFoundError(f"Classifier comparison JSON missing: {COMP_JSON}")

    comp_hash = _sha256_file(COMP_JSON)[:12]
    with open(COMP_JSON, "r", encoding="utf-8") as f:
        comp_data = json.load(f)

    cm_diff = json.load(open(CM_DIFF_JSON, "r", encoding="utf-8")) if os.path.exists(CM_DIFF_JSON) else {}
    cm_cat = json.load(open(CM_CAT_JSON, "r", encoding="utf-8")) if os.path.exists(CM_CAT_JSON) else {}
    scorer_json_path = os.path.join(REPO_ROOT, "ml", "evaluation", "answer_scorer_metrics.json")
    scorer_data = json.load(open(scorer_json_path, "r", encoding="utf-8")) if os.path.exists(scorer_json_path) else None
    cm_by_task = {
        "difficulty": cm_diff,
        "category": cm_cat,
        "answer_relevance_scorer": (scorer_data or {}).get("confusion_matrix") or {},
    }

    diff_sum = comp_data.get("difficulty_summary") or {}
    cat_sum = comp_data.get("category_summary") or {}
    gold_eval = comp_data.get("gold_evaluation")

    summaries = [
        ("difficulty_classifier", "difficulty", diff_sum),
        ("category_classifier", "category", cat_sum),
    ]
    if scorer_data:
        synth_counts = scorer_data.get("synthetic_row_counts") or {}
        scorer_sum = {
            "best_model": scorer_data.get("best_model"),
            "is_weak_label": True,
            "model_path": scorer_data.get("model_artifact") or "models/answer_scorer.joblib",
            "test_metrics": {
                "accuracy": scorer_data.get("test_accuracy"),
                "f1_macro": scorer_data.get("test_f1_macro"),
            },
            "baseline_metrics": {},
            "lift_vs_baseline": {},
            "n_train": synth_counts.get("train", 0),
            "n_val": synth_counts.get("val", 0),
            "n_test": synth_counts.get("test", 0),
        }
        summaries.append(("answer_scorer", "answer_relevance_scorer", scorer_sum))

    models_read = len(summaries)
    models_imported = 0
    models_updated = 0
    models_skipped = 0

    runs_list: List[Dict[str, Any]] = list(comp_data.get("comparison_table") or [])
    runs_read = len(runs_list)
    runs_imported = 0
    runs_updated = 0
    runs_skipped = 0

    with SessionLocal() as db:
        model_id_by_task: Dict[str, int] = {}
        winner_by_task: Dict[str, str] = {}

        for model_key, task_name, sm in summaries:
            best_name = str(sm.get("best_model") or "")
            winner_by_task[task_name] = best_name
            test_m = sm.get("test_metrics") or {}
            base_m = sm.get("rule_baseline_test") or {}
            lift_m = sm.get("lift_vs_rule_baseline") or {}
            warnings = sm.get("warnings") or []
            is_weak = bool(sm.get("is_weak_label", False))
            if task_name == "answer_relevance_scorer":
                disclosure = "Trained on synthetic answers (70/15/15 split by question). Metrics on the synthetic test set must not be presented as accuracy on real students."
            elif task_name == "difficulty":
                disclosure = "Weak heuristic difficulty labels (is_weak_label=True); behavioral difficulty remains rule-based."
            else:
                disclosure = "Technical vs Behavioral classifier; behavioral test support n=7 (GPL-3.0)."
            cm_payload = cm_by_task.get(task_name) or {}
            task_runs = [r for r in runs_list if r.get("task") == task_name and r.get("model") == best_name]
            tr_row = task_runs[0] if task_runs else {}
            n_tr = int(sm.get("n_train") or tr_row.get("n_train") or 0)
            n_va = int(sm.get("n_val") or tr_row.get("n_val") or 0)
            n_te = int(sm.get("n_test") or tr_row.get("n_test") or 0)
            g_eval = gold_eval if task_name == "difficulty" else None

            m_obj = db.query(MLModel).filter(MLModel.model_key == model_key).first()
            if m_obj is None:
                m_obj = MLModel(
                    model_key=model_key,
                    task_name=task_name,
                    model_name=best_name,
                    model_family="classical_sklearn",
                    vectorizer_spec=("TfidfVectorizer(train-only) + 7 Classical Features" if task_name == "answer_relevance_scorer" else "PureTfidfVectorizer(word 1-2, char_wb 3-5)"),
                    artifact_path=str(sm.get("model_path") or f"models/{model_key}.joblib"),
                    version="v1",
                    is_active=True,
                    is_weak_label=is_weak,
                    n_train=n_tr,
                    n_val=n_va,
                    n_test=n_te,
                    test_accuracy=test_m.get("accuracy"),
                    test_f1_macro=test_m.get("f1_macro"),
                    baseline_accuracy=base_m.get("accuracy"),
                    baseline_f1_macro=base_m.get("f1_macro"),
                    lift_accuracy=lift_m.get("accuracy"),
                    lift_f1_macro=lift_m.get("f1_macro"),
                    confusion_matrix_json=cm_payload,
                    gold_eval_json=g_eval,
                    disclosure_text=disclosure,
                )
                db.add(m_obj)
                db.flush()
                models_imported += 1
            else:
                changed = False
                checks = [
                    ("model_name", best_name),
                    ("artifact_path", str(sm.get("model_path") or f"models/{model_key}.joblib")),
                    ("is_weak_label", is_weak),
                    ("n_train", n_tr),
                    ("n_val", n_va),
                    ("n_test", n_te),
                    ("test_accuracy", test_m.get("accuracy")),
                    ("test_f1_macro", test_m.get("f1_macro")),
                    ("baseline_accuracy", base_m.get("accuracy")),
                    ("baseline_f1_macro", base_m.get("f1_macro")),
                    ("lift_accuracy", lift_m.get("accuracy")),
                    ("lift_f1_macro", lift_m.get("f1_macro")),
                    ("confusion_matrix_json", cm_payload),
                    ("gold_eval_json", g_eval),
                    ("disclosure_text", disclosure),
                ]
                for attr, val in checks:
                    if getattr(m_obj, attr) != val:
                        setattr(m_obj, attr, val)
                        changed = True
                if changed:
                    models_updated += 1
                else:
                    models_skipped += 1

            model_id_by_task[task_name] = m_obj.id

        for row in runs_list:
            task = str(row.get("task") or "")
            m_name = str(row.get("model") or "")
            run_key = f"{task}:{m_name}:{comp_hash}"
            is_sel = (m_name == winner_by_task.get(task))
            sm_task = diff_sum if task == "difficulty" else cat_sum

            existing_run = db.query(MLTrainingRun).filter(MLTrainingRun.run_key == run_key).first()
            if existing_run is None:
                db.add(
                    MLTrainingRun(
                        run_key=run_key,
                        ml_model_id=model_id_by_task.get(task) if is_sel else None,
                        task_name=task,
                        model_name=m_name,
                        is_selected=is_sel,
                        is_weak_label=bool(row.get("is_weak_label", False)),
                        n_train=int(row.get("n_train") or 0),
                        n_val=int(row.get("n_val") or 0),
                        n_test=int(row.get("n_test") or 0),
                        cv_5fold_f1_macro=row.get("cv_5fold_f1_macro"),
                        val_accuracy=row.get("val_accuracy"),
                        val_f1_macro=row.get("val_f1_macro"),
                        test_accuracy=float(row.get("test_accuracy") or 0.0),
                        test_precision_macro=row.get("test_precision_macro"),
                        test_recall_macro=row.get("test_recall_macro"),
                        test_f1_macro=float(row.get("test_f1_macro") or 0.0),
                        lift_acc_vs_rule=row.get("lift_acc_vs_rule"),
                        lift_f1_vs_rule=row.get("lift_f1_vs_rule"),
                        best_params_json=row.get("best_params"),
                        per_class_test_json=row.get("per_class_test"),
                        confusion_matrix_json=cm_by_task.get(task) if is_sel else None,
                        warnings_json=sm_task.get("warnings") or [],
                        gold_eval_json=gold_eval if task == "difficulty" else None,
                        fit_seconds=row.get("fit_seconds"),
                    )
                )
                runs_imported += 1
            else:
                runs_skipped += 1

        db.commit()

    return {
        "ml_models": {
            "rows_read": models_read,
            "rows_imported": models_imported,
            "rows_updated": models_updated,
            "rows_skipped": models_skipped,
        },
        "ml_training_runs": {
            "rows_read": runs_read,
            "rows_imported": runs_imported,
            "rows_updated": runs_updated,
            "rows_skipped": runs_skipped,
        },
    }


def _normalize_mix_to_pct(diff_yaml: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(diff_yaml or {})
    raw_mix = out.get("difficulty_mix") or {}
    pct_mix: Dict[str, Dict[str, Dict[str, float]]] = {}
    for exp_lvl, levels in raw_mix.items():
        pct_mix[exp_lvl] = {}
        for diff_lvl, ratios in (levels or {}).items():
            vals = {k: float(v) for k, v in (ratios or {}).items()}
            total = sum(vals.values())
            scale = 100.0 if total <= 1.5 and total > 0 else 1.0
            pct_mix[exp_lvl][diff_lvl] = {k: round(v * scale, 2) for k, v in vals.items()}
    out["difficulty_mix"] = pct_mix
    return out


def sync_system_settings(overwrite: bool = False) -> Dict[str, Any]:
    """Seeds system_settings (`difficulty_mix_config`, `scoring_weights_config`) from config/*.yaml."""
    rows_read = 0
    imported = 0
    updated = 0
    skipped = 0

    seeds: List[tuple] = []
    if os.path.exists(DIFF_MIX_YAML):
        with open(DIFF_MIX_YAML, "r", encoding="utf-8") as f:
            raw_diff = yaml.safe_load(f) or {}
        seeds.append((
            "difficulty_mix_config",
            _normalize_mix_to_pct(raw_diff),
            "Question selection difficulty mix table (0-100% summing to 100 per row), type ratios, MMR & sampling settings",
        ))
    if os.path.exists(SCORING_YAML):
        with open(SCORING_YAML, "r", encoding="utf-8") as f:
            raw_sc = yaml.safe_load(f) or {}
        seeds.append((
            "scoring_weights_config",
            raw_sc,
            "Heuristic answer evaluation weights (technical & behavioral summing to 1.0), bounds & STAR rules",
        ))

    rows_read = len(seeds)
    with SessionLocal() as db:
        for key, payload, desc in seeds:
            row = db.query(SystemSetting).filter(SystemSetting.setting_key == key).first()
            if row is None:
                db.add(SystemSetting(setting_key=key, setting_value_json=payload, description=desc))
                imported += 1
            elif overwrite:
                row.setting_value_json = payload
                row.description = desc
                updated += 1
            else:
                skipped += 1
        db.commit()

    return {
        "system_settings": {
            "rows_read": rows_read,
            "rows_imported": imported,
            "rows_updated": updated,
            "rows_skipped": skipped,
        }
    }


def run_all_sync() -> Dict[str, Any]:
    if engine.dialect.name != "mysql":
        raise RuntimeError("sync_admin_mysql requires an active MySQL connection configured in .env.")

    mig_report = run_admin_schema_migration()
    q_report = sync_questions_and_import_log()
    sk_report = sync_skills_and_synonyms()
    role_report = sync_roles()
    ml_report = sync_ml_models_and_runs()
    set_report = sync_system_settings()

    report = {
        "status": "success",
        "database": DB_NAME,
        "migration": mig_report,
        **q_report,
        **sk_report,
        **role_report,
        **ml_report,
        **set_report,
    }
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    run_all_sync()
