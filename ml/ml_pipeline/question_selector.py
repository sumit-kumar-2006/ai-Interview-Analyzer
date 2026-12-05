"""
================================================================================
STEPS 3, 4 & 5: CLASSICAL ML QUESTION SELECTION ENGINE, NO-REPEAT HISTORY,
                AND ADAPTIVE DIFFICULTY ENGINE
================================================================================

Strictly Rule-Compliant:
- CLASSICAL ML ONLY: TF-IDF cosine similarity + MMR over sparse TF-IDF vectors.
  ZERO LLMs, ZERO generative AI, ZERO SentenceTransformers / neural embeddings.
- DATASET QUESTIONS ONLY: never invents, rephrases, or pads with fake questions.
- Mode (AUDIO / VIDEO) never affects question selection.
"""

import os
import sys
import math
import time
import hashlib
import random
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Set, Tuple

import joblib
import numpy as np
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from ml.ml_pipeline.text_utils import (
    clean_ml_text,
    normalize_skill,
    normalize_skills_list,
    load_role_mapping,
    _get_compiled_skill_patterns,
    register_config_cache_invalidator,
)
from ml.ml_pipeline.prepare_unified_dataset import assign_weak_difficulty
from ml.ml_pipeline.text_utils import classify_question_record

logger = logging.getLogger(__name__)

DIFF_MIX_YAML = os.path.join(REPO_ROOT, "config", "difficulty_mix.yaml")
MODELS_DIR = os.path.join(REPO_ROOT, "models")
DIFF_MODEL_PATH = os.path.join(MODELS_DIR, "difficulty_classifier.joblib")

DIFFICULTY_TIERS = ["easy", "medium", "hard"]
TIER_ORDER = {"easy": 0, "medium": 1, "hard": 2}

# Maps canonical skills to broad domain topics for Step 3 skills -> topic relaxation
SKILL_TO_TOPICS: Dict[str, List[str]] = {
    "python": ["python", "backend architecture", "software engineering", "data analysis", "machine learning"],
    "django": ["backend architecture", "sql & databases", "software engineering", "rest", "distributed systems & apis"],
    "fastapi": ["backend architecture", "distributed systems & apis", "software engineering", "rest"],
    "flask": ["backend architecture", "software engineering", "rest"],
    "php": ["backend architecture", "sql & databases", "software engineering"],
    "laravel": ["backend architecture", "sql & databases", "software engineering"],
    "c#": ["backend architecture", "software engineering", "oop"],
    "asp.net": ["backend architecture", "sql & databases", "software engineering"],
    "java": ["java", "backend architecture", "software engineering", "data structures & algorithms"],
    "spring boot": ["backend architecture", "distributed systems & apis", "java"],
    "javascript": ["javascript", "software engineering", "frontend"],
    "react": ["javascript", "software engineering"],
    "html": ["javascript", "software engineering"],
    "css": ["javascript", "software engineering"],
    "mysql": ["sql & databases", "backend architecture", "data engineering"],
    "postgresql": ["sql & databases", "backend architecture", "data engineering"],
    "oracle": ["sql & databases", "backend architecture"],
    "sql": ["sql & databases", "data analysis", "data engineering"],
    "git": ["git", "devops & cloud", "software engineering"],
    "oop": ["software engineering", "java", "c++"],
    "docker": ["kubernetes", "devops & cloud", "cloud architecture"],
    "kubernetes": ["kubernetes", "devops & cloud", "cloud architecture"],
}

_DIFF_BUNDLE = None
_CAT_BUNDLE = None
_SELECTION_CFG_CACHE: Optional[Dict[str, Any]] = None
_SELECTION_CFG_CACHE_TS: float = 0.0


def _clear_selection_cfg_cache() -> None:
    global _SELECTION_CFG_CACHE, _SELECTION_CFG_CACHE_TS
    _SELECTION_CFG_CACHE = None
    _SELECTION_CFG_CACHE_TS = 0.0


register_config_cache_invalidator(_clear_selection_cfg_cache)


