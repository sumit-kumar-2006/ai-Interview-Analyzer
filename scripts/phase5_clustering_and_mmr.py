"""
Phase 5: Advanced Techniques (K-Means, DBSCAN, SVD 2D Visualization & MMR Diversity Experiment).
All computations use random_state=42 on the 1,768 clean technical questions in
ml/ml_pipeline/clean_technical_dataset.csv.
Saves all metrics to reports/metrics.json and 300-DPI seaborn/matplotlib figures to reports/figures/.
"""

import json
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import Normalizer

ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = ROOT / "ml" / "ml_pipeline" / "clean_technical_dataset.csv"
FIG_DIR = ROOT / "reports" / "figures"
METRICS_JSON = ROOT / "reports" / "metrics.json"
SEED = 42


def run_mmr_experiment(X_tfidf, n_sessions: int = 200, k: int = 10, lam: float = 0.70, seed: int = SEED) -> Dict:
    rng = np.random.default_rng(seed)
    n_docs = X_tfidf.shape[0]
    sim_matrix = cosine_similarity(X_tfidf)

    rand_sims: List[float] = []
    topk_sims: List[float] = []
    mmr_sims: List[float] = []
    rand_rels: List[float] = []
    topk_rels: List[float] = []
    mmr_rels: List[float] = []

    def avg_pairwise(idxs: List[int]) -> float:
        sub = sim_matrix[np.ix_(idxs, idxs)]
        tri = sub[np.triu_indices(len(idxs), k=1)]
        return float(np.mean(tri))

    for _ in range(n_sessions):
        # Shared relevance-ranked candidate pool (simulating role/skill query)
        pool = rng.choice(n_docs, size=min(100, n_docs), replace=False).tolist()
        query_idx = int(rng.choice(n_docs))
        rel = sim_matrix[query_idx]

        # 1. Uniform random 10-question baseline from same pool
        r_idx = rng.choice(pool, size=k, replace=False).tolist()
        rand_sims.append(avg_pairwise(r_idx))
        rand_rels.append(float(np.mean([rel[i] for i in r_idx])))

        # 2. Pure Top-K relevance ranking (lambda = 1.0, no MMR diversity)
        topk_idx = sorted(pool, key=lambda i: rel[i], reverse=True)[:k]
        topk_sims.append(avg_pairwise(topk_idx))
        topk_rels.append(float(np.mean([rel[i] for i in topk_idx])))

        # 3. MMR diversity selection (lambda = 0.70) from same pool
        selected = [max(pool, key=lambda i: rel[i])]
        remaining = [i for i in pool if i != selected[0]]
        while len(selected) < k and remaining:
            best_i = max(
                remaining,
                key=lambda i: lam * rel[i] - (1.0 - lam) * max(sim_matrix[i, s] for s in selected),
            )
            selected.append(best_i)
            remaining.remove(best_i)
        mmr_sims.append(avg_pairwise(selected))
        mmr_rels.append(float(np.mean([rel[i] for i in selected])))

    r_mean, r_std = float(np.mean(rand_sims)), float(np.std(rand_sims))
    t_mean, t_std = float(np.mean(topk_sims)), float(np.std(topk_sims))
    m_mean, m_std = float(np.mean(mmr_sims)), float(np.std(mmr_sims))
    reduction_vs_topk_pct = ((t_mean - m_mean) / max(1e-9, t_mean)) * 100.0
    return {
        "n_sessions": n_sessions,
        "questions_per_session": k,
        "mmr_lambda": lam,
        "random_pairwise_sim_mean": round(r_mean, 4),
        "random_pairwise_sim_std": round(r_std, 4),
        "random_query_relevance_mean": round(float(np.mean(rand_rels)), 4),
        "topk_relevance_pairwise_sim_mean": round(t_mean, 4),
        "topk_relevance_pairwise_sim_std": round(t_std, 4),
        "topk_query_relevance_mean": round(float(np.mean(topk_rels)), 4),
        "mmr_pairwise_sim_mean": round(m_mean, 4),
        "mmr_pairwise_sim_std": round(m_std, 4),
        "mmr_query_relevance_mean": round(float(np.mean(mmr_rels)), 4),
        "redundancy_reduction_vs_topk_pct": round(float(reduction_vs_topk_pct), 2),
        "random_samples": [round(x, 4) for x in rand_sims],
        "topk_samples": [round(x, 4) for x in topk_sims],
        "mmr_samples": [round(x, 4) for x in mmr_sims],
    }


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font_scale=1.0)

    df = pd.read_csv(CLEAN_CSV)
    texts = df["question_clean"].astype(str).tolist()
    domains = df["domain_category"].astype(str).tolist()

    # 1. TF-IDF + TruncatedSVD(100) + L2 Normalization
    vec = TfidfVectorizer(ngram_range=(1, 2), max_features=8000, sublinear_tf=True, stop_words="english")
    X_tfidf = vec.fit_transform(texts)
    feat_names = np.array(vec.get_feature_names_out())

    svd100 = TruncatedSVD(n_components=100, random_state=SEED)
    X_svd100_raw = svd100.fit_transform(X_tfidf)
    svd100_var = round(float(svd100.explained_variance_ratio_.sum()), 4)
    X_svd100 = Normalizer(copy=False).fit_transform(X_svd100_raw)

    # Also test TruncatedSVD with 300 components for comparison (Part 3.7)
    svd300 = TruncatedSVD(n_components=300, random_state=SEED)
    X_svd300_raw = svd300.fit_transform(X_tfidf)
    svd300_var = round(float(svd300.explained_variance_ratio_.sum()), 4)
    X_svd300 = Normalizer(copy=False).fit_transform(X_svd300_raw)
    km300 = KMeans(n_clusters=11, random_state=SEED, n_init=10)
    lbls300 = km300.fit_predict(X_svd300)
    svd300_sil = round(float(silhouette_score(X_svd300, lbls300)), 4)
    svd300_nmi = round(float(normalized_mutual_info_score(domains, lbls300)), 4)

    # 2D SVD for visualization with exact explained variance
    svd2 = TruncatedSVD(n_components=2, random_state=SEED)
    X_svd2 = svd2.fit_transform(X_tfidf)
    ev1 = round(float(svd2.explained_variance_ratio_[0] * 100.0), 2)
    ev2 = round(float(svd2.explained_variance_ratio_[1] * 100.0), 2)

    # 2. K-Means for k=2..12
    k_vals = list(range(2, 13))
    inertias, silhouettes = [], []
    km_models = {}
    for k in k_vals:
        km = KMeans(n_clusters=k, random_state=SEED, n_init=10)
        lbls = km.fit_predict(X_svd100)
        inertias.append(round(float(km.inertia_), 2))
        sil = round(float(silhouette_score(X_svd100, lbls)), 4)
        silhouettes.append(sil)
        km_models[k] = (km, lbls, sil)

    # Choose k with highest silhouette score among k=2..12
    best_k = max(k_vals, key=lambda k: km_models[k][2])
    best_km, best_lbls, best_sil = km_models[best_k]

    # Plot Elbow & Silhouette (300 DPI)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=300)
    axes[0].plot(k_vals, inertias, "o-", color="#1D4ED8", lw=2)
    axes[0].set_title("K-Means Elbow Curve (Inertia vs k)", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel("Number of Clusters (k)", fontsize=10)
    axes[0].set_ylabel("Inertia (Within-Cluster Sum of Squares)", fontsize=10)
    axes[0].set_xticks(k_vals)

    axes[1].plot(k_vals, silhouettes, "s-", color="#059669", lw=2)
    axes[1].axvline(best_k, color="#DC2626", linestyle="--", lw=1.2, label=f"Selected k={best_k} (Sil={best_sil:.3f})")
    axes[1].set_title("K-Means Silhouette Score vs k", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel("Number of Clusters (k)", fontsize=10)
    axes[1].set_ylabel("Silhouette Score", fontsize=10)
    axes[1].set_xticks(k_vals)
    axes[1].legend(fontsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "kmeans_elbow_silhouette.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 3. DBSCAN eps x min_samples grid on L2-normalized SVD vectors
    dbscan_grid = []
    for eps in (0.5, 0.7, 0.9, 1.1):
        for ms in (3, 5, 10):
            db = DBSCAN(eps=eps, min_samples=ms, metric="euclidean")
            d_lbls = db.fit_predict(X_svd100)
            n_clusters = len(set(d_lbls) - {-1})
            n_noise = int((d_lbls == -1).sum())
            dbscan_grid.append({
                "eps": eps,
                "min_samples": ms,
                "n_clusters": n_clusters,
                "n_noise": n_noise,
                "noise_pct": round(n_noise * 100.0 / len(d_lbls), 2),
            })

    # 4. Final K-Means: Top 10 terms per cluster, sizes, cross-tab, ARI, NMI
    cluster_sizes = {f"Cluster {c}": int((best_lbls == c).sum()) for c in range(best_k)}
    top_terms = {}
    X_arr = X_tfidf.toarray()
    for c in range(best_k):
        mean_vec = X_arr[best_lbls == c].mean(axis=0)
        top_idx = np.argsort(mean_vec)[-10:][::-1]
        top_terms[f"Cluster {c}"] = [str(feat_names[i]) for i in top_idx]

    ct = pd.crosstab(pd.Series([f"Cluster {c}" for c in best_lbls], name="K-Means Cluster"),
                     pd.Series(domains, name="Domain Category"))
    ari = round(float(adjusted_rand_score(domains, best_lbls)), 4)
    nmi = round(float(normalized_mutual_info_score(domains, best_lbls)), 4)

    fig, ax = plt.subplots(figsize=(12.5, 6.2), dpi=300)
    sns.heatmap(ct, annot=True, fmt="d", cmap="YlGnBu", ax=ax, annot_kws={"size": 9.5})
    ax.set_title(f"K-Means Clusters (k={best_k}) vs Domain Category (ARI={ari:.3f}, NMI={nmi:.3f})", fontsize=12, fontweight="bold")
    ax.set_xlabel("Domain Category", fontsize=10.5)
    ax.set_ylabel("K-Means Cluster", fontsize=10.5)
    ax.tick_params(axis="x", rotation=28, labelsize=9.5)
    ax.tick_params(axis="y", labelsize=9.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "kmeans_cluster_domain_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 5. 2D Visualization colored by Cluster AND by Domain
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4), dpi=300)
    sns.scatterplot(
        x=X_svd2[:, 0], y=X_svd2[:, 1],
        hue=[f"Cluster {c}" for c in best_lbls],
        palette="tab10", s=16, alpha=0.72, ax=axes[0], legend="brief",
    )
    axes[0].set_title(f"2D TruncatedSVD Colored by K-Means Cluster (k={best_k})", fontsize=11.5, fontweight="bold")
    axes[0].set_xlabel(f"SVD Component 1 ({ev1:.2f}% var)", fontsize=10)
    axes[0].set_ylabel(f"SVD Component 2 ({ev2:.2f}% var)", fontsize=10)
    axes[0].legend(fontsize=8, ncol=2, loc="best")

    top5_dom = set(pd.Series(domains).value_counts().head(5).index)
    dom_plot = [d if d in top5_dom else "Other (5 Domains)" for d in domains]
    sns.scatterplot(
        x=X_svd2[:, 0], y=X_svd2[:, 1],
        hue=dom_plot,
        palette="Set2", s=16, alpha=0.72, ax=axes[1], legend="brief",
    )
    axes[1].set_title("2D TruncatedSVD Colored by Domain Category", fontsize=11.5, fontweight="bold")
    axes[1].set_xlabel(f"SVD Component 1 ({ev1:.2f}% var)", fontsize=10)
    axes[1].set_ylabel(f"SVD Component 2 ({ev2:.2f}% var)", fontsize=10)
    axes[1].legend(fontsize=8, loc="best")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "kmeans_2d_svd.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 6. MMR Diversity Experiment (200 sessions x 10 questions)
    mmr_res = run_mmr_experiment(X_tfidf, n_sessions=200, k=10, lam=0.70, seed=SEED)

    fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=300)
    mmr_df = pd.DataFrame({
        "Strategy": (["Random Selection"] * 200) + (["Top-K Relevance (No MMR)"] * 200) + (["MMR (lambda=0.70)"] * 200),
        "Avg Pairwise Cosine Similarity": mmr_res["random_samples"] + mmr_res["topk_samples"] + mmr_res["mmr_samples"],
    })
    sns.boxplot(
        data=mmr_df,
        x="Strategy",
        y="Avg Pairwise Cosine Similarity",
        hue="Strategy",
        palette=["#94A3B8", "#F59E0B", "#0D9488"],
        legend=False,
        ax=ax,
    )
    ax.set_title(
        f"Question Diversity Over 200 Simulated Sessions (10 Qs each)\n"
        f"MMR vs Top-K Relevance Redundancy Reduction: {mmr_res['redundancy_reduction_vs_topk_pct']:.1f}%",
        fontsize=11.5, fontweight="bold",
    )
    ax.set_xlabel("Selection Strategy", fontsize=10.5)
    ax.set_ylabel("Mean Pairwise TF-IDF Cosine Similarity (Lower = More Diverse)", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "mmr_diversity_comparison.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Save to reports/metrics.json (without raw 200-sample arrays to keep JSON concise)
    mmr_summary = {k: v for k, v in mmr_res.items() if k not in ("random_samples", "topk_samples", "mmr_samples")}
    metrics = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else {}
    metrics["phase5_advanced_pattern_discovery"] = {
        "seed": SEED,
        "tfidf_shape": [int(X_tfidf.shape[0]), int(X_tfidf.shape[1])],
        "svd_100_explained_variance": svd100_var,
        "svd_300_explained_variance": svd300_var,
        "svd_300_k11_silhouette": svd300_sil,
        "svd_300_k11_nmi": svd300_nmi,
        "svd_2d_explained_variance_pct": [ev1, ev2],
        "kmeans_k_sweep": [{"k": k, "inertia": i, "silhouette": s} for k, i, s in zip(k_vals, inertias, silhouettes)],
        "selected_k": best_k,
        "selected_k_silhouette": best_sil,
        "cluster_sizes": cluster_sizes,
        "top10_terms_per_cluster": top_terms,
        "ari_vs_domain": ari,
        "nmi_vs_domain": nmi,
        "dbscan_grid": dbscan_grid,
        "mmr_diversity_experiment": mmr_summary,
    }
    METRICS_JSON.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"SVD-100 explained variance: {svd100_var:.4f} | 2D SVD var: {ev1:.2f}%, {ev2:.2f}%")
    print(f"Selected K-Means k={best_k} (Silhouette={best_sil:.4f}) | ARI={ari:.4f} | NMI={nmi:.4f}")
    print("DBSCAN grid:", json.dumps(dbscan_grid, indent=2))
    print("MMR experiment:", json.dumps(mmr_summary, indent=2))


if __name__ == "__main__":
    main()
