"""V2-3. Does the preprocessing choice decide what the clusters are on the revised data?

Unsupervised, so each strategy is fitted on all rows; the target is used only
afterwards to describe clusters. The first extract's clusters reproduced the
questionnaire form; the revised extract has no form codes, so the probe checks
the remaining skip patterns (second adult absent, no autism) and CSHCN status.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score

from data import OUT, SEED, TARGET, feature_columns, load_raw, redundancy, status_frames, type_map
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
PICK = ["M_S1_naive", "M_S2_structural", "B0_typed_baseline", "B1_skip_level", "B2_knn", "B3_iterative",
        "B4_mean_const", "B5_all_onehot"]


def main() -> None:
    raw = load_raw()
    duplicate_of, _ = redundancy(raw, feature_columns(raw))
    features = [c for c in feature_columns(raw) if c not in duplicate_of]
    values, structural, _ = status_frames(raw, features)
    types = type_map(values)
    y = raw[TARGET].to_numpy()
    reference = {"second_adult_absent": (raw["A2_MENTHEALTH"] == 95).to_numpy().astype(int),
                 "cshcn": raw["SC_CSHCN"].to_numpy(), "target": y}
    everyone = np.arange(len(y))
    sample = np.random.default_rng(SEED).choice(everyone, size=5000, replace=False)
    labels, rows = {}, []
    for strategy in [s for s in STRATEGIES if s.name in PICK]:
        X, _ = fit_transform(strategy, values, structural, types, everyone, everyone, max_donors=3000)
        pca = PCA(n_components=20, random_state=SEED).fit(X)
        scores = pca.transform(X)
        for k in (2, 3, 4, 5):
            km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(scores)
            labels[(strategy.name, k)] = km.labels_
            rate = pd.Series(y).groupby(km.labels_).mean()
            row = {"strategy": strategy.name, "k": k, "width": X.shape[1],
                   "silhouette_5k": silhouette_score(scores[sample], km.labels_[sample]),
                   "sizes": "/".join(map(str, np.bincount(km.labels_))),
                   "flourishing_rate": "/".join(f"{r:.2f}" for r in rate),
                   "pca20_var": pca.explained_variance_ratio_.sum()}
            row.update({f"ari_{name}": adjusted_rand_score(ref, km.labels_) for name, ref in reference.items()})
            rows.append(row)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "03_cluster_probe.csv", index=False)
    pd.set_option("display.width", 250)
    print(table.round(3).to_string(index=False))
    for k in (2, 3, 4):
        print(f"\n== ARI between strategies, k={k}")
        m = pd.DataFrame({a: {b: adjusted_rand_score(labels[(a, k)], labels[(b, k)]) for b in PICK} for a in PICK})
        print(m.round(2).to_string())


if __name__ == "__main__":
    main()