def _normalize_loaded_selection_cfg(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Ensures DB percentage difficulty_mix rows (summing to 100) normalize cleanly to 0..1 ratios."""
    cfg = dict(raw or {})
    dm = cfg.get("difficulty_mix") or {}
    norm_dm: Dict[str, Dict[str, Dict[str, float]]] = {}
    for exp_k, diffs in dm.items():
        norm_dm[exp_k] = {}
        for diff_k, ratios in (diffs or {}).items():
            vals = {k: float(v) for k, v in (ratios or {}).items()}
            total = sum(vals.values())
            if total > 1.5 and total > 0:
                norm_dm[exp_k][diff_k] = {k: v / total for k, v in vals.items()}
            else:
                norm_dm[exp_k][diff_k] = vals
    cfg["difficulty_mix"] = norm_dm
    return cfg


def load_selection_config(config_path: str = DIFF_MIX_YAML) -> Dict[str, Any]:
    global _SELECTION_CFG_CACHE, _SELECTION_CFG_CACHE_TS
    if config_path != DIFF_MIX_YAML:
        with open(config_path, "r", encoding="utf-8") as f:
            return _normalize_loaded_selection_cfg(yaml.safe_load(f) or {})

    now = time.monotonic()
    if _SELECTION_CFG_CACHE is None or (now - _SELECTION_CFG_CACHE_TS) > 2.0:
        db_cfg = None
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import SystemSetting
            with SessionLocal() as db:
                row = db.query(SystemSetting).filter(SystemSetting.setting_key == "difficulty_mix_config").first()
                if row and isinstance(row.setting_value_json, dict) and row.setting_value_json.get("difficulty_mix"):
                    db_cfg = _normalize_loaded_selection_cfg(row.setting_value_json)
        except Exception:
            db_cfg = None

        if db_cfg is not None:
            _SELECTION_CFG_CACHE = db_cfg
        else:
            with open(config_path, "r", encoding="utf-8") as f:
                _SELECTION_CFG_CACHE = _normalize_loaded_selection_cfg(yaml.safe_load(f) or {})
        _SELECTION_CFG_CACHE_TS = now
    return _SELECTION_CFG_CACHE


def _get_difficulty_bundle():
    global _DIFF_BUNDLE
    if _DIFF_BUNDLE is None and os.path.exists(DIFF_MODEL_PATH):
        try:
            _DIFF_BUNDLE = joblib.load(DIFF_MODEL_PATH)
        except Exception as e:
            logger.warning("Could not load difficulty classifier: %s", e)
    return _DIFF_BUNDLE


def auto_label_question(question_text: str, reference_answer: str = "") -> Dict[str, Any]:
    """
    Auto-labels newly added technical questions:
    - Technical difficulty via classical `models/difficulty_classifier.joblib` (with rule fallback).
    - Domain category, primary skill, and role via deterministic keyword rules.
    """
    q_clean = clean_ml_text(question_text or "")
    a_clean = (reference_answer or "").strip()
    heuristic_meta = classify_question_record(question_text or "", a_clean)

    interview_type = "technical"
    difficulty = heuristic_meta["difficulty"].capitalize()
    diff_bundle = _get_difficulty_bundle()
    if diff_bundle is not None and q_clean:
        try:
            idx = int(diff_bundle["pipeline"].predict([q_clean])[0])
            difficulty = str(diff_bundle["label_encoder"].inverse_transform([idx])[0]).capitalize()
        except Exception as e:
            logger.debug("Difficulty classifier fallback: %s", e)
    domain_category = heuristic_meta["category"]
    skill = normalize_skill(heuristic_meta["skill"])
    role = heuristic_meta["role"]

    return {
        "difficulty": difficulty,
        "interview_type": interview_type,
        "category": domain_category,
        "role": role,
        "skill": skill,
        "is_weak_label": True,
    }


def normalize_experience_level(exp: Optional[str]) -> str:
    s = (exp or "mid").strip().lower()
    if "entry" in s or "fresher" in s or "junior" in s or "0" in s:
        return "entry"
    if "lead" in s or "staff" in s or "principal" in s or "8+" in s:
        return "lead"
    if "senior" in s or "sr" in s or "5" in s:
        return "senior"
    return "mid"


def normalize_difficulty(diff: Optional[str]) -> str:
    s = (diff or "medium").strip().lower()
    if s in ("beginner", "easy", "basic"):
        return "beginner"
    if s in ("hard", "advanced", "expert"):
        return "hard"
    return "medium"


def normalize_interview_type(itype: Optional[str], cfg: Optional[Dict[str, Any]] = None) -> str:
    s = (itype or "technical").strip().lower()
    cand = "technical"
    if "mixed" in s or "hybrid" in s:
        cand = "mixed"
    elif "behav" in s or "hr" in s:
        cand = "behavioral"
    if cfg is not None:
        enabled = [str(x).strip().lower() for x in (cfg.get("enabled_interview_types") or ["technical"])]
        if cand not in enabled:
            return str(cfg.get("default_interview_type") or enabled[0] or "technical").strip().lower()
    return cand


def allocate_counts_by_ratios(total: int, ratios: Dict[str, Any]) -> Dict[str, int]:
    """Largest-remainder rounding so allocated integer counts sum strictly to `total`."""
    numeric_ratios = {
        k: float(v) for k, v in ratios.items()
        if not isinstance(v, bool) and isinstance(v, (int, float))
    }
    if total <= 0:
        return {k: 0 for k in numeric_ratios}
    raw = {k: v * total for k, v in numeric_ratios.items()}
    floored = {k: int(math.floor(val)) for k, val in raw.items()}
    remainder = total - sum(floored.values())
    by_frac = sorted(numeric_ratios.keys(), key=lambda k: raw[k] - floored[k], reverse=True)
    for k in by_frac[:remainder]:
        floored[k] += 1
    return floored


def resolve_role_pool(role: Optional[str]) -> Tuple[str, List[str], List[str]]:
    """
    Maps UI role names / chip labels via MySQL roles table (seed: config/role_mapping.yaml)
    to canonical UI role name, allowed dataset role names, and fallback role names.
    """
    cfg = load_role_mapping()
    ui_roles = cfg.get("ui_roles") or {}
    raw = (role or "Software Engineer").strip()
    rl = raw.lower()

    canonical = None
    for rname, info in ui_roles.items():
        if rl == rname.lower() or rl == str(info.get("chip_label", "")).lower():
            canonical = rname
            break

    if canonical is None:
        aliases = {
            "frontend": "Frontend Developer",
            "backend": "Backend Developer",
            "full stack": "Full Stack Developer",
            "fullstack": "Full Stack Developer",
            "swe": "Software Engineer",
            "software": "Software Engineer",
            "data sci": "Data Scientist",
            "data science": "Data Scientist",
            "machine learning engineer": "Data Scientist",
            "ml engineer": "Data Scientist",
            "data analyst": "Data Scientist",
            "devops": "DevOps Engineer",
        }
        canonical = aliases.get(rl, raw)

    if canonical in ui_roles:
        entry = ui_roles[canonical]
        return (
            canonical,
            list(entry.get("dataset_roles") or [canonical]),
            list(entry.get("fallback_roles") or ["Software Engineer"]),
        )

    # Token fallback for unrecognized role labels
    return canonical, [canonical, "Software Engineer"], ["Software Engineer"]


def _extract_normalized_skills(
    skills: Optional[Any] = None,
    profile_data: Optional[Dict[str, Any]] = None,
) -> List[str]:
    raw_list: List[str] = []

    def _add(val: Any):
        if isinstance(val, str):
            raw_list.extend([x.strip() for x in val.split(",") if x.strip()])
        elif isinstance(val, list):
            raw_list.extend([str(x).strip() for x in val if str(x).strip()])

    _add(skills)
    if profile_data:
        _add(profile_data.get("skills"))
        _add(profile_data.get("programming_languages"))
        parsed = profile_data.get("parsed_resume")
        if isinstance(parsed, dict):
            for k in ("skills", "technical_skills", "frameworks", "tools"):
                _add(parsed.get(k))

    return normalize_skills_list(raw_list)


def _question_matches_skill(q: Any, canonical_skill: str, pat_map: Dict[str, Any]) -> bool:
    sk_low = canonical_skill.lower()
    q_skills = (getattr(q, "skills", None) or "").lower()
    q_skill = (getattr(q, "skill", None) or "").lower()
    if q_skills and any(normalize_skill(part).lower() == sk_low for part in q_skills.split(",")):
        return True
    if q_skill and normalize_skill(q_skill).lower() == sk_low:
        return True
    pat = pat_map.get(canonical_skill)
    text_blob = f"{q.question_text} {getattr(q, 'reference_answer', '') or ''}"
    if pat is not None:
        return bool(pat.search(text_blob))
    return sk_low in text_blob.lower()


def _mmr_select_from_pool(
    pool_indices: List[int],
    needed: int,
    relevance_scores: np.ndarray,
    q_tfidf: Any,
    questions: List[Any],
    already_selected_indices: List[int],
    selected_topics: Dict[str, int],
    lambda_mmr: float,
    rng: random.Random,
    temperature: float,
) -> List[int]:
    """
    Selects up to `needed` indices via Maximal Marginal Relevance (MMR) using sparse
    TF-IDF cosine vectors + topic repetition penalty + session-seeded softmax sampling.
    """
    chosen: List[int] = []
    remaining = list(pool_indices)

    while remaining and len(chosen) < needed:
        sel_all = already_selected_indices + chosen
        mmr_scores: List[Tuple[int, float]] = []

        if q_tfidf is not None and sel_all:
            sel_mat = q_tfidf[sel_all]
            rem_mat = q_tfidf[remaining]
            sim_block = (rem_mat @ sel_mat.T).toarray()
            max_sims = sim_block.max(axis=1)
        else:
            max_sims = np.zeros(len(remaining), dtype=np.float32)

        for pos, idx in enumerate(remaining):
            rel = float(relevance_scores[idx])
            max_sim = float(max_sims[pos])
            topic_key = (getattr(questions[idx], "skill", None) or getattr(questions[idx], "category", None) or "general").lower()
            topic_rep = selected_topics.get(topic_key, 0)
            mmr_val = (lambda_mmr * rel) - ((1.0 - lambda_mmr) * max_sim) - (0.22 * topic_rep)
            mmr_scores.append((idx, mmr_val))

        mmr_scores.sort(key=lambda x: x[1], reverse=True)
        top_k = mmr_scores[:min(6, len(mmr_scores))]
        if len(top_k) > 1 and temperature > 0:
            vals = np.array([s for _, s in top_k], dtype=np.float64)
            scaled = (vals - np.max(vals)) / max(0.05, temperature)
            weights = np.exp(scaled)
            weights = (weights / weights.sum()).tolist()
            picked = rng.choices([i for i, _ in top_k], weights=weights, k=1)[0]
        else:
            picked = top_k[0][0]

        chosen.append(picked)
        remaining.remove(picked)
        tkey = (getattr(questions[picked], "skill", None) or getattr(questions[picked], "category", None) or "general").lower()
        selected_topics[tkey] = selected_topics.get(tkey, 0) + 1

    return chosen


def _pick_from_type_buckets(
    type_pool: List[int],
    type_diff_counts: Dict[str, int],
    all_questions: List[Any],
    rel_scores: np.ndarray,
    q_tfidf: Any,
    selected_indices: List[int],
    selected_topics: Dict[str, int],
    lambda_mmr: float,
    rng: random.Random,
    temperature: float,
    is_seen_fn,
    least_recent_fn,
    forbidden_tiers: Optional[Set[str]] = None,
) -> Tuple[List[int], bool, List[Tuple[str, str, int]]]:
    """
    Selects questions across requested easy/medium/hard buckets within `type_pool`.
    Respects `forbidden_tiers` (e.g. Hard never borrows Easy) and reports any
    borrowed tier events `(requested_tier, borrowed_tier, count)` for relaxation_notice.
    """
    picked_all: List[int] = []
    exhausted_used = False
    borrowed_events: List[Tuple[str, str, int]] = []
    forb = set(forbidden_tiers or set())

    def _taken(idx: int) -> bool:
        return idx in selected_indices or idx in picked_all

    for req_diff in DIFFICULTY_TIERS:
        diff_needed = int(type_diff_counts.get(req_diff, 0))
        if diff_needed <= 0:
            continue

        # 1. Exact difficulty & unseen
        exact_unseen = [
            i for i in type_pool
            if not _taken(i)
            and (all_questions[i].difficulty or "medium").lower() == req_diff
            and not is_seen_fn(all_questions[i])
        ]
        p1 = _mmr_select_from_pool(
            exact_unseen, diff_needed, rel_scores, q_tfidf, all_questions,
            selected_indices + picked_all, selected_topics, lambda_mmr, rng, temperature,
        )
        picked_all.extend(p1)
        rem = diff_needed - len(p1)

        # 2. Adjacent difficulty & unseen within same type pool (excluding forbidden tiers)
        if rem > 0:
            adj_order = [t for t in DIFFICULTY_TIERS if t != req_diff and t not in forb]
            # Prefer nearest tier first (e.g. hard borrows medium before easy; easy borrows medium before hard)
            adj_order.sort(key=lambda t: abs(TIER_ORDER[t] - TIER_ORDER[req_diff]))
            for adj_t in adj_order:
                if rem <= 0:
                    break
                adj_unseen = [
                    i for i in type_pool
                    if not _taken(i)
                    and (all_questions[i].difficulty or "medium").lower() == adj_t
                    and not is_seen_fn(all_questions[i])
                ]
                p2 = _mmr_select_from_pool(
                    adj_unseen, rem, rel_scores, q_tfidf, all_questions,
                    selected_indices + picked_all, selected_topics, lambda_mmr, rng, temperature,
                )
                if p2:
                    borrowed_events.append((req_diff, adj_t, len(p2)))
                picked_all.extend(p2)
                rem -= len(p2)

        # 3. Pool exhausted for unseen -> least-recently-asked fallback (still respecting forbidden tiers)
        if rem > 0:
            exhausted_used = True
            seen_cand = [
                i for i in type_pool
                if not _taken(i)
                and is_seen_fn(all_questions[i])
                and (all_questions[i].difficulty or "medium").lower() not in forb
            ]
            seen_cand.sort(key=least_recent_fn)
            seen_diff = [i for i in seen_cand if (all_questions[i].difficulty or "medium").lower() == req_diff]
            seen_pool = (seen_diff + [i for i in seen_cand if i not in seen_diff])[:max(rem * 3, rem)]
            p3 = _mmr_select_from_pool(
                seen_pool, rem, rel_scores, q_tfidf, all_questions,
                selected_indices + picked_all, selected_topics, lambda_mmr, rng, 0.2,
            )
            picked_all.extend(p3)

    return picked_all, exhausted_used, borrowed_events


def select_interview_questions(
    all_active_questions: List[Any],
    role: Optional[str] = None,
    skills: Optional[Any] = None,
    profile_data: Optional[Dict[str, Any]] = None,
    experience_level: Optional[str] = "Mid Level",
    interview_type: Optional[str] = "Mixed",
    difficulty: Optional[str] = "Medium",
    count: int = 5,
    user_history_last_asked: Optional[Dict[int, datetime]] = None,
    recent_question_texts: Optional[Set[str]] = None,
    session_seed: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
    exclude_ids: Optional[Set[int]] = None,
    mode: Optional[str] = None,  # Accepted for signature parity; NEVER affects selection (Rule 4)
) -> Dict[str, Any]:
    """
    Classical ML Question Selection Engine:
    - Technical filtered by config/role_mapping.yaml -> skills (config/skill_synonyms.yaml),
      ranked via TF-IDF cosine similarity + exposure boost, with explicit relaxation
      (`skills -> topic -> role`) returning `relaxation_notice`.
    - Behavioral filtered by level + difficulty ONLY (never role or skills).
    - Mixed uses config 60/40 split and begins with an easy behavioral warm-up.
    - Respects `difficulty_mix.yaml` largest-remainder counts, MMR diversity over TF-IDF vectors,
      Easy -> Hard order, and `user_question_history` no-repeats + LRU fallback.
    """
    _ = mode  # Intentionally unused per Rule 4
    cfg = config or load_selection_config()
    count = max(1, min(int(count or 5), 100))

    canonical_role, mapped_dataset_roles, fallback_roles = resolve_role_pool(
        role or (profile_data or {}).get("target_role")
    )
    exp_key = normalize_experience_level(experience_level)
    diff_key = normalize_difficulty(difficulty)
    type_key = normalize_interview_type(interview_type, cfg)

    diff_ratios = cfg["difficulty_mix"][exp_key][diff_key]
    type_ratios = cfg["interview_type_ratios"][type_key]
    lambda_mmr = float(cfg.get("mmr", {}).get("lambda_relevance", 0.70))
    sampling_cfg = cfg.get("sampling", {})
    temperature = float(sampling_cfg.get("temperature", 0.7))
    exposure_weight = float(sampling_cfg.get("exposure_boost_weight", 0.25))

    seed_str = session_seed or hashlib.sha256(os.urandom(16)).hexdigest()
    rng = random.Random(seed_str)

    if not all_active_questions:
        logger.warning("Selection attempted with empty active dataset pool.")
        return {
            "questions": [],
            "difficulty_mix_target": allocate_counts_by_ratios(count, diff_ratios),
            "type_mix_target": allocate_counts_by_ratios(count, type_ratios),
            "matched_skills": [],
            "unmatched_skills": [],
            "relaxation_notice": "Question dataset pool is empty.",
            "exhausted_fallback_used": False,
        }

    norm_skills = _extract_normalized_skills(skills=skills, profile_data=profile_data)
    pat_map = dict(_get_compiled_skill_patterns())

    # Fit TF-IDF vectors over active question pool (classical bag-of-ngrams)
    n = len(all_active_questions)
    corpus = [
        clean_ml_text(
            f"{q.question_text} {getattr(q, 'skills', '') or ''} {getattr(q, 'skill', '') or ''} {getattr(q, 'category', '') or ''}"
        )
        for q in all_active_questions
    ]
    tfidf_vec = TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")
    q_tfidf = tfidf_vec.fit_transform(corpus)

    skills_query_text = clean_ml_text(" ".join(norm_skills)) if norm_skills else clean_ml_text(canonical_role)
    if skills_query_text:
        q_sims = cosine_similarity(q_tfidf, tfidf_vec.transform([skills_query_text])).ravel()
    else:
        q_sims = np.zeros(n, dtype=np.float32)

    history_map = user_history_last_asked or {}
    recent_texts = recent_question_texts or set()
    explicit_excl = exclude_ids or set()

    def is_hard_excluded(q_obj: Any) -> bool:
        return q_obj.id in explicit_excl

    def is_seen(q_obj: Any) -> bool:
        return (q_obj.id in history_map) or (q_obj.question_text in recent_texts)

    # Precompute relevance score per question
    rel_scores = np.zeros(n, dtype=np.float32)
    matched_skills: List[str] = []
    unmatched_skills: List[str] = []

    tech_indices_all = [
        i for i, q in enumerate(all_active_questions)
        if not is_hard_excluded(q)
        and (getattr(q, "interview_type", None) or ("behavioral" if "behavioral" in (q.category or "").lower() else "technical")).lower() == "technical"
    ]
    beh_indices_all = [
        i for i, q in enumerate(all_active_questions)
        if not is_hard_excluded(q)
        and (getattr(q, "interview_type", None) or ("behavioral" if "behavioral" in (q.category or "").lower() else "technical")).lower() == "behavioral"
    ]

    # Precompute skill coverage on active technical questions
    for sk in norm_skills:
        if any(_question_matches_skill(all_active_questions[i], sk, pat_map) for i in tech_indices_all):
            matched_skills.append(sk)
        else:
            unmatched_skills.append(sk)

    for i, q in enumerate(all_active_questions):
        is_beh = i in beh_indices_all
        tfidf_sim = float(q_sims[i]) if not is_beh else 0.0

        skill_bonus = 0.0
        if not is_beh and norm_skills:
            hits = sum(1 for sk in norm_skills if _question_matches_skill(q, sk, pat_map))
            skill_bonus = min(0.85, 0.35 * hits)

        exp_cnt = int(getattr(q, "exposure_count", 0) or 0)
        exp_boost = exposure_weight / (1.0 + max(0, exp_cnt))
        rel_scores[i] = tfidf_sim + skill_bonus + exp_boost

    def least_recent_key(idx: int) -> Tuple[float, float]:
        q_obj = all_active_questions[idx]
        dt = history_map.get(q_obj.id)
        ts = dt.timestamp() if dt is not None else 0.0
        return (ts, -float(rel_scores[idx]))

    # ------------------------------------------------------------------
    # Build Filtered Pools & Explicit Relaxation Notice (`skills -> topic -> role`)
    # ------------------------------------------------------------------
    type_counts = allocate_counts_by_ratios(count, type_ratios)
    tech_needed = int(type_counts.get("technical", 0))
    beh_needed = int(type_counts.get("behavioral", 0))
    notices: List[str] = []

    mapped_roles_lower = {r.lower() for r in mapped_dataset_roles}
    role_tech_pool = [
        i for i in tech_indices_all
        if (all_active_questions[i].role or "").strip().lower() in mapped_roles_lower
    ]

    final_tech_pool = role_tech_pool
    if tech_needed > 0:
        if norm_skills:
            per_skill_in_role = {
                sk: sum(1 for i in role_tech_pool if _question_matches_skill(all_active_questions[i], sk, pat_map))
                for sk in norm_skills
            }
            skill_union = [
                i for i in role_tech_pool
                if any(_question_matches_skill(all_active_questions[i], sk, pat_map) for sk in norm_skills)
            ]
            scarce_skills = [sk for sk, cnt in per_skill_in_role.items() if cnt < 5]

            if not scarce_skills and len(skill_union) >= tech_needed:
                final_tech_pool = skill_union
            else:
                # Step 1 Relaxation: skills -> topic
                related_topics: Set[str] = set()
                for sk in norm_skills:
                    related_topics.update(SKILL_TO_TOPICS.get(sk.lower(), [sk.lower()]))
                topic_pool = [
                    i for i in role_tech_pool
                    if (getattr(all_active_questions[i], "skill", "") or "").lower() in related_topics
                ]
                combined_topic = list(dict.fromkeys(skill_union + topic_pool))
                scarce_skills_short = (scarce_skills or norm_skills)[:3]
                scarce_label = ", ".join(scarce_skills_short)
                zero_only = [sk for sk in norm_skills if per_skill_in_role.get(sk, 0) == 0][:3]

                if len(combined_topic) >= max(5, tech_needed) and len(combined_topic) < len(role_tech_pool):
                    final_tech_pool = combined_topic
                    if zero_only:
                        notices.append(f"No {', '.join(zero_only)} questions in {canonical_role}; relaxed to related topics.")
                    else:
                        notices.append(f"Few {scarce_label} questions; relaxed to related topics.")
                elif len(role_tech_pool) >= tech_needed:
                    # Step 2 Relaxation: topic -> role
                    final_tech_pool = role_tech_pool
                    if zero_only:
                        notices.append(f"No {', '.join(zero_only)} questions found; showing {canonical_role} questions.")
                    else:
                        notices.append(f"Few {scarce_label} questions; showing {canonical_role} questions.")
                else:
                    # Step 3 Relaxation: role -> broader technical pool
                    fb_lower = {r.lower() for r in fallback_roles}
                    fb_pool = [i for i in tech_indices_all if (all_active_questions[i].role or "").lower() in fb_lower]
                    merged_fb = list(dict.fromkeys(role_tech_pool + fb_pool))
                    final_tech_pool = merged_fb if len(merged_fb) >= tech_needed else tech_indices_all
                    skill_hint = ", ".join((zero_only or norm_skills)[:3])
                    notices.append(
                        f"Few {skill_hint} questions in {canonical_role}; relaxed to broader Technical pool."
                    )
        else:
            if len(role_tech_pool) < tech_needed:
                fb_lower = {r.lower() for r in fallback_roles}
                fb_pool = [i for i in tech_indices_all if (all_active_questions[i].role or "").lower() in fb_lower]
                merged_fb = list(dict.fromkeys(role_tech_pool + fb_pool))
                final_tech_pool = merged_fb if len(merged_fb) >= tech_needed else tech_indices_all
                notices.append(f"Too few {canonical_role} questions; relaxed to broader Technical pool.")

    # Behavioral NEVER filtered by role or skills
    final_beh_pool = beh_indices_all

    # ------------------------------------------------------------------
    # Difficulty Allocation + Selection
    # ------------------------------------------------------------------
    overall_diff_target = allocate_counts_by_ratios(count, diff_ratios)
    selected_indices: List[int] = []
    selected_topics: Dict[str, int] = {}
    exhausted_fallback_used = False
    warmup_idx: Optional[int] = None

    remaining_diff = dict(overall_diff_target)
    forbidden_tiers: Set[str] = set()
    if diff_key == "hard" or overall_diff_target.get("easy", 0) == 0:
        if diff_key == "hard":
            forbidden_tiers.add("easy")
    if diff_key == "beginner" and overall_diff_target.get("hard", 0) == 0:
        forbidden_tiers.add("hard")

    # For Mixed: reserve a warm-up behavioral question FIRST (easy unless Hard difficulty forbids easy -> medium)
    if type_key == "mixed" and beh_needed > 0 and final_beh_pool:
        target_warm_tier = "medium" if "easy" in forbidden_tiers else "easy"
        warm_unseen_beh = [
            i for i in final_beh_pool
            if (all_active_questions[i].difficulty or "medium").lower() == target_warm_tier
            and not is_seen(all_active_questions[i])
        ]
        if warm_unseen_beh:
            warm_list = _mmr_select_from_pool(
                warm_unseen_beh, 1, rel_scores, q_tfidf, all_active_questions,
                selected_indices, selected_topics, lambda_mmr, rng, temperature,
            )
            warmup_idx = warm_list[0]
        else:
            unseen_beh = [
                i for i in final_beh_pool
                if not is_seen(all_active_questions[i])
                and (all_active_questions[i].difficulty or "medium").lower() not in forbidden_tiers
            ]
            if unseen_beh:
                unseen_beh.sort(key=lambda idx: TIER_ORDER.get((all_active_questions[idx].difficulty or "medium").lower(), 1))
                warmup_idx = unseen_beh[0]
            else:
                exhausted_fallback_used = True
                beh_seen = sorted(
                    [i for i in final_beh_pool if (all_active_questions[i].difficulty or "medium").lower() not in forbidden_tiers] or final_beh_pool,
                    key=least_recent_key,
                )
                warm_seen = [i for i in beh_seen if (all_active_questions[i].difficulty or "medium").lower() == target_warm_tier]
                warmup_idx = warm_seen[0] if warm_seen else beh_seen[0]

        selected_indices.append(warmup_idx)
        w_tier = (all_active_questions[warmup_idx].difficulty or target_warm_tier).lower()
        if remaining_diff.get(w_tier, 0) > 0:
            remaining_diff[w_tier] -= 1
        else:
            largest_tier = max(remaining_diff, key=lambda k: remaining_diff[k])
            if remaining_diff[largest_tier] > 0:
                remaining_diff[largest_tier] -= 1

    # Allocate remaining difficulty counts cleanly across technical and behavioral
    beh_rem_needed = max(0, beh_needed - (1 if warmup_idx is not None else 0))
    total_rem_slots = sum(remaining_diff.values())

    if total_rem_slots > 0 and (tech_needed + beh_rem_needed) > 0:
        beh_ratios = {k: remaining_diff[k] / total_rem_slots for k in DIFFICULTY_TIERS}
        beh_diff_counts = allocate_counts_by_ratios(beh_rem_needed, beh_ratios)
        tech_diff_counts = {k: max(0, remaining_diff[k] - beh_diff_counts[k]) for k in DIFFICULTY_TIERS}
    else:
        beh_diff_counts = {k: 0 for k in DIFFICULTY_TIERS}
        tech_diff_counts = {k: 0 for k in DIFFICULTY_TIERS}

    borrowed_all: List[Tuple[str, str, int]] = []
    if tech_needed > 0 and final_tech_pool:
        picked_t, ex_t, bor_t = _pick_from_type_buckets(
            final_tech_pool, tech_diff_counts, all_active_questions, rel_scores, q_tfidf,
            selected_indices, selected_topics, lambda_mmr, rng, temperature, is_seen, least_recent_key,
            forbidden_tiers=forbidden_tiers,
        )
        selected_indices.extend(picked_t)
        exhausted_fallback_used = exhausted_fallback_used or ex_t
        borrowed_all.extend(bor_t)

    if beh_rem_needed > 0 and final_beh_pool:
        picked_b, ex_b, bor_b = _pick_from_type_buckets(
            final_beh_pool, beh_diff_counts, all_active_questions, rel_scores, q_tfidf,
            selected_indices, selected_topics, lambda_mmr, rng, temperature, is_seen, least_recent_key,
            forbidden_tiers=forbidden_tiers,
        )
        selected_indices.extend(picked_b)
        exhausted_fallback_used = exhausted_fallback_used or ex_b
        borrowed_all.extend(bor_b)

    if borrowed_all and not notices:
        req_t, bor_t_tier, n_b = borrowed_all[0]
        notices.append(f"Pool short on {req_t}; borrowed {n_b} {bor_t_tier}.")

    # Strict warning & notice if available pool is genuinely smaller than requested (NEVER pad with fake questions)
    if len(selected_indices) < count:
        msg = (
            f"Requested {count} {type_key} questions, but only {len(selected_indices)} valid "
            f"dataset questions exist in pool; returning {len(selected_indices)} without padding."
        )
        logger.warning(msg)
        notices.append(msg)

    if exhausted_fallback_used:
        notices.append("Unseen question pool exhausted; least-recently-asked questions included.")

    # Ordering: Easy -> Medium -> Hard (Mixed keeps easy behavioral warm-up at index 0)
    if warmup_idx is not None:
        rest_objs = [all_active_questions[i] for i in selected_indices if i != warmup_idx]
        rest_objs.sort(key=lambda q: TIER_ORDER.get((q.difficulty or "medium").strip().lower(), 1))
        selected_objs = [all_active_questions[warmup_idx]] + rest_objs
    else:
        selected_objs = [all_active_questions[i] for i in selected_indices]
        selected_objs.sort(key=lambda q: TIER_ORDER.get((q.difficulty or "medium").strip().lower(), 1))

    relaxation_notice = " ".join(notices) if notices else None

    return {
        "questions": selected_objs,
        "difficulty_mix_target": overall_diff_target,
        "type_mix_target": type_counts,
        "matched_skills": matched_skills,
        "unmatched_skills": unmatched_skills,
        "relaxation_notice": relaxation_notice,
        "exhausted_fallback_used": exhausted_fallback_used,
        "config_used": {
            "experience_level": exp_key,
            "difficulty": diff_key,
            "interview_type": type_key,
            "role": canonical_role,
            "mapped_dataset_roles": mapped_dataset_roles,
        },
    }


def compute_adaptive_difficulty(
    recent_scores: List[float],
    current_tier: str,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Step 5: Adjusts difficulty tier mid-session from config thresholds:
    - Last 2 answers > 75 -> one tier harder
    - Last 2 answers < 40 -> one tier easier
    """
    cfg = (config or load_selection_config()).get("adaptive_difficulty", {})
    promote_thr = float(cfg.get("promote_score_threshold", 75.0))
    demote_thr = float(cfg.get("demote_score_threshold", 40.0))
    streak = int(cfg.get("consecutive_answers_required", 2))

    tier = (current_tier or "medium").strip().lower()
    if tier == "beginner":
        tier = "easy"
    if tier not in DIFFICULTY_TIERS:
        tier = "medium"

    cur_idx = DIFFICULTY_TIERS.index(tier)
    next_idx = cur_idx
    reason = "Maintained current difficulty tier."

    if len(recent_scores) >= streak:
        window = recent_scores[-streak:]
        if all(s > promote_thr for s in window):
            next_idx = min(len(DIFFICULTY_TIERS) - 1, cur_idx + 1)
            reason = (
                f"Last {streak} answers exceeded {promote_thr} ({window}); stepped up to '{DIFFICULTY_TIERS[next_idx]}'."
                if next_idx > cur_idx
                else f"Last {streak} answers exceeded {promote_thr}; already at maximum 'hard' tier."
            )
        elif all(s < demote_thr for s in window):
            next_idx = max(0, cur_idx - 1)
            reason = (
                f"Last {streak} answers scored below {demote_thr} ({window}); stepped down to '{DIFFICULTY_TIERS[next_idx]}'."
                if next_idx < cur_idx
                else f"Last {streak} answers below {demote_thr}; already at foundational 'easy' tier."
            )

    return {
        "previous_difficulty": tier,
        "recommended_difficulty": DIFFICULTY_TIERS[next_idx],
        "adjusted": next_idx != cur_idx,
        "reason": reason,
    }


def select_adaptive_next_question(
    all_active_questions: List[Any],
    recent_scores: List[float],
    current_difficulty: str,
    already_asked_ids: Optional[Set[int]] = None,
    role: Optional[str] = None,
    skills: Optional[Any] = None,
    interview_type: Optional[str] = "Technical",
    user_history_last_asked: Optional[Dict[int, datetime]] = None,
    session_seed: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Step 5: Picks the single next unseen dataset question at the adaptively recommended
    difficulty tier, preserving the same interview_type and role/skill filters and
    excluding everything in `already_asked_ids` and user history.
    """
    adaptive_info = compute_adaptive_difficulty(recent_scores, current_difficulty, config=config)
    rec_tier = adaptive_info["recommended_difficulty"]

    # Build a synthetic single-tier config override so select_interview_questions picks strictly from rec_tier first
    base_cfg = dict(config or load_selection_config())
    single_tier_mix = {t: (1.0 if t == rec_tier else 0.0) for t in DIFFICULTY_TIERS}
    custom_cfg = dict(base_cfg)
    custom_cfg["difficulty_mix"] = {
        lvl: {d: dict(single_tier_mix) for d in ("beginner", "medium", "hard")}
        for lvl in ("entry", "mid", "senior", "lead")
    }
    # For adaptive single question within Mixed, default to technical unless interview_type is behavioral
    eff_type = "behavioral" if normalize_interview_type(interview_type) == "behavioral" else "technical"

    sel = select_interview_questions(
        all_active_questions=all_active_questions,
        role=role,
        skills=skills,
        experience_level="Mid Level",
        interview_type=eff_type,
        difficulty=rec_tier,
        count=1,
        user_history_last_asked=user_history_last_asked,
        session_seed=session_seed,
        config=custom_cfg,
        exclude_ids=already_asked_ids,
    )
    next_q = sel["questions"][0] if sel["questions"] else None
    return {
        "adaptive_difficulty": adaptive_info,
        "question": next_q,
        "relaxation_notice": sel.get("relaxation_notice"),
    }
