"""R5. How much do preprocessing choices move classification results?

Probe only: three fixed classifiers, fixed hyperparameters, repeated stratified
5-fold CV. Repeat 0 uses the team's fold seed (464); its out-of-fold predictions
are saved per child for the error-overlap analysis that E3 depends on.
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
from sklearn.pipeline import Pipeline

from common import OUT, SEED, fold_vector, load_raw, status_frames, team_feature_set
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
REPEATS = int(sys.argv[1]) if len(sys.argv) > 1 else 5
CLASSIFIERS = {
    "logreg": lambda: LogisticRegression(C=0.05, max_iter=3000),
    "rf": lambda: RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
    "knn": lambda: KNeighborsClassifier(n_neighbors=25),
}


def team_transform(name: str, X: pd.DataFrame, train: np.ndarray, test: np.ndarray):
    from nsch_preprocess import make_preprocessor
    pre = make_preprocessor(X, name)
    return pre.fit_transform(X.iloc[train]), pre.transform(X.iloc[test])


def main() -> None:
    raw = load_raw()
    features, y, _ = team_feature_set(raw)
    values, structural, _ = status_frames(raw, features)
    types = pd.read_csv(OUT / "02_feature_profile.csv").set_index("column").proposed_type[features]
    types = types.replace({"constant": "nominal"})
    from nsch_preprocess import prepare_dataset
    X_team = prepare_dataset(raw)[0]
    yv = y.to_numpy()
    names = [s.name for s in STRATEGIES] + ["T_median_mode", "T_mean_constant", "T_knn_mode"]
    by_name = {s.name: s for s in STRATEGIES}
    rows, oof = [], {}
    for repeat in range(REPEATS):
        fold = fold_vector(y, SEED + repeat)
        for name in names:
            start = time.time()
            proba = {clf: np.zeros(len(y)) for clf in CLASSIFIERS}
            width = 0
            for k in range(5):
                train, test = np.where(fold != k)[0], np.where(fold == k)[0]
                if name.startswith("T_"):
                    A, B = team_transform(name[2:], X_team, train, test)
                else:
                    A, B = fit_transform(by_name[name], values, structural, types, train, test)
                width = A.shape[1]
                for clf, make in CLASSIFIERS.items():
                    model = make().fit(A, yv[train])
                    proba[clf][test] = model.predict_proba(B)[:, 1]
            for clf, p in proba.items():
                pred = (p >= 0.5).astype(int)
                rows.append({"repeat": repeat, "strategy": name, "classifier": clf, "width": width,
                             "auc": roc_auc_score(yv, p), "accuracy": accuracy_score(yv, pred),
                             "f1": f1_score(yv, pred)})
                if repeat == 0:
                    oof[f"{name}|{clf}"] = p
            print(f"repeat {repeat} {name:20s} width={width:5d} {time.time()-start:6.1f}s "
                  + " ".join(f"{clf}={roc_auc_score(yv, p):.3f}" for clf, p in proba.items()), flush=True)
        pd.DataFrame(rows).to_csv(OUT / "03_strategy_scores.csv", index=False)
        if repeat == 0:
            pd.DataFrame(oof).assign(child_id=raw.child_id, y=yv).to_csv(OUT / "03_oof_seed464.csv", index=False)


if __name__ == "__main__":
    main()
