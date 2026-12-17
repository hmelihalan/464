"""R6. Does the preprocessing choice decide what the clusters are?

Clustering is unsupervised, so each strategy is fitted on all rows; the target
is used only afterwards to describe clusters. The probe checks whether clusters
simply reproduce the age-specific questionnaire form (FORMTYPE), because
structural codes are perfectly determined by the form.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score

from common import OUT, SEED, load_raw, status_frames, team_feature_set
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
PICK = ["M_S1_naive", "M_S2_structural", "M_S3_knn", "B0_typed_baseline", "B1_skip_level", "B5_all_onehot"]


def main() -> None:
    raw = load_raw()
    features, y, _ = team_feature_set(raw)
    values, structural, _ = status_frames(raw, features)
    types = pd.read_csv(OUT / "02_feature_profile.csv").set_index("column").proposed_type[features]
    types = types.replace({"constant": "nominal"})
    form = raw["FORMTYPE"].to_numpy()
    everyone = np.arange(len(y))
    labels, rows = {}, []
    for strategy in [s for s in STRATEGIES if s.name in PICK]:
        X, _ = fit_transform(strategy, values, structural, types, everyone, everyone)
        Z = PCA(n_components=20, random_state=SEED).fit(X)
        scores = Z.transform(X)
        # Share of the leading components' variance that is between-form variance.
        between = []
        for j in range(3):
            comp = scores[:, j]
            group_mean = pd.Series(comp).groupby(form).transform("mean").to_numpy()
            between.append(np.var(group_mean) / np.var(comp))
        for k in (2, 3, 4, 5):
            km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(scores)
            labels[(strategy.name, k)] = km.labels_
            sizes = np.bincount(km.labels_)
            rate = pd.Series(y.to_numpy()).groupby(km.labels_).mean()
            rows.append({"strategy": strategy.name, "k": k,
                         "silhouette": silhouette_score(scores, km.labels_),
                         "ari_vs_form": adjusted_rand_score(form, km.labels_),
                         "sizes": "/".join(map(str, sizes)),
                         "flourishing_rate": "/".join(f"{r:.2f}" for r in rate),
                         "pc1_form_share": between[0], "pc2_form_share": between[1],
                         "pc3_form_share": between[2],
                         "pca20_var": Z.explained_variance_ratio_.sum()})
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "04_cluster_probe.csv", index=False)
    pd.set_option("display.width", 250)
    print(table.round(3).to_string(index=False))
    for k in (3, 4):
        print(f"\n== ARI between strategies, k={k}")
        m = pd.DataFrame({a: {b: adjusted_rand_score(labels[(a, k)], labels[(b, k)]) for b in PICK} for a in PICK})
        print(m.round(2).to_string())


if __name__ == "__main__":
    main()
