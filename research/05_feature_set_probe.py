"""R7. Does the feature list matter more than the imputation strategy?

Same typed baseline preprocessing (B0), same folds, different candidate
feature lists. Also repeats the cluster-vs-form check on the features that
are asked on all three questionnaire forms.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import adjusted_rand_score, roc_auc_score

from common import OUT, SEED, fold_vector, load_raw, status_frames, team_feature_set
from strategies import STRATEGIES, fit_transform

warnings.filterwarnings("ignore")
REPEATS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
FLOURISH_0TO5 = ["curious0to5_23", "tender_23", "resil0to5_23", "smile_23", "K6Q70_R", "K6Q73_R", "K6Q72_R"]


def main() -> None:
    raw = load_raw()
    features, y, _ = team_feature_set(raw)
    values, structural, _ = status_frames(raw, features)
    profile = pd.read_csv(OUT / "02_feature_profile.csv").set_index("column")
    types = profile.proposed_type[features].replace({"constant": "nominal"})
    by_name = {s.name: s for s in STRATEGIES}
    yv = y.to_numpy()

    no_flourish = [c for c in features if c not in FLOURISH_0TO5]
    copies = profile.recoded_copy_of.fillna("")
    drop_copy = {c for c in no_flourish if copies[c] and c.endswith("_23")}       # keep the raw item
    constants = set(profile.index[profile.proposed_type == "constant"])
    coarse = {c for c in no_flourish if isinstance(profile.function_of[c], str) and c.endswith("_23")}
    dedup = [c for c in no_flourish if c not in drop_copy | constants]
    compact = [c for c in dedup if c not in coarse]
    all_forms = [c for c in no_flourish if profile.asked_forms[c] == "T1 T2 T3"]
    one_fpl = [c for c in no_flourish if c not in {f"FPL_I{i}" for i in range(2, 7)}]
    sets = {"F0_team_619": features, "F1_minus_0to5_flourishing": no_flourish,
            "F2_minus_copies_constants": dedup, "F3_minus_derived_coarsenings": compact,
            "F4_all_form_questions_only": all_forms, "F5_single_FPL": one_fpl}
    rows = []
    for repeat in range(REPEATS):
        fold = fold_vector(y, SEED + repeat)
        for label, cols in sets.items():
            proba = {"logreg": np.zeros(len(y)), "rf": np.zeros(len(y))}
            for k in range(5):
                train, test = np.where(fold != k)[0], np.where(fold == k)[0]
                A, B = fit_transform(by_name["B0_typed_baseline"], values[cols], structural[cols], types[cols], train, test)
                proba["logreg"][test] = LogisticRegression(C=0.05, max_iter=3000).fit(A, yv[train]).predict_proba(B)[:, 1]
                proba["rf"][test] = RandomForestClassifier(300, min_samples_leaf=5, n_jobs=-1, random_state=SEED).fit(A, yv[train]).predict_proba(B)[:, 1]
            rows.append({"repeat": repeat, "set": label, "n_features": len(cols),
                         **{clf: roc_auc_score(yv, p) for clf, p in proba.items()}})
        for top in (25, 50, 100, 200):          # univariate filter fitted inside each training fold
            proba = {"logreg": np.zeros(len(y)), "rf": np.zeros(len(y))}
            for k in range(5):
                train, test = np.where(fold != k)[0], np.where(fold == k)[0]
                A, B = fit_transform(by_name["B0_typed_baseline"], values[no_flourish], structural[no_flourish], types[no_flourish], train, test)
                keep = SelectKBest(f_classif, k=top).fit(A, yv[train]).get_support()
                A, B = A[:, keep], B[:, keep]
                proba["logreg"][test] = LogisticRegression(C=0.05, max_iter=3000).fit(A, yv[train]).predict_proba(B)[:, 1]
                proba["rf"][test] = RandomForestClassifier(300, min_samples_leaf=5, n_jobs=-1, random_state=SEED).fit(A, yv[train]).predict_proba(B)[:, 1]
            rows.append({"repeat": repeat, "set": f"F1+filter_top{top}_encoded_columns", "n_features": top,
                         **{clf: roc_auc_score(yv, p) for clf, p in proba.items()}})
        print(f"repeat {repeat} done", flush=True)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "05_feature_set_scores.csv", index=False)
    summary = table.groupby("set", sort=False).agg(n_features=("n_features", "first"),
                                                   logreg_mean=("logreg", "mean"), logreg_sd=("logreg", "std"),
                                                   rf_mean=("rf", "mean"), rf_sd=("rf", "std"))
    print(summary.round(4).to_string())

    form = raw["FORMTYPE"].to_numpy()
    everyone = np.arange(len(y))
    print("\n== k-means (k=3) agreement with FORMTYPE on all-form questions only")
    for name in ("B0_typed_baseline", "B1_skip_level"):
        X, _ = fit_transform(by_name[name], values[all_forms], structural[all_forms], types[all_forms], everyone, everyone)
        scores = PCA(n_components=20, random_state=SEED).fit_transform(X)
        lab = KMeans(n_clusters=3, n_init=10, random_state=SEED).fit_predict(scores)
        print(name, "ARI vs form:", round(adjusted_rand_score(form, lab), 3), "sizes", np.bincount(lab))


if __name__ == "__main__":
    main()
