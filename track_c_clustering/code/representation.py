"""C1: the space in which every clustering runs, and whether it has cluster tendency.

The target is never read here. The preprocessor and the PCA are fitted on all
rows, because clustering has no held-out data to protect (decision D10).
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

from flourish import CONTRACT, STRATEGIES
from flourish.data import load_xy
from flourish.plotstyle import STRATEGY_COLORS, save_fig
from flourish.strategies import encoded_feature_source, make_preprocessor
from track_c_clustering.code import PAGE, RESULTS

SEED = 464
COMPONENTS = 20
HOPKINS_ROWS = 1000


def load_features():
    """Return the 131 features and child_id. The target is dropped at the door."""
    X, _, child_id = load_xy()
    return X, child_id


def represent(X, strategy):
    """Return the 20 PCA scores of every child, the fitted PCA and the encoded column sources."""
    preprocessor = make_preprocessor(strategy, SEED)
    encoded = preprocessor.fit_transform(X)
    pca = PCA(n_components=COMPONENTS, random_state=SEED).fit(encoded)
    return pca.transform(encoded), pca, encoded_feature_source(preprocessor)


def hopkins(points, seed=SEED, rows=HOPKINS_ROWS):
    """Return the Hopkins statistic with distance powers 1 and d (d = number of columns).

    u: distance from a uniform random point in the bounding box to the nearest child.
    w: distance from a sampled child to the nearest other child.
    H = sum(u) / (sum(u) + sum(w)). Uniform data give about 0.5, clumped data
    approach 1. Power 1 is the common implementation; power d is the definition
    with a known null distribution.
    """
    rng = np.random.default_rng(seed)
    neighbors = NearestNeighbors().fit(points)
    uniform = rng.uniform(points.min(axis=0), points.max(axis=0), size=(rows, points.shape[1]))
    sample = points[rng.choice(len(points), size=rows, replace=False)]
    u = neighbors.kneighbors(uniform, n_neighbors=1)[0][:, 0]
    w = neighbors.kneighbors(sample, n_neighbors=2)[0][:, 1]
    result = []
    for power in (1, points.shape[1]):
        scale = max(u.max(), w.max())
        a, b = ((u / scale) ** power).sum(), ((w / scale) ** power).sum()
        result.append(a / (a + b))
    return result


def one_blob(scores, seed=SEED):
    """Return Gaussian data with the same size and component variances but no clusters."""
    return np.random.default_rng(seed).normal(0, scores.std(axis=0), size=scores.shape)


def permuted(scores, seed=SEED):
    """Shuffle every component on its own. The skewed shape of each component stays, their joint structure goes."""
    return np.random.default_rng(seed).permuted(scores, axis=0)


def draw(spaces, ratios):
    fig = plt.figure(figsize=(PAGE, 6.6), layout="constrained")
    top, bottom = fig.subfigures(2, 1, height_ratios=(1, 1.7))
    ax = top.subplots()
    x = np.arange(1, COMPONENTS + 1)
    for strategy, ratio in ratios.items():
        ax.plot(x, 100 * ratio.cumsum(), color=STRATEGY_COLORS[strategy], linewidth=2, label=strategy,
                linestyle={"S1": "-", "S3": "--"}.get(strategy, "-"))
    ax.set(xlabel="Number of principal components", ylabel="Cumulative explained variance (%)",
           xticks=(1, 5, 10, 15, 20), ylim=(0, None))
    ax.set_title("Variance kept by the PCA", loc="left")
    ax.grid(axis="y")
    ax.legend(loc="lower right")
    axes = bottom.subplots(2, 2)
    for ax, (strategy, scores) in zip(axes.flat, spaces.items()):
        ax.hexbin(scores[:, 0], scores[:, 1], gridsize=45, bins="log", cmap="Blues", mincnt=1, linewidths=0.1)
        ax.set_title(strategy, loc="left")
        ax.set(xlabel="PC1", ylabel="PC2")
    bottom.suptitle("Children in the first two components (darker = more, log scale)", fontsize=9)
    save_fig(fig, "c", "appendix_c1_representation")
    plt.close(fig)


def main():
    X, _ = load_features()
    labels = pd.read_csv(CONTRACT / "feature_labels.csv", index_col="column")["label_en"]
    rows, loadings, spaces, ratios = [], [], {}, {}
    for strategy in STRATEGIES:
        scores, pca, source = represent(X, strategy)
        spaces[strategy], ratios[strategy] = scores, pca.explained_variance_ratio_
        h1, hd = hopkins(scores)
        blob1, blobd = hopkins(one_blob(scores))
        rows.append(dict(strategy=strategy, rows=len(scores), encoded_columns=len(source), components=COMPONENTS,
                         explained_variance=ratios[strategy].sum(), pc1_variance=ratios[strategy][0],
                         pc2_variance=ratios[strategy][1], hopkins=h1, hopkins_one_blob=blob1,
                         hopkins_power_d=hd, hopkins_power_d_one_blob=blobd))
        for component in (0, 1):
            # Squared loadings of one component sum to 1, so a feature's share adds over its columns.
            share = pd.Series(pca.components_[component] ** 2).groupby(np.array(source)).sum().nlargest(10)
            loadings += [dict(strategy=strategy, component=component + 1, rank=rank, feature=name,
                              label_en=labels[name], share=value)
                         for rank, (name, value) in enumerate(share.items(), start=1)]
    frame = pd.DataFrame(rows)
    frame.to_csv(RESULTS / "representation.csv", index=False)
    pd.DataFrame(loadings).to_csv(RESULTS / "representation_loadings.csv", index=False)
    draw(spaces, ratios)
    print(frame.round(4).T.to_string(header=False))


if __name__ == "__main__":
    main()
