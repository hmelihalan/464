"""V2-10. Does the size of the feature set matter? (typed baseline, team folds)

  all_150        : every candidate predictor
  unique_132     : identical copies removed
  no_coarse_100  : copies and coarsenings of a finer column removed
  leaders_26     : one feature per correlation block, chosen inside each training fold
                   by its training-fold level-rate AUC (blocks are built without the target)
  marker_150     : the published pipeline on all 150 columns (codes 90/95/97/98/99 -> -1,
                   numeric survey codes, standard scaling)
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from data import OUT, SEED, TARGET, feature_columns, fold_vector, load_raw, redundancy, status_frames, type_map
from strategies import Strategy, fit_transform

warnings.filterwarnings("ignore")
BASE = Strategy("typed", "merge", "simple", "typed", "standard")
CLASSIFIERS = {
    "logreg": lambda: LogisticRegression(C=0.05, max_iter=3000),
    "rf": lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
    "knn": lambda: KNeighborsClassifier(n_neighbors=25, n_jobs=-1),
}


def train_auc(column: np.ndarray, y: np.ndarray) -> float:
    rate = pd.Series(y).groupby(column).mean()
    return roc_auc_score(y, pd.Series(column).map(rate).to_numpy())


def main() -> None:
    raw = load_raw()
    everything = feature_columns(raw)
    duplicate_of, coarsening_of = redundancy(raw, everything)
    unique = [c for c in everything if c not in duplicate_of]
    fine = [c for c in unique if c not in coarsening_of]
    blocks = [row.split() for row in pd.read_csv(OUT / "05_feature_blocks.csv").members]
    y = raw[TARGET].to_numpy()
    fold = fold_vector(y)
    values, structural, _ = status_frames(raw, everything)
    types = type_map(values)
    marker = raw[everything].astype(float).mask(raw[everything].isin([90, 95, 97, 98, 99]), -1.0).to_numpy()

    rows = []
    for label in ("all_150", "unique_132", "no_coarse_100", "leaders_26", "marker_150"):
        proba = {clf: np.zeros(len(y)) for clf in CLASSIFIERS}
        width = 0
        for k in range(5):
            train, test = np.where(fold != k)[0], np.where(fold == k)[0]
            if label == "marker_150":
                scaler = StandardScaler().fit(marker[train])
                A, B = scaler.transform(marker[train]), scaler.transform(marker[test])
            else:
                if label == "leaders_26":
                    columns = [max(block, key=lambda c: train_auc(raw[c].to_numpy()[train], y[train])) for block in blocks]
                else:
                    columns = {"all_150": everything, "unique_132": unique, "no_coarse_100": fine}[label]
                A, B = fit_transform(BASE, values[columns], structural[columns], types[columns], train, test)
            width = A.shape[1]
            for clf, make in CLASSIFIERS.items():
                proba[clf][test] = make().fit(A, y[train]).predict_proba(B)[:, 1]
        for clf, p in proba.items():
            rows.append({"feature_set": label, "classifier": clf, "width": width,
                         "auc": roc_auc_score(y, p), "accuracy": accuracy_score(y, p >= 0.5)})
        print(label, width, {clf: round(roc_auc_score(y, p), 4) for clf, p in proba.items()}, flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "10_feature_set_probe.csv", index=False)
    print(table.pivot(index="feature_set", columns="classifier", values=["auc", "accuracy"]).round(4).to_string())
    kinds = types[unique].value_counts().to_dict()
    print("types on the 132 unique features:", kinds, "| on the 100:", types[fine].value_counts().to_dict())


if __name__ == "__main__":
    main()
