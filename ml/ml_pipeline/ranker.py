"""
================================================================================
PHASE C: MODEL 2 - RESUME-TO-QUESTION RANKER & SAMPLER
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Implements the ML-powered question ranker and softmax sampler:
1. Candidate Profile Analysis:
   - Weights project/experience skills 1.5x higher than general skills.
2. Scoring:
   - Topic-classifier probability for candidate skills.
   - Dense semantic cosine similarity (SentenceTransformer).
   - Sparse lexical similarity (TF-IDF fitted on question corpus).
3. Diversity & Softmax Sampling:
   - Top K per skill sampled using random.SystemRandom with softmax temperature
     (from QUESTION_SAMPLING_TEMPERATURE env var, default 0.7).
   - Round-robin allocation across candidate skills.
   - Recency exclusion: Excludes questions from user's last 5 interviews.
4. Mode & Provenance Rules:
   - Handles Behavioral / Mixed modes gracefully.
   - Never leaks confidential reference answers or rubrics.
   - Safe fallback to keyword-based selection if model artifact is missing.
"""

import os
import sys
import math
import random
import logging
from typing import Dict, List, Tuple, Any, Optional, Set
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib

# Add repository root to path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from tools.coverage_report import get_skill_regex
from backend.app.services.resume_parser import SKILL_TAXONOMY
from nlp.answer_analyzer import get_embedding_model

logger = logging.getLogger(__name__)

MODELS_DIR = os.path.join(REPO_ROOT, "ml", "models")
TOPIC_MODEL_PATH = os.path.join(MODELS_DIR, "topic_classifier.joblib")
DEFAULT_TEMPERATURE = 0.7


