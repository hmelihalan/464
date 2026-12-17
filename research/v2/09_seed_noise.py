"""V2-9. Fold-seed noise of the probe scores (typed baseline and the published marker pipeline).

Gives the scale below which a difference between two strategies should not be read.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import KNeighborsClassifier

from data import OUT, SEED, TARGET, feature_columns, fold_vector, load_raw, redundancy, status_frames, type_map
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
PICK = ["B0_typed_baseline", "B5_all_onehot", "M_S1_naive"]
SEEDS = 5
CLASSIFIERS = {
    "logreg": lambda: LogisticRegression(C=0.05, max_iter=3000),
    "rf": lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
    "knn": lambda: KNeighborsClassifier(n_neighbors=25, n_jobs=-1),
}


def main() -> None:
    raw = load_raw()
    duplicate_of, _ = redundancy(raw, feature_columns(raw))
    features = [c for c in feature_columns(raw) if c not in duplicate_of]
    values, structural, _ = status_frames(raw, features)
    types = type_map(values)
    y = raw[TARGET].to_numpy()
    rows = []
    for repeat in range(SEEDS):
        fold = fold_vector(y, SEED + repeat)
        for strategy in [s for s in STRATEGIES if s.name in PICK]:
            proba = {clf: np.zeros(len(y)) for clf in CLASSIFIERS}
            for k in range(5):
                train, test = np.where(fold != k)[0], np.where(fold == k)[0]
                A, B = fit_transform(strategy, values, structural, types, train, test)
                for clf, make in CLASSIFIERS.items():
                    proba[clf][test] = make().fit(A, y[train]).predict_proba(B)[:, 1]
            for clf, p in proba.items():
                rows.append({"seed": SEED + repeat, "strategy": strategy.name, "classifier": clf, "auc": roc_auc_score(y, p)})
        print(f"seed {SEED + repeat} done", flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "09_seed_noise.csv", index=False)
    wide = table.pivot_table(index=["seed", "strategy"], columns="classifier", values="auc")
    print("mean AUC:"); print(wide.groupby("strategy").mean().round(4).to_string())
    print("sd across fold seeds:"); print(wide.groupby("strategy").std().round(5).to_string())
    for other in ("B5_all_onehot", "M_S1_naive"):
        diff = wide.xs(other, level="strategy") - wide.xs("B0_typed_baseline", level="strategy")
        print(f"paired difference {other} - B0: mean {diff.mean().round(4).to_dict()}, sd {diff.std().round(5).to_dict()}, "
              f"same sign in all seeds {((np.sign(diff) == np.sign(diff.mean())).all()).to_dict()}")


if __name__ == "__main__":
    main()
