# External Dataset Selection Audit

**Audit Date:** 2026-12-05  
**Selection Rule:** Keep only technical Q&A datasets with genuine technical questions and usable reference answers; reject chat-style filler, behavioral-only sets, empty-answer sets, or unavailable sources.

| # | Dataset Name & Source | Link | License | Raw Rows | Columns | Decision | Reason |
|---|---|---|---|---|---|---|---|
| 1 | `Vineeshsuiii/Software_Engineering_interview_datasets` (Hugging Face) | https://huggingface.co/datasets/Vineeshsuiii/Software_Engineering_interview_datasets | Not specified in HF card | 4,083 (`1,341` unique Qs) | `Question`, `Answer`, `Correctness`, `FollowUp Question` | **ACCEPTED** (`Correct` rows only) | Core CS & software engineering technical questions (OS, DBMS, DSA, OOP, distributed systems). Filtering `Correctness == 'Correct'` yields `1,341` unique questions with verified correct answers. |
| 2 | `shimogerald/interview-coach-dataset` (Hugging Face) | https://huggingface.co/datasets/shimogerald/interview-coach-dataset | MIT | 1,227 | `messages` (`user` + `assistant`) | **ACCEPTED** | Technical interview questions (OOP, system design, CI/CD, algorithms, cloud) paired with detailed `assistant` reference answers. |
| 3 | `juasdexter/interview_questions` (Hugging Face) | https://huggingface.co/datasets/juasdexter/interview_questions | Apache-2.0 | 602 | `qid`, `language`, `level`, `question`, `answer` | **ACCEPTED** | Clean technical Q&A pairs (`Java: 496`, `Magento: 54`, `PHP: 52`) with non-empty answers on `596` rows (`6` null-answer rows removed during cleaning). |
| 4 | `ali-alkhars/interviews` (Hugging Face) | https://huggingface.co/datasets/ali-alkhars/interviews | Not specified in HF card | 2,292 | `input`, `response` | **REJECTED** | Chat-prompt format (`"General interview question"`, `"Could we do a mock interview?"`) where `response` is only a bare question with **no reference answer** and heavy behavioral filler (`"Tell me about yourself."`). |
| 5 | `syedmharis/software-engineering-interview-questions-dataset` (Kaggle) | https://www.kaggle.com/datasets/syedmharis/software-engineering-interview-questions-dataset | Unknown (not downloaded) | N/A | N/A | **NOT USED (Unavailable)** | Not present in `data/external/`; unauthenticated Kaggle API download returned HTTP 404 (requires Kaggle API credentials). |

## Combined Accepted Pool (Before Per-Question Cleaning & Deduplication)
- `Vineeshsuiii/Software_Engineering_interview_datasets` (`Correct` unique questions): **1,341**
- `shimogerald/interview-coach-dataset`: **1,227**
- `juasdexter/interview_questions`: **602**
- **Total raw accepted rows:** **3,170** (prior to non-technical/broken/empty-answer filtering and cross-dataset TF-IDF `>= 0.85` deduplication).
