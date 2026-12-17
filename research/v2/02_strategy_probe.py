"""V2-2. Do preprocessing choices still move classification results on the revised data?

Probe only (three fixed classifiers, fixed hyperparameters). Same four-factor
strategies as the first-extract probe (research/strategies.py), on the 132
unique candidate features. Repeat 0 uses the team's fold seed (464).

usage: 02_strategy_probe.py [repeats] [mcar_share]
  mcar_share > 0 additionally blanks that share of the valid cells completely at
  random (seeded) before preprocessing, as a stress test of the strategies.
"""

from __future__ import annotations

import sys
import time
import warnings

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.neighbors import KNeighborsClassifier

from data import OUT, SEED, TARGET, feature_columns, fold_vector, load_raw, redundancy, status_frames, type_map
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
REPEATS = int(sys.argv[1]) if len(sys.argv) > 1 else 1
MCAR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
MAX_DONORS = 3000
TAG = f"mcar{int(round(MCAR * 100)):02d}" if MCAR else "natural"
CLASSIFIERS = {
    "logreg": lambda: LogisticRegression(C=0.05, max_iter=3000),
    "rf": lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
    "knn": lambda: KNeighborsClassifier(n_neighbors=25, n_jobs=-1),
}


def main() -> None:
    raw = load_raw()
    duplicate_of, _ = redundancy(raw, feature_columns(raw))
    features = [c for c in feature_columns(raw) if c not in duplicate_of]
    values, structural, missing = status_frames(raw, features)
    if MCAR:
        rng = np.random.default_rng(SEED)
        blank = pd.DataFrame(rng.random(values.shape) < MCAR, index=values.index, columns=values.columns)
        values = values.mask(blank & values.notna())
    types = type_map(status_frames(raw, features)[0])
    y = raw[TARGET].to_numpy()
    print(f"{TAG}: {len(features)} features, NaN share {values.isna().to_numpy().mean():.3%}, "
          f"rows with any NaN outside skips {((values.isna() & ~structural).any(axis=1)).mean():.2%}", flush=True)
    rows, oof = [], {}
    for repeat in range(REPEATS):
        fold = fold_vector(y, SEED + repeat)
        for strategy in STRATEGIES:
            start = time.time()
            proba = {clf: np.zeros(len(y)) for clf in CLASSIFIERS}
            width = 0
            for k in range(5):
                train, test = np.where(fold != k)[0], np.where(fold == k)[0]
                A, B = fit_transform(strategy, values, structural, types, train, test, max_donors=MAX_DONORS)
                width = A.shape[1]
                for clf, make in CLASSIFIERS.items():
                    proba[clf][test] = make().fit(A, y[train]).predict_proba(B)[:, 1]
            for clf, p in proba.items():
                pred = (p >= 0.5).astype(int)
                rows.append({"repeat": repeat, "strategy": strategy.name, "classifier": clf, "width": width,
                             "auc": roc_auc_score(y, p), "accuracy": accuracy_score(y, pred), "f1": f1_score(y, pred)})
                if repeat == 0:
                    oof[f"{strategy.name}|{clf}"] = p
            print(f"repeat {repeat} {strategy.name:18s} width={width:4d} {time.time() - start:6.1f}s "
                  + " ".join(f"{clf}={roc_auc_score(y, p):.4f}" for clf, p in proba.items()), flush=True)
        pd.DataFrame(rows).to_csv(OUT / f"02_strategy_scores_{TAG}.csv", index=False)
        if repeat == 0:
            pd.DataFrame(oof).assign(child_id=raw.child_id, y=y).round(5).to_csv(OUT / f"02_oof_seed464_{TAG}.csv", index=False)


if __name__ == "__main__":
    main()
