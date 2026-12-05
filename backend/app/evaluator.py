"""
================================================================================
STEP 6: CLASSICAL HEURISTIC ANSWER EVALUATOR (ZERO LLMs / ZERO NEURAL MODELS)
================================================================================

Computes a deterministic 0-100 "heuristic score" driven strictly by
`config/scoring_weights.yaml`:
- TF-IDF cosine similarity (vectorizer fit on the full question bank)
- Keyword coverage (simple stemming + synonym handling)
- Length / completeness vs ideal_answer length (penalizes short & padded text)
- Behavioral STAR structure detection via keyword rules
- Anti-gaming guards: empty = 0, <5 words very low, question-copy penalty,
  repeated-word spam penalty, wrong-topic cap, rule-based contradiction check.

Clearly labeled "heuristic score" everywhere. No accuracy or confusion matrix
is claimed for this heuristic scorer; optional human-grade Spearman/Pearson
validation lives in `ml/ml_pipeline/validate_with_human_grades.py`.
"""

import os
import re
import time
import logging
from collections import Counter
from typing import List, Dict, Any, Optional, Set, Tuple
import numpy as np
import yaml

from nlp.answer_analyzer import (
    extract_key_concepts,
    compute_tfidf_similarity,
    normalize_word,
    STOP_WORDS,
)
from nlp.contradiction_detector import contradiction_detector
from ml.ml_pipeline.text_utils import (
    load_skill_synonyms,
    clean_ml_text,
    register_config_cache_invalidator,
)

logger = logging.getLogger(__name__)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCORING_WEIGHTS_YAML = os.path.join(REPO_ROOT, "config", "scoring_weights.yaml")

_WEIGHTS_CACHE: Optional[Dict[str, Any]] = None
_WEIGHTS_CACHE_TS: float = 0.0
_SYN_LOOKUP_CACHE: Optional[Dict[str, Set[str]]] = None
_ST_MODEL_CACHE: Optional[Any] = None
_ST_MODEL_NAME: Optional[str] = None


def _clear_evaluator_caches() -> None:
    global _WEIGHTS_CACHE, _WEIGHTS_CACHE_TS, _SYN_LOOKUP_CACHE
    _WEIGHTS_CACHE = None
    _WEIGHTS_CACHE_TS = 0.0
    _SYN_LOOKUP_CACHE = None


def _get_sentence_transformer(model_name: str = "all-MiniLM-L6-v2") -> Optional[Any]:
    """Loads and caches the SentenceTransformer model once per process."""
    global _ST_MODEL_CACHE, _ST_MODEL_NAME
    if _ST_MODEL_CACHE is not None and _ST_MODEL_NAME == model_name:
        return _ST_MODEL_CACHE
    try:
        from sentence_transformers import SentenceTransformer
        _ST_MODEL_CACHE = SentenceTransformer(model_name)
        _ST_MODEL_NAME = model_name
        return _ST_MODEL_CACHE
    except Exception as exc:
        logger.warning("Failed loading SentenceTransformer '%s'; falling back to TF-IDF: %s", model_name, exc)
        return None


def _is_copied_question(candidate: str, question: str) -> bool:
    cand_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (candidate or "").lower())).strip()
    q_norm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", (question or "").lower())).strip()
    if not cand_norm or not q_norm:
        return False
    if cand_norm == q_norm:
        return True
    c_tokens = [t for t in cand_norm.split() if t not in STOP_WORDS]
    q_tokens = [t for t in q_norm.split() if t not in STOP_WORDS]
    if not c_tokens or not q_tokens:
        return len(set(cand_norm.split()) & set(q_norm.split())) / max(1, len(set(cand_norm.split()) | set(q_norm.split()))) >= 0.8
    c_set, q_set = set(c_tokens), set(q_tokens)
    jaccard = len(c_set & q_set) / max(1, len(c_set | q_set))
    overlap_q = len(c_set & q_set) / max(1, len(c_set))
    return jaccard >= 0.72 or (overlap_q >= 0.85 and len(c_tokens) <= len(q_tokens) + 2)


