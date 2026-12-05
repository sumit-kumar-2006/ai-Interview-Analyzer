"""
Pure Classical Text Normalization, Stemming, Keyword & Skill Utilities.
Strictly Rule-2 compliant: ZERO LLMs, ZERO neural embeddings, ZERO SentenceTransformers.
"""

import os
import re
import json
import time
from collections import Counter
from typing import Dict, List, Any, Set, Optional, Callable
import yaml

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SYNONYMS_PATH = os.path.join(REPO_ROOT, "config", "skill_synonyms.yaml")
ROLE_MAP_PATH = os.path.join(REPO_ROOT, "config", "role_mapping.yaml")

STOP_WORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "being",
    "between", "both", "but", "by", "can", "could", "describe", "did", "do",
    "does", "doing", "during", "each", "explain", "for", "from", "further",
    "give", "had", "has", "have", "having", "he", "her", "here", "hers",
    "him", "his", "how", "i", "if", "in", "into", "is", "it", "its", "just",
    "list", "me", "more", "most", "my", "no", "nor", "not", "now", "of", "on",
    "once", "only", "or", "other", "our", "out", "over", "own", "same", "she",
    "should", "so", "some", "such", "tell", "than", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "those", "through",
    "time", "to", "too", "under", "until", "up", "very", "was", "we", "were",
    "what", "when", "where", "which", "while", "who", "whom", "why", "will",
    "with", "would", "you", "your", "yours", "example", "purpose", "difference",
    "differences", "advantages", "disadvantages", "important", "used", "using",
    "use", "help", "helps", "system", "systems", "work", "situation", "project"
}

_SYNONYMS_CACHE: Optional[Dict[str, Any]] = None
_SYNONYMS_CACHE_TS: float = 0.0
_ROLE_MAP_CACHE: Optional[Dict[str, Any]] = None
_ROLE_MAP_CACHE_TS: float = 0.0
_COMPILED_PATTERNS_CACHE: Optional[List[tuple]] = None
_CACHE_TTL_SECONDS: float = 2.0
_CACHE_INVALIDATION_HOOKS: List[Callable[[], None]] = []


def register_config_cache_invalidator(fn: Callable[[], None]) -> None:
    """Allows selector/evaluator caches to clear whenever admin updates DB configs."""
    if fn not in _CACHE_INVALIDATION_HOOKS:
        _CACHE_INVALIDATION_HOOKS.append(fn)


def invalidate_runtime_config_cache() -> None:
    """Clears all cached skills, synonyms, role mappings, difficulty mixes & scoring weights."""
    global _SYNONYMS_CACHE, _SYNONYMS_CACHE_TS, _ROLE_MAP_CACHE, _ROLE_MAP_CACHE_TS, _COMPILED_PATTERNS_CACHE
    _SYNONYMS_CACHE = None
    _SYNONYMS_CACHE_TS = 0.0
    _ROLE_MAP_CACHE = None
    _ROLE_MAP_CACHE_TS = 0.0
    _COMPILED_PATTERNS_CACHE = None
    for hook in list(_CACHE_INVALIDATION_HOOKS):
        try:
            hook()
        except Exception:
            pass


def _build_pattern_for_terms(canonical: str, terms: List[str], yaml_patterns: Dict[str, str]) -> Optional[str]:
    """Builds a safe regex matching a canonical skill or any of its DB aliases."""
    clean_terms = sorted({t.strip() for t in terms if t and t.strip()}, key=lambda s: -len(s))
    if canonical in yaml_patterns:
        base_pat = str(yaml_patterns[canonical])
        # Also include any newly added custom aliases not already matched by the YAML regex
        try:
            rx_base = re.compile(base_pat, re.IGNORECASE)
            extra = [t for t in clean_terms if len(t) >= 2 and not rx_base.search(t)]
        except re.error:
            extra = []
        if not extra:
            return base_pat
        extra_alts = "|".join(rf"(?<![A-Za-z0-9_+#]){re.escape(e)}(?![A-Za-z0-9_+#])" for e in extra)
        return f"(?:{base_pat})|(?:{extra_alts})"

    if not clean_terms:
        return None
    if canonical in ("C", "R") and len(clean_terms) == 1:
        return rf"(?:\b|(?<=\s)){re.escape(canonical)}(?=\s*[,;/]|\s+(?:programming|language|\+\+|#))"
    alts = [rf"(?<![A-Za-z0-9_+#]){re.escape(t)}(?![A-Za-z0-9_+#])" for t in clean_terms]
    return "|".join(alts)