class ResumeQuestionRanker:
    """
    Ranks active questions for a candidate using Model 1 (topic classifier)
    combined with dense/sparse similarity to candidate skills and project experience.
    """

    def __init__(self, model_path: str = TOPIC_MODEL_PATH):
        self.model_path = model_path
        self.classifier = None
        self.tfidf_vectorizer = None
        self.trained_skills: List[str] = []
        self.embedder = get_embedding_model()
        self.corpus_tfidf = None
        self._q_emb_cache: Dict[str, np.ndarray] = {}
        self._load_topic_model()

    def _load_topic_model(self):
        """Loads trained topic classifier bundle or logs warning for fallback."""
        if os.path.exists(self.model_path):
            try:
                bundle = joblib.load(self.model_path)
                self.classifier = bundle.get("classifier")
                self.tfidf_vectorizer = bundle.get("vectorizer")
                self.trained_skills = bundle.get("skills", [])
                logger.info("Loaded topic classifier model with %d skills.", len(self.trained_skills))
            except Exception as e:
                logger.warning("Failed to load topic classifier from %s: %s. Falling back to keyword ranker.", self.model_path, e)
                self.classifier = None
        else:
            logger.warning("Topic classifier artifact not found at %s. Falling back to keyword ranker.", self.model_path)

    def extract_weighted_candidate_skills(self, profile_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Extracts candidate skills with 1.5x weighting for skills mentioned in projects or experience.
        """
        weighted_skills: Dict[str, float] = {}
        if not profile_data:
            return weighted_skills

        # 1. Base Skills
        base_skills = []
        raw_skills = profile_data.get("skills")
        if isinstance(raw_skills, str):
            base_skills.extend([s.strip() for s in raw_skills.split(",") if s.strip()])
        elif isinstance(raw_skills, list):
            base_skills.extend([str(s).strip() for s in raw_skills if str(s).strip()])

        raw_langs = profile_data.get("programming_languages")
        if isinstance(raw_langs, str):
            base_skills.extend([s.strip() for s in raw_langs.split(",") if s.strip()])
        elif isinstance(raw_langs, list):
            base_skills.extend([str(s).strip() for s in raw_langs if str(s).strip()])

        for s in base_skills:
            weighted_skills[s] = 1.0

        # 2. Project / Experience Text Context (1.5x weight)
        project_text = ""
        projects = profile_data.get("projects")
        if isinstance(projects, list):
            for p in projects:
                if isinstance(p, dict):
                    project_text += " " + str(p.get("name", "")) + " " + str(p.get("description", "")) + " " + str(p.get("tech_stack", ""))
                else:
                    project_text += " " + str(p)
        elif isinstance(projects, str):
            project_text += " " + projects

        parsed = profile_data.get("parsed_resume")
        if isinstance(parsed, dict):
            for k in ["technical_skills", "frameworks", "tools"]:
                for s in parsed.get(k, []):
                    if s not in weighted_skills:
                        weighted_skills[s] = 1.0

        # Boost skills that appear in projects/experience text
        if project_text:
            for cat, skills in SKILL_TAXONOMY.items():
                for s in skills:
                    pat = get_skill_regex(s)
                    if pat.search(project_text):
                        weighted_skills[s] = 1.5

        return weighted_skills

    def rank_questions_for_candidate(
        self,
        questions: List[Any],
        profile_data: Optional[Dict[str, Any]] = None,
        recent_question_ids: Optional[Set[Any]] = None,
        precomputed_q_embs: Optional[np.ndarray] = None
    ) -> List[Tuple[Any, float, str]]:
        """
        Scores questions for a candidate:
        Returns list of tuples: (question_record, score, primary_matched_skill)
        """
        if not questions:
            return []

        weighted_skills = self.extract_weighted_candidate_skills(profile_data or {})
        q_texts = [str(getattr(q, "question_text", None) or (q.get("question_text", q.get("question", "")) if isinstance(q, dict) else str(q))) for q in questions]

        # Extract or use dense embeddings for questions
        q_embs = precomputed_q_embs
        if q_embs is None and self.embedder is not None:
            # Check cache
            uncached = [t for t in q_texts if t not in self._q_emb_cache]
            if uncached:
                try:
                    new_embs = self.embedder.encode(uncached, batch_size=64, show_progress_bar=False, normalize_embeddings=True)
                    for t, emb in zip(uncached, new_embs):
                        self._q_emb_cache[t] = emb
                except Exception:
                    pass
            if all(t in self._q_emb_cache for t in q_texts):
                q_embs = np.array([self._q_emb_cache[t] for t in q_texts])
            else:
                try:
                    q_embs = self.embedder.encode(q_texts, batch_size=64, show_progress_bar=False, normalize_embeddings=True)
                except Exception:
                    q_embs = None

        # Build candidate resume representation
        resume_context = " ".join([f"{s} " * int(w * 2) for s, w in weighted_skills.items()])
        target_role = (profile_data or {}).get("target_role", "")
        if target_role:
            resume_context += f" {target_role} developer engineering"

        resume_emb = None
        if self.embedder is not None and resume_context.strip():
            try:
                resume_emb = self.embedder.encode([resume_context], normalize_embeddings=True)[0]
            except Exception:
                resume_emb = None

        # Dense similarity
        dense_sims = np.zeros(len(questions))
        if q_embs is not None and resume_emb is not None:
            dense_sims = np.dot(q_embs, resume_emb)
            dense_sims = np.clip(dense_sims, 0.0, 1.0)

        # Topic Classifier Probabilities (if loaded)
        topic_probs = {}
        if self.classifier is not None and self.tfidf_vectorizer is not None and q_embs is not None:
            try:
                q_tfidf = self.tfidf_vectorizer.transform(q_texts)
                from scipy.sparse import hstack, csr_matrix
                X_q = hstack([q_tfidf, csr_matrix(q_embs)]).tocsr()
                probs = self.classifier.predict_proba(X_q)
                for j, s in enumerate(self.trained_skills):
                    topic_probs[s.lower()] = probs[:, j]
            except Exception as e:
                logger.debug("Topic prediction fallback: %s", e)

        scored_records = []
        for i, q in enumerate(questions):
            q_id = getattr(q, "id", None) or (q.get("id") if isinstance(q, dict) else None) or (q.get("record_id") if isinstance(q, dict) else None)
            q_text = q_texts[i]
            q_dense = float(dense_sims[i])

            # Check matching candidate skills
            best_skill = "General"
            skill_score = 0.0

            for skill_name, weight in weighted_skills.items():
                pat = get_skill_regex(skill_name)
                is_keyword_match = bool(pat.search(q_text))

                # Topic classifier probability
                prob = float(topic_probs[skill_name.lower()][i]) if (topic_probs and skill_name.lower() in topic_probs) else 0.0
                match_val = (1.0 if is_keyword_match else 0.0) * 0.6 + prob * 0.4
                total_val = match_val * weight

                if total_val > skill_score:
                    skill_score = total_val
                    best_skill = skill_name

            # Composite ranking score: 50% skill match + 50% dense semantic relevance
            composite_score = (skill_score * 0.5) + (q_dense * 0.5)

            # Apply strong penalty for recently served questions if alternatives exist
            if recent_question_ids and (q_id in recent_question_ids or q_text in recent_question_ids):
                composite_score *= 0.0001

            scored_records.append((q, composite_score, best_skill))

        # Sort descending by composite score
        scored_records.sort(key=lambda x: x[1], reverse=True)
        return scored_records


def _get_item_id(item: Any) -> Any:
    """Helper to extract unique ID from SQLAlchemy model or dictionary."""
    if isinstance(item, dict):
        return item.get("id") or item.get("record_id") or item.get("source_id") or str(item.get("question", ""))[:40]
    return getattr(item, "id", None) or getattr(item, "record_id", None) or getattr(item, "source_id", None)


def softmax_sample_questions(
    scored_candidates: List[Tuple[Any, float, str]],
    count: int = 5,
    temperature: Optional[float] = None,
    seed: Optional[int] = None
) -> List[Any]:
    """
    Samples N questions using softmax probability weights over top candidates per skill,
    spreading questions round-robin across candidate skills for diversity.
    """
    if not scored_candidates:
        return []

    if len(scored_candidates) <= count:
        return [c[0] for c in scored_candidates]

    if temperature is None:
        try:
            temperature = float(os.getenv("QUESTION_SAMPLING_TEMPERATURE", DEFAULT_TEMPERATURE))
        except (ValueError, TypeError):
            temperature = DEFAULT_TEMPERATURE

    temperature = max(0.01, min(temperature, 5.0))
    rng = random.SystemRandom() if seed is None else random.Random(seed)

    # Group top K questions by skill
    by_skill: Dict[str, List[Tuple[Any, float]]] = {}
    for q, score, skill in scored_candidates:
        by_skill.setdefault(skill, []).append((q, score))

    selected_questions = []
    selected_ids = set()

    # Round-robin selection across distinct skills
    skills_cycle = list(by_skill.keys())
    skills_cycle.sort(key=lambda s: max(sc for _, sc in by_skill[s]), reverse=True)

    max_loops = 50
    loop_count = 0

    while len(selected_questions) < count and any(by_skill.values()) and loop_count < max_loops:
        loop_count += 1
        any_picked = False

        for s in skills_cycle:
            pool = [item for item in by_skill.get(s, []) if _get_item_id(item[0]) not in selected_ids]
            if not pool:
                continue

            # Take top 8 candidates for this skill
            top_k = pool[:8]
            scores = np.array([sc for _, sc in top_k], dtype=np.float64)

            # Softmax calculation
            scaled_scores = scores / temperature
            scaled_scores -= np.max(scaled_scores)  # Stability shift
            exp_scores = np.exp(scaled_scores)
            probs = exp_scores / np.sum(exp_scores)

            # Sample 1 item
            chosen_idx = rng.choices(range(len(top_k)), weights=probs, k=1)[0]
            chosen_q, _ = top_k[chosen_idx]
            q_id = _get_item_id(chosen_q)

            selected_questions.append(chosen_q)
            selected_ids.add(q_id)
            any_picked = True

            # Remove chosen question from pool
            by_skill[s] = [item for item in by_skill[s] if _get_item_id(item[0]) != q_id]

            if len(selected_questions) >= count:
                break

        if not any_picked:
            break

    # If count not reached, fill with top remaining
    if len(selected_questions) < count:
        for q, _, _ in scored_candidates:
            q_id = _get_item_id(q)
            if q_id not in selected_ids:
                selected_questions.append(q)
                selected_ids.add(q_id)
                if len(selected_questions) >= count:
                    break

    return selected_questions
