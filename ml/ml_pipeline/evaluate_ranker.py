"""
================================================================================
PHASE C: EVALUATION - RETRIEVAL ACCURACY & DIVERSITY
Part of: AI Interview Analyzer (ML Pipeline)
Workspace: D:\\AI-Interview-Analyzer
================================================================================

Evaluates Model 2 (Resume-to-Question Ranker & Softmax Sampler):
1. Retrieval Quality on Held-out Questions:
   - Queries constructed from known skills and synthetic resumes.
   - Measures Precision@5 and Recall@5 with sample size n and 95% bootstrap CI.
   - Evaluated against literal keyword matching baseline.
2. Diversity Simulation:
   - Simulates 200 interviews for the same candidate resume profile.
   - Computes:
     (a) Average distinct questions sampled across the 200 runs.
     (b) Average pairwise overlap (Jaccard similarity between interview sessions).
3. Saves metrics to ml/evaluation/ranking_metrics.json.
"""

import os
import sys
import json
import random
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Set

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from ml.ml_pipeline.ranker import ResumeQuestionRanker, softmax_sample_questions
from tools.coverage_report import get_skill_regex

DATASET_CSV = os.path.join(REPO_ROOT, "ml", "ml_pipeline", "prepared_dataset.csv")
EVAL_DIR = os.path.join(REPO_ROOT, "ml", "evaluation")
METRICS_SAVE_PATH = os.path.join(EVAL_DIR, "ranking_metrics.json")

N_SIMULATIONS = 200
BOOTSTRAP_ROUNDS = 1000
RANDOM_STATE = 42