def _load_skill_synonyms_from_db(yaml_path: str) -> Optional[Dict[str, Any]]:
    try:
        from backend.app.database import SessionLocal
        from backend.app.models import Skill, SkillSynonym
        with SessionLocal() as db:
            all_skills = db.query(Skill).order_by(Skill.canonical_name.asc()).all()
            if not all_skills:
                return None
            syns = db.query(SkillSynonym).all()
    except Exception:
        return None

    yaml_pats: Dict[str, str] = {}
    if os.path.exists(yaml_path):
        try:
            with open(yaml_path, "r", encoding="utf-8") as f:
                yaml_pats = (yaml.safe_load(f) or {}).get("skill_search_patterns") or {}
        except Exception:
            yaml_pats = {}

    syns_by_sid: Dict[int, List[str]] = {}
    for ss in syns:
        syns_by_sid.setdefault(ss.skill_id, []).append(str(ss.alias).strip())

    aliases: Dict[str, str] = {}
    patterns: Dict[str, str] = {}
    skills_meta: Dict[str, Dict[str, Any]] = {}
    inactive_skills: List[str] = []

    for sk in all_skills:
        canon = str(sk.canonical_name).strip()
        if not sk.is_active:
            inactive_skills.append(canon.lower())
            continue
        sk_aliases = syns_by_sid.get(sk.id, [])
        aliases[canon.lower()] = canon
        for al in sk_aliases:
            if al:
                aliases[al.lower()] = canon
        skills_meta[canon] = {
            "id": sk.id,
            "canonical_name": canon,
            "category": sk.category or "taxonomy",
            "aliases": sorted({al for al in sk_aliases if al}),
        }
        pat = _build_pattern_for_terms(canon, [canon] + sk_aliases, yaml_pats)
        if pat:
            patterns[canon] = pat

    return {
        "aliases": aliases,
        "skill_search_patterns": patterns,
        "skills_meta": skills_meta,
        "inactive_skills": inactive_skills,
        "source": "mysql",
    }


def load_skill_synonyms(path: str = SYNONYMS_PATH) -> Dict[str, Any]:
    global _SYNONYMS_CACHE, _SYNONYMS_CACHE_TS, _COMPILED_PATTERNS_CACHE
    if path != SYNONYMS_PATH:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    now = time.monotonic()
    if _SYNONYMS_CACHE is None or (now - _SYNONYMS_CACHE_TS) > _CACHE_TTL_SECONDS:
        db_cfg = _load_skill_synonyms_from_db(path)
        if db_cfg is not None:
            _SYNONYMS_CACHE = db_cfg
        elif os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                _SYNONYMS_CACHE = yaml.safe_load(f) or {}
        else:
            _SYNONYMS_CACHE = {}
        _SYNONYMS_CACHE_TS = now
        _COMPILED_PATTERNS_CACHE = None
    return _SYNONYMS_CACHE


def _load_role_mapping_from_db() -> Optional[Dict[str, Any]]:
    try:
        from backend.app.database import SessionLocal
        from backend.app.models import Role
        with SessionLocal() as db:
            roles = db.query(Role).filter(Role.is_active == True).order_by(Role.id.asc()).all()
            if not roles:
                return None
            ui_roles: Dict[str, Dict[str, Any]] = {}
            for r in roles:
                ui_roles[r.canonical_role] = {
                    "id": r.id,
                    "chip_label": r.ui_chip_label,
                    "dataset_roles": list(r.dataset_roles_json or []),
                    "fallback_roles": list(r.fallback_roles_json or []),
                    "keywords": list(r.keywords_json or []),
                    "requires_both_buckets": bool(getattr(r, "requires_both_buckets", False)),
                }
            return {"ui_roles": ui_roles, "source": "mysql"}
    except Exception:
        return None