register_config_cache_invalidator(_clear_evaluator_caches)


def load_scoring_weights(path: str = SCORING_WEIGHTS_YAML) -> Dict[str, Any]:
    global _WEIGHTS_CACHE, _WEIGHTS_CACHE_TS
    if path != SCORING_WEIGHTS_YAML:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    now = time.monotonic()
    if _WEIGHTS_CACHE is None or (now - _WEIGHTS_CACHE_TS) > 2.0:
        db_cfg = None
        try:
            from backend.app.database import SessionLocal
            from backend.app.models import SystemSetting
            with SessionLocal() as db:
                row = db.query(SystemSetting).filter(SystemSetting.setting_key == "scoring_weights_config").first()
                if row and isinstance(row.setting_value_json, dict) and row.setting_value_json.get("heuristic_scoring"):
                    db_cfg = row.setting_value_json
        except Exception:
            db_cfg = None

        if db_cfg is not None:
            _WEIGHTS_CACHE = db_cfg
        elif os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                _WEIGHTS_CACHE = yaml.safe_load(f) or {}
        else:
            _WEIGHTS_CACHE = {}
        _WEIGHTS_CACHE_TS = now
    return _WEIGHTS_CACHE


TECH_SYNONYMS: Dict[str, List[str]] = {
    "interface": ["contract", "public contract", "specification", "protocol", "api"],
    "classes": ["types", "subclass", "subclasses", "derived classes", "objects", "entities"],
    "polymorphism": ["polymorphic", "dynamic dispatch", "multiple forms", "runtime dispatch"],
    "gil": ["global interpreter lock", "interpreter lock"],
    "mutex": ["lock", "mutual exclusion", "synchronization lock"],
    "cpu-bound": ["computationally heavy", "cpu intensive", "cpu tasks"],
    "i/o-bound": ["network", "disk", "database calls", "blocking i/o"],
    "multiprocessing": ["multiple processes", "process pool", "separate processes"],
    "eager": ["immediately", "in memory all at once", "evaluates all"],
    "lazy": ["on demand", "deferred", "generator", "yield", "streaming"],
    "n+1": ["multiple queries", "loop queries", "separate queries"],
    "select_related": ["sql join", "join query"],
    "prefetch_related": ["separate query", "batch query", "prefetches"],
    "event loop": ["single-threaded loop", "call stack"],
    "b-tree": ["b+tree", "balanced tree", "sorted tree"],
    "mvcc": ["multi-version", "undo logs", "snapshots"],
    "stateless": ["statelessness", "no server session", "without session"],
    "redundancy": ["duplication", "data duplication", "duplicate data", "redundant"],
    "3nf": ["third normal form", "3rd normal form"],
}


def _get_synonym_lookup() -> Dict[str, Set[str]]:
    global _SYN_LOOKUP_CACHE
    if _SYN_LOOKUP_CACHE is not None:
        return _SYN_LOOKUP_CACHE
    lookup: Dict[str, Set[str]] = {}
    for k, syns in TECH_SYNONYMS.items():
        ks = normalize_word(k)
        s_set = {ks} | {normalize_word(x) for x in syns}
        for tok in list(s_set):
            lookup.setdefault(tok, set()).update(s_set)
    try:
        aliases = (load_skill_synonyms().get("aliases") or {})
        for raw_a, canon in aliases.items():
            sa = normalize_word(str(raw_a))
            sc = normalize_word(str(canon))
            lookup.setdefault(sa, set()).update({sa, sc})
            lookup.setdefault(sc, set()).update({sa, sc})
    except Exception:
        pass
    _SYN_LOOKUP_CACHE = lookup
    return _SYN_LOOKUP_CACHE


