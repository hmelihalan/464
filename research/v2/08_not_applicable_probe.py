"""V2-8. What happens when "not applicable" is imputed instead of kept?

The DRC codebook declares value 0 "not applicable" (user-missing) on ten derived
indicators, next to the 95/96 skip codes. Five treatments are compared with the
same typed encoding, folds and classifiers:

  keep_levels      : zeros stay ordinary levels (the file as released); 95/96/99 imputed
  impute_all       : zeros, 95/96 and 99 are all missing and imputed (median / mode)
  impute_all_onehot_skipcols : as impute_all, with the skip columns one-hot encoded
                     (isolates the NA_SKIP level from the encoding change)
  skip_level       : zeros and 95/96 form an explicit NA_SKIP level in one-hot encoded
                     columns; only 99 is imputed
  marker_minus_one : every code becomes -1 and columns stay numeric survey codes
                     (the published benchmark pipeline; it leaves 96 untouched)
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
ZERO_NOT_APPLICABLE = ["DailyAct_23", "SpEdAge_23", "SpSerAge_23", "RaiseConc_23", "BestChoice_23",
                       "DiscussOpt_23", "DrCommR_23", "CareCoorR_23", "npmCareCoorR_23", "qualnum4_23"]
TREATMENTS = ("keep_levels", "impute_all", "impute_all_onehot_skipcols", "skip_level", "marker_minus_one")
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
    fold = fold_vector(y)

    # A listed column may have been dropped as an identical copy; its zeros live in the kept column.
    zero_columns = sorted({duplicate_of.get(name, name) for name in ZERO_NOT_APPLICABLE})
    assert set(zero_columns) <= set(features), "a not-applicable column is missing from the feature set"
    zero = pd.DataFrame(False, index=raw.index, columns=features)
    for name in zero_columns:
        zero[name] = raw[name] == 0
    values_na = values.mask(zero)
    structural_na = structural | zero
    # The NA_SKIP level exists only in one-hot columns, so every column that holds a
    # skip code or a not-applicable zero is one-hot encoded in the skip_level treatment.
    skip_columns = [c for c in features if structural_na[c].any()]
    types_onehot_zero = types.copy()
    types_onehot_zero[skip_columns] = "nominal"
    print(f"columns with a skip code or not-applicable zero: {len(skip_columns)} ({len(zero_columns)} with zeros)")
    print(f"cells treated as not applicable: zeros {zero.to_numpy().mean():.2%}, 95/96 {structural.to_numpy().mean():.2%}; nonresponse {(values.isna() & ~structural).to_numpy().mean():.2%}")

    base = Strategy("typed", "merge", "simple", "typed", "standard")
    level = Strategy("typed_level", "level", "simple", "typed", "standard")
    marker = raw[features].astype(float).mask(raw[features].isin([90, 95, 97, 98, 99]), -1.0).to_numpy()

    def transform(name: str, train: np.ndarray, test: np.ndarray):
        if name == "keep_levels":
            return fit_transform(base, values, structural, types, train, test)
        if name == "impute_all":
            return fit_transform(base, values_na, structural_na, types, train, test)
        if name == "impute_all_onehot_skipcols":   # same encoding as skip_level, but imputed
            return fit_transform(base, values_na, structural_na, types_onehot_zero, train, test)
        if name == "skip_level":
            return fit_transform(level, values_na, structural_na, types_onehot_zero, train, test)
        scaler = StandardScaler().fit(marker[train])
        return scaler.transform(marker[train]), scaler.transform(marker[test])

    rows, wrong = [], {}
    for name in TREATMENTS:
        proba = {clf: np.zeros(len(y)) for clf in CLASSIFIERS}
        for k in range(5):
            train, test = np.where(fold != k)[0], np.where(fold == k)[0]
            A, B = transform(name, train, test)
            for clf, make in CLASSIFIERS.items():
                proba[clf][test] = make().fit(A, y[train]).predict_proba(B)[:, 1]
        for clf, p in proba.items():
            rows.append({"treatment": name, "classifier": clf, "auc": roc_auc_score(y, p), "accuracy": accuracy_score(y, p >= 0.5)})
            wrong[(name, clf)] = (p >= 0.5).astype(int) != y
        print(name, {clf: round(roc_auc_score(y, p), 4) for clf, p in proba.items()}, flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "08_not_applicable_probe.csv", index=False)
    print(table.pivot(index="treatment", columns="classifier", values=["auc", "accuracy"]).round(4).to_string())
    for clf in CLASSIFIERS:
        a, b = wrong[("keep_levels", clf)], wrong[("impute_all", clf)]
        c, d = wrong[("impute_all_onehot_skipcols", clf)], wrong[("skip_level", clf)]
        print(f"{clf}: children whose correct/wrong status differs between keep_levels and impute_all: {int((a != b).sum())}; "
              f"between imputed and NA_SKIP level at equal encoding: {int((c != d).sum())}; "
              f"wrong in all treatments: {int(np.logical_and.reduce([wrong[(t, clf)] for t in TREATMENTS]).sum())}")


if __name__ == "__main__":
    main()
