"""C2: k-means, approximate Ward and GMM for k = 2-6 under every strategy (decision D10).

The target is never read here. Clusters are numbered by size, 0 is the largest.
"""
from concurrent.futures import ProcessPoolExecutor

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import NearestCentroid
from threadpoolctl import threadpool_limits

from flourish import STRATEGIES
from flourish.plotstyle import STRATEGY_COLORS, save_fig
from track_c_clustering.code import PAGE, RESULTS
from track_c_clustering.code.representation import SEED, load_features, one_blob, permuted, represent

ALGORITHMS = {"kmeans": "k-means", "ward": "Approximate Ward", "gmm": "GMM"}
KS = range(2, 7)
SAVED_KS = (2, 3, 4)
WARD_ROWS = 8000
SILHOUETTE_ROWS = 5000
MIN_SHARE = 0.05
# +1: higher is better, -1: lower is better
METRICS = {"silhouette": 1, "davies_bouldin": -1, "calinski_harabasz": 1}
METRIC_NAMES = {"silhouette": "Silhouette\n(higher is better)", "davies_bouldin": "Davies-Bouldin\n(lower is better)",
                "calinski_harabasz": "Calinski-Harabasz\n(1000s, higher is better)"}


def fixed_rows(n, size, seed=SEED):
    """Return the same random rows for every strategy, algorithm and k."""
    return np.sort(np.random.default_rng(seed).choice(n, size=size, replace=False))


def by_size(labels):
    """Renumber the clusters from largest to smallest."""
    order = np.argsort(-np.bincount(labels), kind="stable")
    rank = np.empty(len(order), dtype=int)
    rank[order] = np.arange(len(order))
    return rank[labels]


def cluster(scores, algorithm, k, seed=SEED):
    """Return one label per row and a quality note about the fit. For Ward the seed picks the sample."""
    if algorithm == "kmeans":
        model = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(scores)
        return by_size(model.labels_), {"iterations": model.n_iter_}
    if algorithm == "gmm":
        model = GaussianMixture(k, covariance_type="full", n_init=3, random_state=seed).fit(scores)
        certainty = model.predict_proba(scores).max(axis=1)
        return by_size(model.predict(scores)), {
            "iterations": model.n_iter_, "converged": model.converged_, "sure_share": (certainty >= 0.9).mean()}
    # Up to WARD_ROWS rows, Ward uses all of them and nothing is approximated.
    rows = fixed_rows(len(scores), min(len(scores), WARD_ROWS), seed)
    sample_labels = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(scores[rows])
    labels = NearestCentroid().fit(scores[rows], sample_labels).predict(scores)
    agreement = (labels[rows] == sample_labels).mean()
    labels[rows] = sample_labels  # the sample keeps its real Ward labels
    return by_size(labels), {"centroid_agreement": agreement}


def choose_k(metrics):
    """Return the vote of the three metrics for every strategy and algorithm.

    Only solutions whose smallest cluster holds at least 5% of the children can
    get a vote. chosen_k is empty if no k gets two of the three votes.
    """
    rows = []
    for (strategy, algorithm), part in metrics.groupby(["strategy", "algorithm"], sort=False):
        smallest = part["sizes"].map(lambda text: min(map(int, text.split("/")))) / part["n"]
        allowed = part[smallest >= MIN_SHARE].set_index("k")
        votes = {name: int((sign * allowed[name]).idxmax()) for name, sign in METRICS.items()}
        counts = pd.Series(votes).value_counts()
        rows.append(dict(strategy=strategy, algorithm=algorithm,
                         excluded_k="/".join(map(str, part.loc[smallest < MIN_SHARE, "k"])),
                         **{f"vote_{name}": k for name, k in votes.items()},
                         chosen_k=counts.index[0] if counts.iloc[0] >= 2 else None))
    return pd.DataFrame(rows).astype({"chosen_k": "Int64"})