def analyze_star_structure(answer_text: str, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Deterministic keyword-rule STAR (Situation, Task, Action, Result) detector."""
    text = (answer_text or "").strip()
    tl = clean_ml_text(text)
    if not text:
        return {
            "star_score": 0.0,
            "detected_components": [],
            "missing_components": ["Situation", "Task", "Action", "Result"],
            "details": {},
        }

    cfg = (config or load_scoring_weights()).get("heuristic_scoring", {})
    star_kws = cfg.get("star_keywords") or {}

    comp_rules = {
        "Situation": star_kws.get("situation") or ["when", "during", "project", "team", "situation", "context", "deadline", "client"],
        "Task": star_kws.get("task") or ["responsible", "task", "goal", "needed to", "my role", "assigned", "objective", "challenge"],
        "Action": star_kws.get("action") or ["i implemented", "i built", "i coordinated", "i analyzed", "i decided", "i created", "i resolved", "took initiative", "collaborated"],
        "Result": star_kws.get("result") or ["result", "outcome", "improved", "reduced", "increased", "saved", "delivered", "learned", "percent", "%", "successfully", "on time"],
    }

    # Supplementary regexes so natural narrative past-tense & percentages also trigger cleanly
    fallback_patterns = {
        "Situation": [r"\b(previously|last year|sprint|release|incident|at my)\b"],
        "Task": [r"\b(had to|needed|ensure|tasked with|fix|solve)\b"],
        "Action": [r"\b(i\s+(?:led|wrote|designed|fixed|talked|worked|reviewed|tested|built|configured|monitored|profiled|added|introduced|optimized|refactored|migrated|deployed|debugged))\b"],
        "Result": [r"\b(\d+%|\d+\s*percent|ended up|turned out|impact|succeed|resolved)\b"],
    }

    detected: List[str] = []
    missing: List[str] = []
    details: Dict[str, bool] = {}

    for comp, phrases in comp_rules.items():
        hit = any(str(p).lower() in tl for p in phrases)
        if not hit:
            hit = any(re.search(pat, tl) for pat in fallback_patterns[comp])
        details[comp.lower()] = hit
        if hit:
            detected.append(comp)
        else:
            missing.append(comp)

    star_score = round((len(detected) / 4.0) * 100.0, 2)
    return {
        "star_score": star_score,
        "detected_components": detected,
        "missing_components": missing,
        "details": details,
    }


def compute_length_completeness(cand_words: List[str], ideal_words: List[str], cfg: Dict[str, Any]) -> Tuple[float, List[str]]:
    """
    Compares candidate answer length to ideal_answer length, penalizing very short,
    over-padded, and keyword-stuffed answers.
    """
    notes: List[str] = []
    cand_wc = len(cand_words)
    ideal_wc = max(8, len(ideal_words))
    bounds = cfg.get("length_bounds") or {}
    min_ratio = float(bounds.get("ideal_min_ratio", 0.35))
    max_ratio = float(bounds.get("ideal_max_ratio", 2.20))
    over_ratio = float(bounds.get("over_padded_ratio", 3.50))

    if cand_wc == 0:
        return 0.0, notes
    if cand_wc < 5:
        notes.append("Response under 5 words; severely incomplete.")
        return round((cand_wc / 5.0) * 20.0, 2), notes

    ratio = cand_wc / float(ideal_wc)
    if ratio < min_ratio:
        score = (ratio / min_ratio) * 60.0
        notes.append("Answer is significantly shorter than expected depth.")
    elif ratio < 0.70:
        score = 60.0 + ((ratio - min_ratio) / max(0.01, (0.70 - min_ratio))) * 40.0
    elif ratio <= max_ratio:
        score = 100.0
    elif ratio <= over_ratio:
        score = 100.0 - ((ratio - max_ratio) / max(0.01, (over_ratio - max_ratio))) * 40.0
        notes.append("Answer is noticeably longer/padded compared to concise reference explanation.")
    else:
        score = max(25.0, 60.0 - (ratio - over_ratio) * 15.0)
        notes.append("Excessive answer padding penalized.")

    # Keyword-stuffing penalty: too few connecting/functional words or low lexical uniqueness
    non_stop = [normalize_word(w) for w in cand_words if w not in STOP_WORDS and len(w) >= 2]
    if len(non_stop) >= 6:
        uniq_ratio = len(set(non_stop)) / len(non_stop)
        if uniq_ratio < 0.45:
            score *= max(0.30, uniq_ratio)
            notes.append("Low lexical diversity (repeated terms / stuffing detected).")
        # Keyword-list stuffing (high density of nouns with almost zero stopwords/verbs in long text)
        stop_fraction = 1.0 - (len(non_stop) / cand_wc)
        if cand_wc >= 10 and stop_fraction < 0.12:
            score *= 0.60
            notes.append("Appears to list isolated keywords rather than complete explanation.")

    return round(max(0.0, min(100.0, score)), 2), notes


def _detect_guards(
    question: str,
    candidate_answer: str,
    tfidf_sim: float,
    kw_cov: float,
    star_res: Optional[Dict[str, Any]],
) -> Tuple[float, Optional[float], List[str]]:
    """
    Applies strict deterministic classical anti-gaming guards:
    - < 5 words cap
    - copied-from-question penalty
    - repeated-word spam penalty
    - wrong-topic cap
    Returns (multiplier, hard_cap_or_None, guard_messages)
    """
    msgs: List[str] = []
    mult = 1.0
    cap: Optional[float] = None

    cand_tokens = re.findall(r"[a-zA-Z0-9+#.-]+", clean_ml_text(candidate_answer))
    q_tokens = re.findall(r"[a-zA-Z0-9+#.-]+", clean_ml_text(question))
    cand_wc = len(cand_tokens)

    # 1. Under ~5 words guard
    if cand_wc < 5:
        cap = 18.0 if cap is None else min(cap, 18.0)
        msgs.append("Answer under 5 words; scored very low.")

    # 2. Repeated-word spam guard
    non_stop_cand = [normalize_word(t) for t in cand_tokens if t not in STOP_WORDS and len(t) >= 2]
    if len(non_stop_cand) >= 5:
        counts = Counter(non_stop_cand)
        top_tok, top_freq = counts.most_common(1)[0]
        uniq_ratio = len(counts) / len(non_stop_cand)
        if uniq_ratio < 0.45 or (top_freq >= 4 and (top_freq / cand_wc) >= 0.30):
            mult *= max(0.20, uniq_ratio)
            cap = 22.0 if cap is None else min(cap, 22.0)
            msgs.append(f"Repeated-word spam detected ('{top_tok}' repeated {top_freq}x).")

    # 3. Question-copy guard
    q_content = {normalize_word(t) for t in q_tokens if t not in STOP_WORDS and len(t) >= 3}
    c_content_set = set(non_stop_cand)
    if c_content_set and q_content:
        copied_count = len(c_content_set & q_content)
        novel_count = len(c_content_set - q_content)
        copy_frac = copied_count / len(c_content_set)
        if copy_frac >= 0.70 and novel_count <= 2:
            mult *= 0.25
            cap = 18.0 if cap is None else min(cap, 18.0)
            msgs.append("Answer copies phrasing directly from the question text without explaining concepts.")

    # 4. Wrong-topic / off-topic guard
    if star_res is not None:
        if tfidf_sim < 8.0 and kw_cov < 10.0 and len(star_res.get("detected_components", [])) == 0:
            cap = 20.0 if cap is None else min(cap, 20.0)
            msgs.append("Response does not match expected behavioral topic or STAR structure.")
    else:
        if tfidf_sim < 8.0 and kw_cov < 10.0:
            cap = 22.0 if cap is None else min(cap, 22.0)
            msgs.append("Off-topic response with negligible overlap with expected technical concepts.")

    return mult, cap, msgs


class AnswerEvaluator:
    """Pure classical heuristic answer evaluator (`heuristic score` 0-100)."""

    def __init__(self, embedding_model: Any = None):
        _ = embedding_model  # Ignored: strict Rule-2 classical mode

    def evaluate(
        self,
        question: str,
        candidate_answer: str,
        reference_answer: str,
        evaluation_spec: Optional[Dict[str, Any]] = None,
        question_category: Optional[str] = None,
    ) -> Dict[str, Any]:
        cand = (candidate_answer or "").strip()
        ref = (reference_answer or "").strip()
        q_txt = (question or "").strip()
        spec = evaluation_spec or {}
        cfg = load_scoring_weights().get("heuristic_scoring", {})

        expected_kws = list(spec.get("required_concepts") or [])
        if not expected_kws and ref:
            expected_kws = extract_key_concepts(ref)[:8]

        # Empty answer guard -> strictly 0.0
        if not cand:
            return {
                "score": 0.0,
                "final_score": 0.0,
                "score_type": "heuristic score",
                "sub_scores": {
                    "tfidf_similarity": 0.0,
                    "keyword_coverage": 0.0,
                    "length_completeness": 0.0,
                    "star_structure": 0.0 if (question_category and "behav" in question_category.lower()) else None,
                },
                "matched_keywords": [],
                "missing_keywords": expected_kws,
                "ideal_answer": ref,
                "relevance_score": 0.0,
                "semantic_similarity": 0.0,
                "concept_coverage": 0.0,
                "completeness": 0.0,
                "correct_concepts": [],
                "missing_concepts": expected_kws,
                "incorrect_claims": [],
                "contradictions_detected": [],
                "has_contradiction": False,
                "what_was_good": [],
                "what_was_missing": ["No answer provided."],
                "strengths": [],
                "weaknesses": ["No answer provided."],
                "improvement_tips": [f"Provide a clear explanation covering: {', '.join(expected_kws[:4])}."] if expected_kws else ["Provide a complete spoken or written answer."],
                "improvement_suggestions": [f"Cover key concepts: {', '.join(expected_kws[:4])}."] if expected_kws else ["Provide a complete answer."],
                "feedback": "No answer provided (heuristic score: 0.0).",
                "explanation": "No answer provided (heuristic score: 0.0).",
                "status": "no_answer",
                "evaluation_mode": "heuristic_score",
                "star_analysis": None,
            }

        # Non-committal short phrase ("I don't know", etc.)
        cand_words = [w for w in cand.split() if w.strip()]
        idk_patterns = (r"\bi\s+don'?t\s+know\b", r"\bno\s+idea\b", r"\bnot\s+sure\b", r"\bi\s+have\s+no\s+clue\b")
        if len(cand_words) <= 8 and any(re.search(p, cand, re.IGNORECASE) for p in idk_patterns):
            return {
                "score": 0.0,
                "final_score": 0.0,
                "score_type": "heuristic score",
                "sub_scores": {
                    "tfidf_similarity": 0.0,
                    "keyword_coverage": 0.0,
                    "length_completeness": 0.0,
                    "star_structure": 0.0 if (question_category and "behav" in question_category.lower()) else None,
                },
                "matched_keywords": [],
                "missing_keywords": expected_kws,
                "ideal_answer": ref,
                "relevance_score": 0.0,
                "semantic_similarity": 0.0,
                "concept_coverage": 0.0,
                "completeness": 0.0,
                "correct_concepts": [],
                "missing_concepts": expected_kws,
                "incorrect_claims": [],
                "contradictions_detected": [],
                "has_contradiction": False,
                "what_was_good": [],
                "what_was_missing": [f"Missing expected concepts: {', '.join(expected_kws[:4])}"] if expected_kws else ["Answer indicates unfamiliarity."],
                "strengths": [],
                "weaknesses": [f"Missing concept: {k}" for k in expected_kws[:3]],
                "improvement_tips": [f"Review concepts: {', '.join(expected_kws[:4])}."] if expected_kws else ["Review core principles for this topic."],
                "improvement_suggestions": [f"Review concepts: {', '.join(expected_kws[:4])}."] if expected_kws else ["Review core principles."],
                "feedback": "Candidate indicated unfamiliarity (heuristic score: 0.0).",
                "explanation": "Candidate indicated unfamiliarity (heuristic score: 0.0).",
                "status": "honest_no_answer",
                "evaluation_mode": "heuristic_score",
                "star_analysis": None,
            }

        is_behavioral = bool(question_category and "behav" in str(question_category).lower())

        # 1. TF-IDF cosine similarity (fit on question bank corpus)
        # For behavioral prompts, compare against question + sample STAR answer so personal domain stories match prompt intent too.
        ref_target = f"{q_txt} {ref}".strip() if (is_behavioral and ref) else ref
        tfidf_sim = compute_tfidf_similarity(cand, ref_target) if ref_target else compute_tfidf_similarity(cand, q_txt)
        q_rel = compute_tfidf_similarity(cand, q_txt) if q_txt else tfidf_sim

        # 2. Keyword coverage (stemmed + synonym lookup)
        cand_raw_tokens = re.findall(r"[a-zA-Z0-9+#.-]+", cand.lower())
        cand_stems: Set[str] = {normalize_word(t) for t in cand_raw_tokens if len(t) >= 2}
        syn_lookup = _get_synonym_lookup()
        expanded_cand_stems: Set[str] = set(cand_stems)
        for st in cand_stems:
            if st in syn_lookup:
                expanded_cand_stems.update(syn_lookup[st])

        matched_keywords: List[str] = []
        missing_keywords: List[str] = []
        cand_low = cand.lower()

        for kw in expected_kws:
            kw_clean = kw.strip().lower()
            kw_parts = [normalize_word(p) for p in re.findall(r"[a-zA-Z0-9+#.-]+", kw_clean) if p not in STOP_WORDS]
            hit = False
            if kw_clean in cand_low:
                hit = True
            elif kw_parts and all(p in expanded_cand_stems for p in kw_parts):
                hit = True
            elif kw_parts and len(kw_parts) == 1 and kw_parts[0] in syn_lookup:
                if any(s in expanded_cand_stems for s in syn_lookup[kw_parts[0]]):
                    hit = True

            if hit:
                matched_keywords.append(kw)
            else:
                missing_keywords.append(kw)

        kw_coverage = round((len(matched_keywords) / len(expected_kws)) * 100.0, 2) if expected_kws else 0.0

        # 3. Length / completeness vs ideal_answer
        ideal_words = [w for w in ref.split() if w.strip()]
        len_score, len_notes = compute_length_completeness(cand_words, ideal_words, cfg)

        # 4. Behavioral STAR detection
        star_res = analyze_star_structure(cand, load_scoring_weights()) if is_behavioral else None

        # 5. Sentence Transformer semantic similarity scoring (cached singleton all-MiniLM-L6-v2)
        all_cfg = load_scoring_weights()
        st_cfg = all_cfg.get("sentence_transformer") or {}
        st_model_name = str(st_cfg.get("model_name") or "all-MiniLM-L6-v2")
        full_thr = float(st_cfg.get("full_threshold", 0.85))
        partial_thr = float(st_cfg.get("partial_threshold", 0.60))

        st_model = _get_sentence_transformer(st_model_name) if (ref or q_txt) else None
        st_cos_sim: Optional[float] = None
        st_grade = "Low"
        used_st = False

        if st_model is not None and ref:
            cand_prep = clean_ml_text(cand)
            ref_prep = clean_ml_text(ref)
            embs = st_model.encode([cand_prep, ref_prep], normalize_embeddings=True, show_progress_bar=False)
            st_cos_sim = float(max(0.0, min(1.0, float(np.dot(embs[0], embs[1])))))
            used_st = True

            if st_cos_sim >= full_thr:
                st_grade = "Full"
                raw_score = 85.0 + 15.0 * (st_cos_sim - full_thr) / max(0.01, 1.0 - full_thr)
            elif st_cos_sim >= partial_thr:
                st_grade = "Partial"
                raw_score = 50.0 + 34.0 * (st_cos_sim - partial_thr) / max(0.01, full_thr - partial_thr)
            else:
                st_grade = "Low"
                raw_score = 49.0 * max(0.0, st_cos_sim) / max(0.01, partial_thr)
        else:
            tw = cfg.get("technical_weights") or {"tfidf_similarity": 0.35, "keyword_coverage": 0.40, "length_completeness": 0.25}
            raw_score = (
                float(tw["tfidf_similarity"]) * tfidf_sim
                + float(tw["keyword_coverage"]) * kw_coverage
                + float(tw["length_completeness"]) * len_score
            )

        # 6. Edge-case guards (empty, <5 words, very long/padded, copied question, off-topic, contradiction)
        mult, cap, guard_msgs = _detect_guards(q_txt, cand, tfidf_sim, kw_coverage, star_res)
        final_score = raw_score if used_st else (raw_score * mult)
        if not used_st and cap is not None:
            final_score = min(final_score, cap)

        if used_st:
            if len(cand_words) < 5:
                final_score = min(final_score, 10.0)
                st_grade = "Low"
                guard_msgs.append("Answer too short (< 5 words; capped <= 10).")
            if _is_copied_question(cand, q_txt):
                final_score = min(final_score, 10.0)
                st_grade = "Low"
                guard_msgs.append("Copied question text (capped <= 10).")
            if st_cos_sim is not None and st_cos_sim < 0.35:
                final_score = min(final_score, 20.0)
                st_grade = "Low"
                guard_msgs.append(f"Off-topic answer (cosine {st_cos_sim:.2f} < 0.35; capped <= 20).")
            if ideal_words and len(cand_words) > max(180, int(len(ideal_words) * 3.5)):
                final_score *= 0.70
                guard_msgs.append("Excessively long/padded answer penalized.")
            if cap is not None and any("Repeated-word spam" in m for m in guard_msgs):
                final_score = min(final_score, cap)

        if (st_cos_sim is not None and st_cos_sim >= 0.98) or clean_ml_text(cand) == clean_ml_text(ref):
            contradictions = []
        else:
            contradictions = contradiction_detector.detect_contradictions(q_txt, cand, ref, spec)
        incorrect_claims = [c["explanation"] for c in contradictions]
        if contradictions:
            final_score = min(35.0, max(0.0, final_score - (20.0 * len(contradictions))))

        final_score = round(max(0.0, min(100.0, final_score)), 2)
        if final_score >= 85.0:
            st_grade = "Full"
        elif final_score >= 50.0:
            st_grade = "Partial"
        else:
            st_grade = "Low"

        # Rule-based strengths, weaknesses & templates (no generated prose)
        strengths: List[str] = []
        if matched_keywords:
            strengths.append(f"Matched expected concepts: {', '.join(matched_keywords[:4])}.")
        if tfidf_sim >= 55.0:
            strengths.append(f"Strong TF-IDF alignment with reference answer ({tfidf_sim:.1f}%).")
        if star_res and star_res["detected_components"]:
            strengths.append(f"STAR elements present: {', '.join(star_res['detected_components'])}.")
        if len_score >= 75.0 and cap is None:
            strengths.append("Appropriate explanation length and detail.")

        weaknesses: List[str] = []
        if missing_keywords:
            weaknesses.append(f"Missing expected concepts: {', '.join(missing_keywords[:4])}.")
        if star_res and star_res["missing_components"]:
            weaknesses.append(f"Missing STAR elements: {', '.join(star_res['missing_components'])}.")
        weaknesses.extend(len_notes)
        weaknesses.extend(guard_msgs)
        weaknesses.extend([f"Contradiction: {c}" for c in incorrect_claims[:2]])

        tips: List[str] = []
        if missing_keywords:
            tips.append(f"Include and explain these missing keywords: {', '.join(missing_keywords[:4])}.")
        if star_res and star_res["missing_components"]:
            tips.append(f"Structure behavioral response to include STAR {', '.join(star_res['missing_components'])}.")
        if len(cand_words) < max(8, int(len(ideal_words) * 0.4)):
            tips.append(f"Expand explanation closer to target length (~{len(ideal_words)} words).")
        if guard_msgs:
            tips.append("Explain concepts directly in your own words without copying the prompt or repeating terms.")
        if not tips:
            tips.append("Solid heuristic alignment; keep covering core mechanisms and edge cases clearly.")

        if guard_msgs:
            short_fb = f"Score: {final_score}/100 ({st_grade or 'Low'}). Guard applied: {guard_msgs[0]}"
        elif used_st and st_cos_sim is not None:
            if missing_keywords:
                short_fb = (
                    f"Sentence Transformer score: {final_score}/100 ({st_grade}, cosine={st_cos_sim:.2f}). "
                    f"Matched {len(matched_keywords)}/{len(expected_kws)} keywords; missing: {', '.join(missing_keywords[:3])}."
                )
            else:
                short_fb = (
                    f"Sentence Transformer score: {final_score}/100 ({st_grade}, cosine={st_cos_sim:.2f}). "
                    f"Strong semantic alignment and keyword coverage ({kw_coverage:.0f}%)."
                )
        elif missing_keywords:
            short_fb = (
                f"Heuristic score: {final_score}/100. Matched {len(matched_keywords)}/{len(expected_kws)} keywords; "
                f"missing: {', '.join(missing_keywords[:3])}."
            )
        else:
            short_fb = f"Heuristic score: {final_score}/100. Strong keyword coverage ({kw_coverage:.0f}%) and length alignment."

        sub_scores: Dict[str, Any] = {
            "tfidf_similarity": tfidf_sim,
            "keyword_coverage": kw_coverage,
            "length_completeness": len_score,
        }
        if used_st and st_cos_sim is not None:
            sub_scores["sentence_transformer_cosine"] = round(st_cos_sim, 4)
        if star_res is not None:
            sub_scores["star_structure"] = star_res["star_score"]

        return {
            "score": final_score,
            "final_score": final_score,
            "score_type": "sentence_transformer" if used_st else "heuristic score",
            "grade": st_grade,
            "cosine_similarity": round(st_cos_sim, 4) if st_cos_sim is not None else None,
            "trained_on": "all-MiniLM-L6-v2" if used_st else "heuristic_rules",
            "human_validation_status": "human-graded validation pending",
            "sub_scores": sub_scores,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "ideal_answer": ref,
            "relevance_score": q_rel,
            "semantic_similarity": round(st_cos_sim * 100.0, 2) if st_cos_sim is not None else tfidf_sim,
            "concept_coverage": kw_coverage,
            "completeness": len_score,
            "correct_concepts": matched_keywords,
            "missing_concepts": missing_keywords,
            "incorrect_claims": incorrect_claims,
            "contradictions_detected": contradictions,
            "has_contradiction": len(contradictions) > 0,
            "what_was_good": strengths or ["Submitted non-empty response."],
            "what_was_missing": weaknesses,
            "strengths": strengths or ["Submitted non-empty response."],
            "weaknesses": weaknesses,
            "improvement_tips": tips,
            "improvement_suggestions": tips,
            "feedback": short_fb,
            "explanation": short_fb,
            "status": "success",
            "needs_review": bool(not ref or len(ref.split()) < 4),
            "evaluation_mode": "heuristic_score",
            "star_analysis": star_res,
        }
