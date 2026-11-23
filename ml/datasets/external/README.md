# External Question Datasets Directory

This directory (`ml/datasets/external/`) is reserved for authorized, human-curated external interview question datasets.

## Hard Rules
1. **NO AI-Generated Questions:** Never place questions generated or paraphrased by LLMs (Gemini, ChatGPT, Claude, etc.) here. All questions must originate from verified, real-world interview preparation datasets, official documentation, or authorized question repositories.
2. **Untouched Text:** The importer preserves the exact wording of all questions and reference answers. Do not manually mutate punctuation or semantics.

## Accepted Formats

Files placed in this directory must be either **CSV** (`.csv`) or **JSON** (`.json` / `.jsonl`).

### 1. CSV Format (`.csv`)
- **Required Columns:**
  - `question`: The interview question text (non-empty string).
  - `answer`: The reference/ideal answer or evaluation baseline (non-empty string).
- **Optional Columns:**
  - `skill`: Associated primary skill (e.g. `Django`, `PostgreSQL`, `FastAPI`). If omitted, the importer automatically tags matching skills using the whole-word `SKILL_TAXONOMY` rules.
  - `difficulty`: Question difficulty tier: `Easy`, `Medium`, or `Hard`. (Defaults to `Medium` if omitted).
  - `category`: Functional category (e.g. `Programming Languages`, `Frameworks & Web Technologies`, `Databases & Caching`, `Cloud & DevOps`, `AI, ML & Data Science`, `Cybersecurity`, `Developer Tools & Practices`). If omitted, mapped from skill or defaults to `Technical`.

**Example CSV:**
```csv
question,answer,skill,difficulty,category
"What is the difference between select_related and prefetch_related in Django?","select_related performs an SQL JOIN and is suitable for single-valued relationships (ForeignKey, OneToOne). prefetch_related does a separate lookup in Python and is suitable for multi-valued relationships (ManyToMany, reverse ForeignKey).",Django,Medium,Frameworks & Web Technologies
"How does FastAPI utilize Pydantic for request validation?","FastAPI uses Pydantic models to parse incoming JSON payloads, perform strict type validation, generate automatic HTTP 422 error responses on failure, and generate OpenAPI schemas.",FastAPI,Medium,Frameworks & Web Technologies
```

### 2. JSON / JSONL Format (`.json` or `.jsonl`)
- Accepts a JSON array of objects or newline-delimited JSON objects with the same keys: `question`, `answer`, and optional `skill`, `difficulty`, `category`.

**Example JSON:**
```json
[
  {
    "question": "Explain the ACID properties in PostgreSQL.",
    "answer": "ACID stands for Atomicity, Consistency, Isolation, and Durability. Atomicity ensures all operations in a transaction succeed or all fail. Consistency ensures valid state transitions. Isolation isolates concurrent transactions using MVCC. Durability guarantees committed transactions survive system crashes via WAL.",
    "skill": "PostgreSQL",
    "difficulty": "Medium",
    "category": "Databases & Caching"
  }
]
```

## Import Process
To ingest datasets into the MySQL database:
```bash
# Dry run to inspect counts and skill distributions without modifying the database:
python database/import_external_dataset.py --dry-run

# Live import:
python database/import_external_dataset.py
```
Each imported file will be recorded with `source_dataset="external_<filename>"` and assigned `is_active=1` in the `questions` table.
Quarantined validation and test datasets (`academic_val`, `academic_test`) remain strictly inactive (`is_active=0`).