def draw(metrics, choice):
    excluded = {(row.strategy, row.algorithm, int(k)) for row in choice.itertuples()
                for k in str(row.excluded_k).split("/") if k}
    fig, axes = plt.subplots(3, 3, figsize=(PAGE, 5.4), sharex=True, sharey="row", layout="constrained")
    for row, (metric, title) in zip(axes, METRIC_NAMES.items()):
        scale = 1000 if metric == "calinski_harabasz" else 1
        for ax, (algorithm, name) in zip(row, ALGORITHMS.items()):
            for strategy, marker in zip(STRATEGIES, "osD^"):
                part = metrics[metrics["strategy"].eq(strategy) & metrics["algorithm"].eq(algorithm)]
                color = STRATEGY_COLORS[strategy]
                ax.plot(part["k"], part[metric] / scale, color=color, marker=marker, markersize=4, linewidth=1.2,
                        label=strategy)
                out = part[[(strategy, algorithm, k) in excluded for k in part["k"]]]
                ax.plot(out["k"], out[metric] / scale, color=color, marker=marker, markersize=4, linewidth=0,
                        markerfacecolor="white")
            ax.grid(axis="y")
            ax.set_xticks(KS)
            ax.tick_params(labelsize=8)
            if metric == "silhouette":
                ax.set_title(name, loc="left", fontsize=9)
            if metric == "calinski_harabasz":
                ax.set_xlabel("Clusters (k)", fontsize=8)
        row[0].set_ylabel(title, fontsize=8)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    handles.append(plt.Line2D([], [], color="#444444", marker="o", markersize=4, linewidth=0, markerfacecolor="white"))
    fig.legend(handles, [*labels, "not eligible (small cluster)"], loc="outside upper center", ncols=5, fontsize=8,
               columnspacing=1, handletextpad=0.4)
    save_fig(fig, "c", "fig08_cluster_metrics")
    plt.close(fig)


def run_strategy(strategy):
    """Return the metrics, fit notes, saved labels and one-group reference of one strategy."""
    with threadpool_limits(limits=2):
        X, _ = load_features()
        scores, _, _ = represent(X, strategy)
        sample = fixed_rows(len(X), SILHOUETTE_ROWS)
        rows, fits, saved = [], [], {}
        for algorithm in ALGORITHMS:
            for k in KS:
                labels, note = cluster(scores, algorithm, k)
                sizes = np.bincount(labels, minlength=k)
                if sizes.sum() != len(X) or (sizes == 0).any():
                    raise ValueError(f"{strategy} {algorithm} k={k}: sizes {sizes}")
                key = dict(strategy=strategy, algorithm=algorithm, k=k)
                rows.append(key | dict(sizes="/".join(map(str, sizes)),
                                       silhouette=silhouette_score(scores[sample], labels[sample]),
                                       davies_bouldin=davies_bouldin_score(scores, labels),
                                       calinski_harabasz=calinski_harabasz_score(scores, labels)))
                fits.append(key | note)
                if k in SAVED_KS:
                    saved[f"{strategy}_{algorithm}_k{k}"] = labels
        # What k-means with k = 2 scores without groups: one Gaussian group, and shuffled components.
        reference = dict(strategy=strategy)
        for name, points in (("one_blob", one_blob(scores)), ("permuted", permuted(scores))):
            labels, _ = cluster(points, "kmeans", 2)
            reference |= {f"silhouette_{name}": silhouette_score(points[sample], labels[sample]),
                          f"davies_bouldin_{name}": davies_bouldin_score(points, labels),
                          f"calinski_harabasz_{name}": calinski_harabasz_score(points, labels)}
    return rows, fits, saved, reference


def main():
    _, child_id = load_features()
    with ProcessPoolExecutor(max_workers=len(STRATEGIES)) as pool:
        parts = list(pool.map(run_strategy, STRATEGIES))
    rows = [row for part in parts for row in part[0]]
    fits = [fit for part in parts for fit in part[1]]
    saved = {"child_id": child_id} | {name: labels for part in parts for name, labels in part[2].items()}
    reference = pd.DataFrame([part[3] for part in parts])
    reference.to_csv(RESULTS / "cluster_one_blob.csv", index=False)
    metrics = pd.DataFrame(rows)
    metrics.to_csv(RESULTS / "cluster_metrics.csv", index=False)
    pd.DataFrame(fits).to_csv(RESULTS / "cluster_fit_notes.csv", index=False)
    pd.DataFrame(saved).to_csv(RESULTS / "cluster_labels.csv.gz", index=False,
                               compression={"method": "gzip", "mtime": 0})
    choice = choose_k(metrics.assign(n=len(child_id)))
    choice.to_csv(RESULTS / "cluster_choice.csv", index=False)
    draw(metrics, choice)
    print(metrics[metrics["k"].eq(2)].round(3).to_string(index=False))
    print(choice.to_string(index=False))
    print(reference.round(3).T.to_string(header=False))


if __name__ == "__main__":
    main()
