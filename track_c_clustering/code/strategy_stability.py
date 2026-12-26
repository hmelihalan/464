"""C3: do the four strategies put the same children together? (RQ2)

The adjusted Rand index (ARI) is 1 for equal groupings and about 0 for
unrelated ones. The same comparison with only the random seed changed shows how
much of a difference comes from the algorithm and not from the strategy.
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, confusion_matrix
from threadpoolctl import threadpool_limits

from flourish import STRATEGIES
from flourish.plotstyle import save_fig
from flourish.strategies import encoded_feature_source, make_preprocessor
from track_c_clustering.code import MAIN_K, PAGE, RESULTS
from track_c_clustering.code.cluster_grid import ALGORITHMS, SAVED_KS, cluster
from track_c_clustering.code.representation import COMPONENTS, SEED, load_features, represent

OTHER_SEEDS = range(SEED + 1, SEED + 4)
BLUES = LinearSegmentedColormap.from_list("blues", ["#f3f8fc", "#0b4f8a"])


def moved(a, b):
    """Return how many children change cluster after the clusters are matched as well as possible."""
    table = confusion_matrix(a, b)
    return int(len(a) - table[linear_sum_assignment(-table)].sum())


def reseeded(strategy, algorithm):
    """Compare each saved solution with solutions of the same data under other seeds."""
    saved = pd.read_csv(RESULTS / "cluster_labels.csv.gz")
    with threadpool_limits(limits=2):
        scores, _, _ = represent(load_features()[0], strategy)
        rows = []
        for k in SAVED_KS:
            first = saved[f"{strategy}_{algorithm}_k{k}"]
            for seed in OTHER_SEEDS:
                labels, _ = cluster(scores, algorithm, k, seed)
                rows.append(dict(strategy=strategy, algorithm=algorithm, k=k, seed=seed,
                                 ari=adjusted_rand_score(first, labels), moved=moved(first, labels)))
    return rows


def borrowed_solutions(strategy):
    """Start k-means from the clusters of each strategy and compare the inertia with the saved solution.

    An excess near 0 with a low ARI means that two different groupings fit this
    strategy almost equally well, so a small change of the data can switch between them.
    """
    saved = pd.read_csv(RESULTS / "cluster_labels.csv.gz")
    with threadpool_limits(limits=2):
        scores, _, _ = represent(load_features()[0], strategy)
        rows = []
        for k in SAVED_KS:
            fits = {}
            for source in STRATEGIES:
                centers = pd.DataFrame(scores).groupby(saved[f"{source}_kmeans_k{k}"]).mean().to_numpy()
                fits[source] = KMeans(n_clusters=k, init=centers, n_init=1).fit(scores)
            own = fits[strategy]
            rows += [dict(strategy=strategy, k=k, started_from=source,
                          inertia_excess=fit.inertia_ / own.inertia_ - 1,
                          ari_with_own=adjusted_rand_score(own.labels_, fit.labels_))
                     for source, fit in fits.items() if source != strategy]
    return rows


def equal_weights(algorithm):
    """Compare S0 with S1 before and after every feature of S1 gets the total variance 1, as in S0.

    One-hot columns are not scaled, so S0 and S1 also differ in the weight of the features.
    """
    saved = pd.read_csv(RESULTS / "cluster_labels.csv.gz")
    with threadpool_limits(limits=2):
        preprocessor = make_preprocessor("S1", SEED)
        encoded = preprocessor.fit_transform(load_features()[0])
        source = np.array(encoded_feature_source(preprocessor))
        total = pd.Series(encoded.var(axis=0)).groupby(source).sum()
        scores = PCA(n_components=COMPONENTS, random_state=SEED).fit_transform(encoded / np.sqrt(total[source].to_numpy()))
        labels, _ = cluster(scores, algorithm, MAIN_K)
    first = saved[f"S0_{algorithm}_k{MAIN_K}"]
    return dict(algorithm=algorithm, k=MAIN_K, ari_s0_s1=adjusted_rand_score(first, saved[f"S1_{algorithm}_k{MAIN_K}"]),
                ari_s0_s1_equal_weights=adjusted_rand_score(first, labels))


def between_algorithms(labels):
    """Return the ARI between two algorithms under the same strategy."""
    return pd.DataFrame([dict(strategy=strategy, k=k, first=a, second=b, ari=adjusted_rand_score(
        labels[f"{strategy}_{a}_k{k}"], labels[f"{strategy}_{b}_k{k}"]))
        for strategy in STRATEGIES for k in SAVED_KS for a, b in combinations(ALGORITHMS, 2)])


def draw(pairs):
    fig, axes = plt.subplots(len(SAVED_KS), len(ALGORITHMS), figsize=(PAGE, 4.9), layout="constrained")
    for row, k in zip(axes, SAVED_KS):
        for ax, (algorithm, name) in zip(row, ALGORITHMS.items()):
            part = pairs[pairs["algorithm"].eq(algorithm) & pairs["k"].eq(k)].set_index(["first", "second"])["ari"]
            grid = np.full((3, 3), np.nan)
            for (first, second), value in part.items():
                i, j = STRATEGIES.index(second) - 1, STRATEGIES.index(first)
                grid[i, j] = value
                ax.text(j, i, f"{value:.2f}", ha="center", va="center", fontsize=8,
                        color="white" if value > 0.55 else "#222222")
            image = ax.imshow(grid, vmin=0, vmax=1, cmap=BLUES)
            ax.set_xticks(range(3), STRATEGIES[:3], fontsize=8)
            ax.set_yticks(range(3), STRATEGIES[1:], fontsize=8)
            ax.tick_params(length=0)
            ax.spines[:].set_visible(False)
            ax.set_title(f"{name.replace('Approximate', 'Approx.')}, k = {k}", loc="left", fontsize=8)
    fig.colorbar(image, ax=axes, shrink=0.5, label="Adjusted Rand index", pad=0.02)
    save_fig(fig, "c", "fig10_strategy_stability")
    plt.close(fig)


def main():
    labels = pd.read_csv(RESULTS / "cluster_labels.csv.gz")
    rows = []
    for algorithm in ALGORITHMS:
        for k in SAVED_KS:
            for first, second in combinations(STRATEGIES, 2):
                a, b = labels[f"{first}_{algorithm}_k{k}"], labels[f"{second}_{algorithm}_k{k}"]
                rows.append(dict(algorithm=algorithm, k=k, first=first, second=second,
                                 ari=adjusted_rand_score(a, b), moved=moved(a, b), moved_share=moved(a, b) / len(a)))
    pairs = pd.DataFrame(rows)
    if len(pairs) != 54:
        raise ValueError(f"Expected 54 comparisons, found {len(pairs)}")
    pairs.to_csv(RESULTS / "cluster_stability.csv", index=False)
    with ProcessPoolExecutor(max_workers=5) as pool:
        borrowed = pool.map(borrowed_solutions, STRATEGIES)
        weights = pool.map(equal_weights, ALGORITHMS)
        tasks = sorted(product(STRATEGIES, ALGORITHMS), key=lambda task: task[1] != "gmm")  # slowest first
        seeds = pd.DataFrame([row for part in pool.map(reseeded, *zip(*tasks)) for row in part])
        borrowed = pd.DataFrame([row for part in borrowed for row in part])
        weights = pd.DataFrame(weights)
    seeds = seeds.sort_values(["strategy", "algorithm", "k", "seed"], ignore_index=True)
    borrowed.to_csv(RESULTS / "kmeans_borrowed_solutions.csv", index=False)
    weights.to_csv(RESULTS / "cluster_equal_weights.csv", index=False)
    algorithms = between_algorithms(labels)
    algorithms.to_csv(RESULTS / "algorithm_agreement.csv", index=False)
    seeds.to_csv(RESULTS / "cluster_seed_stability.csv", index=False)
    draw(pairs)
    print(pairs.pivot(index=["algorithm", "k"], columns=["first", "second"], values="ari").round(2).to_string())
    print(seeds.groupby(["algorithm", "k", "strategy"])["ari"].min().unstack().round(3).to_string())
    print(borrowed.groupby("k")["inertia_excess"].describe()[["min", "max"]].round(4).to_string())
    print(weights.round(3).to_string(index=False))
    print(algorithms.pivot(index=["first", "second", "k"], columns="strategy", values="ari").round(2).to_string())


if __name__ == "__main__":
    main()