def load_role_mapping(path: str = ROLE_MAP_PATH) -> Dict[str, Any]:
    global _ROLE_MAP_CACHE, _ROLE_MAP_CACHE_TS
    if path != ROLE_MAP_PATH:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    now = time.monotonic()
    if _ROLE_MAP_CACHE is None or (now - _ROLE_MAP_CACHE_TS) > _CACHE_TTL_SECONDS:
        db_cfg = _load_role_mapping_from_db()
        if db_cfg is not None:
            _ROLE_MAP_CACHE = db_cfg
        elif os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                _ROLE_MAP_CACHE = yaml.safe_load(f) or {}
        else:
            _ROLE_MAP_CACHE = {}
        _ROLE_MAP_CACHE_TS = now
    return _ROLE_MAP_CACHE


def clean_whitespace(text: str) -> str:
    if not isinstance(text, str):
        return ""
    t = re.sub(r"[\r\n\t]+", " ", text)
    t = re.sub(r"\s{2,}", " ", t)
    return t.strip()


def clean_ml_text(text: str) -> str:
    """Lowercase, strip, and collapse extra whitespace for classical ML."""
    return clean_whitespace(text).lower()


def simple_stem(word: str) -> str:
    """Lightweight deterministic suffix stemmer (classical, zero external deps)."""
    w = re.sub(r"[^a-z0-9+#._-]", "", word.lower())
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith("ing") and len(w) > 5:
        return w[:-3]
    if w.endswith("ed") and len(w) > 4:
        return w[:-2]
    if w.endswith("ment") and len(w) > 6:
        return w[:-4]
    if w.endswith("tion") and len(w) > 6:
        return w[:-4] + "te"
    if w.endswith("es") and len(w) > 4 and not w.endswith(("ses", "xes", "zes")):
        return w[:-2]
    if w.endswith("s") and len(w) > 3 and not w.endswith(("ss", "us", "is", "css", "js")):
        return w[:-1]
    return w