def evaluate_retrieval_and_diversity():
    print("=" * 80)
    print("PHASE C: EVALUATING RESUME-TO-QUESTION RANKER & DIVERSITY")
    print("=" * 80)

    df = pd.read_csv(DATASET_CSV)
    test_df = df[df["split"] == "test"].copy()
    print(f"Loaded {len(test_df)} untouched test questions for retrieval benchmarking.")

    ranker = ResumeQuestionRanker()
    test_questions = test_df.to_dict(orient="records")

    # Find test questions that contain known skills
    test_eval_skills = ["Machine Learning", "Algorithms", "AWS", "Python", "Kubernetes"]
    queries = []

    for s in test_eval_skills:
        pat = get_skill_regex(s)
        matching_q_ids = {
            r["record_id"] for r in test_questions
            if pat.search(str(r["question"])) or pat.search(str(r["answer"]))
        }
        if len(matching_q_ids) >= 2:
            queries.append({
                "skill": s,
                "relevant_ids": matching_q_ids,
                "profile": {
                    "skills": [s],
                    "target_role": "Software Engineer",
                    "projects": [{"name": f"{s} Architecture", "description": f"Built high-performance systems using {s}"}]
                }
            })

    print(f"Formed {len(queries)} retrieval benchmark queries on held-out test data.")

    # Precompute question embeddings once for fast benchmarking
    q_texts = [r["question"] for r in test_questions]
    precomputed_embs = ranker.embedder.encode(q_texts, batch_size=64, show_progress_bar=False, normalize_embeddings=True) if ranker.embedder is not None else None

    # 1. Evaluate Precision@5 and Recall@5
    precisions_model = []
    recalls_model = []
    precisions_baseline = []
    recalls_baseline = []

    for q_item in queries:
        rel_ids = q_item["relevant_ids"]
        prof = q_item["profile"]
        s_name = q_item["skill"]

        # Model ranking
        scored = ranker.rank_questions_for_candidate(test_questions, prof, precomputed_q_embs=precomputed_embs)
        top5_model = [r[0]["record_id"] for r in scored[:5]]

        hits_model = len(rel_ids.intersection(top5_model))
        prec_m = hits_model / 5.0
        rec_m = hits_model / len(rel_ids) if len(rel_ids) > 0 else 0.0

        precisions_model.append(prec_m)
        recalls_model.append(rec_m)

        # Baseline: Literal keyword match on questions
        pat = get_skill_regex(s_name)
        kw_matched = [r["record_id"] for r in test_questions if pat.search(str(r["question"]))]
        top5_base = kw_matched[:5]

        hits_base = len(rel_ids.intersection(top5_base))
        prec_b = hits_base / 5.0
        rec_b = hits_base / len(rel_ids) if len(rel_ids) > 0 else 0.0

        precisions_baseline.append(prec_b)
        recalls_baseline.append(rec_b)

    # Calculate means and bootstrap 95% CIs
    rng = np.random.RandomState(RANDOM_STATE)
    n_q = len(queries)

    def calc_ci(arr):
        if len(arr) == 0:
            return (0.0, 0.0)
        boots = [np.mean(rng.choice(arr, size=len(arr), replace=True)) for _ in range(BOOTSTRAP_ROUNDS)]
        return (round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4))

    mean_p5_m = round(float(np.mean(precisions_model)), 4)
    ci_p5_m = list(calc_ci(precisions_model))
    mean_r5_m = round(float(np.mean(recalls_model)), 4)
    ci_r5_m = list(calc_ci(recalls_model))

    mean_p5_b = round(float(np.mean(precisions_baseline)), 4)
    ci_p5_b = list(calc_ci(precisions_baseline))
    mean_r5_b = round(float(np.mean(recalls_baseline)), 4)
    ci_r5_b = list(calc_ci(recalls_baseline))

    print("\n--- Retrieval Evaluation (Held-out Test Questions) ---")
    print(f"  Model Ranker Precision@5: {mean_p5_m:.4f} (95% CI: [{ci_p5_m[0]}, {ci_p5_m[1]}], n={n_q})")
    print(f"  Keyword Base Precision@5: {mean_p5_b:.4f} (95% CI: [{ci_p5_b[0]}, {ci_p5_b[1]}], n={n_q})")
    print(f"  Model Ranker Recall@5:    {mean_r5_m:.4f} (95% CI: [{ci_r5_m[0]}, {ci_r5_m[1]}], n={n_q})")
    print(f"  Keyword Base Recall@5:    {mean_r5_b:.4f} (95% CI: [{ci_r5_b[0]}, {ci_r5_b[1]}], n={n_q})")

    # 2. Diversity Simulation (200 interviews on the same candidate resume)
    print(f"\nRunning {N_SIMULATIONS} simulated interview generations for diversity benchmark...")
    synthetic_resume = {
        "skills": ["Python", "AWS", "Docker", "Kubernetes", "Machine Learning"],
        "target_role": "Senior Cloud & ML Engineer",
        "projects": [
            {"name": "Distributed ML Platform", "description": "Scaled Kubernetes clusters on AWS using Python"},
            {"name": "Feature Store Service", "description": "High throughput data pipeline with caching"}
        ]
    }

    scored_full = ranker.rank_questions_for_candidate(test_questions, synthetic_resume, precomputed_q_embs=precomputed_embs)

    simulated_interviews: List[Set[str]] = []
    all_seen_questions: Set[str] = set()

    for sim_idx in range(N_SIMULATIONS):
        deck = softmax_sample_questions(scored_full, count=5, temperature=0.7, seed=None)
        q_ids = {r["record_id"] for r in deck}
        simulated_interviews.append(q_ids)
        all_seen_questions.update(q_ids)

    # Compute pairwise Jaccard overlap between simulations
    overlaps = []
    for i in range(len(simulated_interviews)):
        for j in range(i + 1, min(i + 20, len(simulated_interviews))):
            s_i = simulated_interviews[i]
            s_j = simulated_interviews[j]
            union_len = len(s_i.union(s_j))
            inter_len = len(s_i.intersection(s_j))
            jaccard = inter_len / union_len if union_len > 0 else 0.0
            overlaps.append(jaccard)

    avg_overlap = round(float(np.mean(overlaps)), 4)
    total_distinct = len(all_seen_questions)

    print("\n--- Diversity Benchmark (200 Simulated Interviews) ---")
    print(f"  Total Distinct Questions Sampled: {total_distinct} out of {min(len(test_questions), 50)} top candidates")
    print(f"  Average Pairwise Jaccard Overlap: {avg_overlap:.4f} ({avg_overlap * 100:.1f}%)")

    metrics_payload = {
        "metadata": {
            "eval_name": "Resume-to-Question Ranker Benchmark",
            "eval_split": "Untouched Test (542 questions)",
            "n_queries": n_q,
            "simulation_runs": N_SIMULATIONS,
            "temperature": 0.7
        },
        "retrieval": {
            "model_precision_at_5": mean_p5_m,
            "model_precision_at_5_95_ci": ci_p5_m,
            "baseline_keyword_precision_at_5": mean_p5_b,
            "baseline_keyword_precision_at_5_95_ci": ci_p5_b,
            "model_recall_at_5": mean_r5_m,
            "model_recall_at_5_95_ci": ci_r5_m,
            "baseline_keyword_recall_at_5": mean_r5_b,
            "baseline_keyword_recall_at_5_95_ci": ci_r5_b
        },
        "diversity": {
            "simulated_interviews_count": N_SIMULATIONS,
            "total_distinct_questions_served": total_distinct,
            "average_pairwise_overlap": avg_overlap
        }
    }

    os.makedirs(EVAL_DIR, exist_ok=True)
    with open(METRICS_SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)
    print(f"\nSaved ranking metrics to: {METRICS_SAVE_PATH}")
    print("=" * 80)


if __name__ == "__main__":
    evaluate_retrieval_and_diversity()
