# Rule-Based Weak Difficulty Heuristic (`weak_difficulty`)

All difficulty labels in `ml/ml_pipeline/clean_technical_dataset.csv` and MySQL `questions` are **rule-based weak heuristic labels** tagged with `is_weak_label = True` and `difficulty_source = "weak_heuristic"`. They are **not** human-annotated difficulty ratings.

## 1. Implementation Locations
- **Primary labeling function:** `explain_weak_difficulty(question, answer, category)` and `assign_weak_difficulty(question, answer, category)` in `ml/ml_pipeline/prepare_unified_dataset.py`.
- **Keyword sets:** `HARD_KEYWORDS` and `MEDIUM_KEYWORDS` in `ml/ml_pipeline/text_utils.py`, plus `BASIC_WHAT_IS_CONCEPTS` in `ml/ml_pipeline/prepare_unified_dataset.py`.

## 2. Features & Exact Decision Thresholds (Technical Questions)
Given normalized lowercase question text `ql = clean_ml_text(question)` and raw character length `len(question)`:

1. **Hard Keyword Match → `"hard"`:**
   - If any phrase in `HARD_KEYWORDS` (e.g., `architecture`, `distributed`, `consensus`, `sharding`, `concurrency`, `lock-free`, `query optimization`, `microservices`, `kubernetes`, `backpropagation`, `overfitting`, `anomaly detection`, etc.) appears in `ql`.
2. **Medium Keyword + Length / Multi-Part → `"hard"`:**
   - If any phrase in `MEDIUM_KEYWORDS` (e.g., `difference`, `compare`, `versus`, `vs`, `tradeoff`, `design`, `implement`, `optimize`, `complexity`, `explain`, `how does`, `why use`, `caching`, `transaction`, `docker`, etc.) appears in `ql` **AND** (`len(question) >= 65` **OR** multi-part connector `{" and ", " vs ", "versus", "compare"}` is present).
3. **`"What is / What are X"` Rule:**
   - Matches `^(?:what\s+(?:is|are)\s+(?:a|an|the)?\s*)([^?.,;]+)`.
   - If concept `X` is **not** in `BASIC_WHAT_IS_CONCEPTS` (common fundamentals like `html`, `css`, `python`, `sql`, `git`, `http`, `api`, `oop`, `array`, `stack`, `queue`, `recursion`, etc.) → **`"medium"`**.
   - If `X` **is** in `BASIC_WHAT_IS_CONCEPTS` and `len(question) < 65` with no `MEDIUM_KEYWORDS` → **`"easy"`**.
4. **Medium Keyword Only → `"medium"`:**
   - If any phrase in `MEDIUM_KEYWORDS` appears in `ql`.
5. **Character Length Threshold Fallback:**
   - If `len(question) >= 44` → **`"medium"`**.
   - Otherwise (`len(question) < 44`) → **`"easy"`**.

## 3. Known Limitations & Provenance Note
- **Surface-form bias:** A short conceptual definition (e.g., *"What is a Monitor in concurrency?"*) is labeled `hard` simply because `"concurrency"` is in `HARD_KEYWORDS`, while multi-concept questions with basic keywords (e.g., *"What is SQL injection, and how can it be prevented?"*) can be labeled `easy`.
- **Stage 2 frozen snapshot:** `clean_technical_dataset.csv` preserves the exact `weak_difficulty` labels assigned during Stage 2 (`Easy: 109`, `Medium: 968`, `Hard: 691`), before the legacy `database/enrich_question_bank.py` module was archived.
- **Implication for ML evaluation:** The `Logistic Regression` difficulty classifier (`88.24%` test accuracy) measures how well the model approximates this heuristic, **not** true human-perceived question difficulty.