def tokenize_stemmed(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z0-9+#.-]{2,}", clean_ml_text(text))
    return [simple_stem(t) for t in tokens if t not in STOP_WORDS and len(simple_stem(t)) >= 2]


def extract_keywords_classical(text: str, max_keywords: int = 8) -> List[str]:
    """Extracts top distinct classical content terms (preserving clean tokens)."""
    tokens = re.findall(r"[a-zA-Z0-9+#.-]{2,}", clean_ml_text(text))
    filtered = [t.strip(".,-:") for t in tokens if t.strip(".,-:") not in STOP_WORDS and len(t.strip(".,-:")) >= 2]
    counts: Counter = Counter()
    stem_to_surface: Dict[str, str] = {}
    for tok in filtered:
        st = simple_stem(tok)
        if not st or st in STOP_WORDS:
            continue
        counts[st] += 1
        if st not in stem_to_surface:
            stem_to_surface[st] = tok
    ranked = [stem_to_surface[st] for st, _ in counts.most_common(max_keywords)]
    return ranked


def normalize_skill(skill_name: str) -> str:
    if not skill_name or not isinstance(skill_name, str):
        return ""
    cfg = load_skill_synonyms()
    aliases = {str(k).strip().lower(): str(v).strip() for k, v in (cfg.get("aliases") or {}).items()}
    raw = clean_whitespace(skill_name)
    key = raw.lower()
    return aliases.get(key, raw)


def normalize_skills_list(skills: List[str]) -> List[str]:
    seen: Set[str] = set()
    out: List[str] = []
    for s in skills:
        norm = normalize_skill(str(s))
        if norm and norm.lower() not in seen:
            seen.add(norm.lower())
            out.append(norm)
    return out


def _get_compiled_skill_patterns() -> List[tuple]:
    global _COMPILED_PATTERNS_CACHE
    cfg = load_skill_synonyms()
    if _COMPILED_PATTERNS_CACHE is None:
        raw_pats = cfg.get("skill_search_patterns") or {}
        compiled = []
        for canonical_skill, pattern in raw_pats.items():
            try:
                compiled.append((canonical_skill, re.compile(pattern, re.IGNORECASE)))
            except re.error:
                continue
        _COMPILED_PATTERNS_CACHE = compiled
    return _COMPILED_PATTERNS_CACHE


def extract_skills_from_text(text: str) -> List[str]:
    """Extracts canonical normalized skills matched via whole-word patterns."""
    if not text:
        return []
    found: List[str] = []
    seen: Set[str] = set()
    for skill, regex in _get_compiled_skill_patterns():
        if regex.search(text) and skill.lower() not in seen:
            seen.add(skill.lower())
            found.append(skill)
    return found


def detect_role_from_skills(skills: List[str]) -> str:
    """Deterministic rule-based UI role detection from normalized resume skills."""
    cfg = load_role_mapping()
    ui_roles = cfg.get("ui_roles") or {}
    norm_set = {normalize_skill(s).lower() for s in skills if str(s).strip()}
    if not norm_set:
        return "Backend Developer"

    fe_kws = {normalize_skill(k).lower() for k in (ui_roles.get("Frontend Developer", {}).get("keywords") or [])}
    be_kws = {normalize_skill(k).lower() for k in (ui_roles.get("Backend Developer", {}).get("keywords") or [])}
    fe_hits = len(norm_set & fe_kws)
    be_hits = len(norm_set & be_kws)

    if fe_hits >= 2 and be_hits >= 2 and "Full Stack Developer" in ui_roles:
        return "Full Stack Developer"

    best_role = "Software Engineer"
    best_hits = 0
    for role_name, info in ui_roles.items():
        if info.get("requires_both_buckets"):
            continue
        role_kws = {normalize_skill(k).lower() for k in (info.get("keywords") or [])}
        hits = len(norm_set & role_kws)
        if hits > best_hits:
            best_hits = hits
            best_role = role_name

    return best_role if best_hits > 0 else "Software Engineer"


HARD_KEYWORDS = {
    "architecture", "architect", "distributed", "consensus", "raft", "paxos",
    "sharding", "replication", "consistent hashing", "backpressure", "deadlock",
    "race condition", "concurrency", "lock-free", "memory leak", "garbage collection",
    "indexing", "b-tree", "query optimization", "cap theorem", "eventual consistency",
    "zero downtime", "microservices", "kubernetes", "load balancing", "rate limiting",
    "backpropagation", "gradient descent", "transformer", "attention", "overfitting",
    "regularization", "anomaly detection", "zero-trust", "cryptography",
}

MEDIUM_KEYWORDS = {
    "difference", "compare", "versus", "vs", "tradeoff", "trade-off", "design",
    "implement", "optimize", "complexity", "explain", "how does", "why use",
    "async", "asynchronous", "caching", "transaction", "normalization", "join",
    "authentication", "authorization", "jwt", "oauth", "rest", "graphql", "docker",
    "ci/cd", "testing", "unit test", "closure", "prototype", "virtual dom",
}


def classify_question_record(question_text: str, answer_text: str = "") -> Dict[str, str]:
    """Rule-based metadata classifier returning difficulty, domain category, primary skill, and role."""
    combined = f"{question_text or ''} {answer_text or ''}"
    ql = clean_ml_text(question_text or "")
    if any(k in ql for k in HARD_KEYWORDS) or len(ql.split()) >= 20:
        difficulty = "hard"
    elif any(k in ql for k in MEDIUM_KEYWORDS) or len(ql.split()) >= 11:
        difficulty = "medium"
    else:
        difficulty = "easy"

    skills = extract_skills_from_text(combined)
    primary_skill = skills[0] if skills else "Software Engineering"
    role = detect_role_from_skills(skills) if skills else "Software Engineer"

    domain_category = "Software Engineering"
    low = combined.lower()
    if any(w in low for w in ("sql", "database", "index", "postgres", "mysql", "mongodb", "nosql")):
        domain_category = "Databases & SQL"
    elif any(w in low for w in ("machine learning", "neural", "model", "nlp", "pytorch", "tensorflow", "overfitting")):
        domain_category = "Machine Learning & AI"
    elif any(w in low for w in ("docker", "kubernetes", "aws", "cloud", "ci/cd", "terraform", "security")):
        domain_category = "Cloud & Cybersecurity"
    elif any(w in low for w in ("react", "javascript", "css", "html", "frontend", "dom")):
        domain_category = "Frontend & Web"
    elif any(w in low for w in ("api", "rest", "http", "microservice", "backend", "cache", "redis")):
        domain_category = "Backend & APIs"

    return {
        "difficulty": difficulty,
        "category": domain_category,
        "skill": primary_skill,
        "role": role,
    }
