# Answer Evaluator Architecture & Edge-Case Guards (`docs/evaluator.md`)

## 1. Core Semantic Scorer (`backend/app/evaluator.py`)
- **Model:** Cached singleton `SentenceTransformer("all-MiniLM-L6-v2")` (loaded once in memory, normalized 384-d embeddings).
- **Similarity:** Cosine similarity (`dot(emb_ref, emb_cand)`) clamped to `[0.0, 1.0]`.
- **Configured Thresholds (`config/scoring_weights.yaml`):**
  - `>= 0.85` → **Full** (`85.0 – 100.0`)
  - `0.60 – 0.85` → **Partial** (`50.0 – 84.0`)
  - `< 0.60` → **Low** (`0.0 – 49.0`)
  *(Note: Keeping `0.85 / 0.60` in production config avoids over-penalizing valid paraphrased student answers until real human-graded calibration is run via `scripts/validate_evaluator_real.py`.)*

## 2. Six Edge-Case Guards (Anti-Gaming Enforcement)
1. **Empty Answer:** `0` words → returns immediate score **`0.0`**, `grade="Low"`, `relevance_score=0.0`.
2. **Very Short Answer (`< 5` words):** `len(cand_words) < 5` → score capped **`<= 10.0`**, `grade="Low"`.
3. **Copied Question Text (`_is_copied_question`):** If normalized candidate tokens have `>= 0.85` Jaccard overlap with the question prompt (or identical normalized string) → score capped **`<= 10.0`**, `grade="Low"`.
4. **Off-Topic Answer:** If `all-MiniLM-L6-v2` cosine similarity `< 0.35` → score capped **`<= 20.0`**, `grade="Low"`.
5. **Excessively Long / Padded Answer:** If `len(cand_words) > max(180, int(len(ideal_words) * 3.5))` → score multiplied by **`0.70`** (30% penalty). Repeated-word spam is also caught and capped by `_detect_guards()`.
6. **Factual Contradiction (`nlp/contradiction_detector.py`):**
   - **Tier 1 (Rule-Based Domain Antonym & Negation-Flip Engine):** Checks `TECHNICAL_POLARITY_PAIRS` (e.g., `eager`/`lazy`, `mutable`/`immutable`, `sync`/`async`, `stateless`/`stateful`, `blocking`/`non-blocking`, `single-threaded`/`multi-threaded`) and `NEGATION_WORDS` + `CAPABILITY_VERBS` flips against the reference answer.
   - **Tier 2 (Lazy Neural NLI CrossEncoder):** Optionally loads `cross-encoder/nli-distilroberta-base` (`enable_neural_nli=True`, non-blocking fallback if offline).
   - **Penalty:** If any contradiction is detected, `final_score` is reduced by `20.0 * len(contradictions)` and capped **`<= 35.0`**.
