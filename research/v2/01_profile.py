"""V2-1. Profile of the revised dataset: target, leakage scan, types, redundancy, missingness.

Writes research/v2/out/01_feature_profile.csv (one row per candidate feature).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import cross_val_predict

from data import (DESIGN, OUT, TARGET, feature_columns, fold_vector, load_raw, redundancy,
                  status_frames, type_map)


def oof_level_auc(series: pd.Series, y: np.ndarray, fold: np.ndarray) -> float:
    """AUC of the out-of-fold target rate per raw level (codes kept as levels)."""
    values = series.to_numpy()
    prediction = np.zeros(len(y))
    for k in np.unique(fold):
        train, test = fold != k, fold == k
        rate = pd.Series(y[train]).groupby(values[train]).mean()
        prediction[test] = pd.Series(values[test]).map(rate).fillna(y[train].mean()).to_numpy()
    return roc_auc_score(y, prediction)


def main() -> None:
    raw = load_raw()
    features = feature_columns(raw)
    y = raw[TARGET].to_numpy()
    fold = fold_vector(y)
    values, structural, missing = status_frames(raw, features)
    kinds = type_map(values)
    duplicate_of, coarsening_of = redundancy(raw, features)

    print(f"rows {len(raw)}, columns {raw.shape[1]}, candidate features {len(features)}")
    print("target:", pd.Series(y).value_counts().sort_index().to_dict(), f"positive share {y.mean():.3%}")
    print("fold class counts:", pd.crosstab(fold, y).to_dict("index"))

    rows = []
    for position, name in enumerate(features):
        table = pd.crosstab(raw[name], y)
        size = table.sum(axis=1)
        rate = table[1] / size
        pure = size[(size >= 30) & ((rate == 0) | (rate == 1))]
        rows.append({
            "column": name, "file_position": position, "proposed_type": kinds[name],
            "valid_levels": int(values[name].nunique()),
            "pct_skip": round(100 * structural[name].mean(), 2),
            "pct_nonresponse": round(100 * missing[name].mean(), 2),
            "single_feature_auc": round(oof_level_auc(raw[name], y, fold), 4),
            "target_fixing_rows": int(pure.sum()),
            "identical_to": duplicate_of.get(name, ""),
            "coarsening_of": " ".join(coarsening_of.get(name, [])[:4]),
        })
    profile = pd.DataFrame(rows)
    profile.to_csv(OUT / "01_feature_profile.csv", index=False, encoding="utf-8-sig")

    pd.set_option("display.width", 220); pd.set_option("display.max_rows", 200)
    print("\n== single-feature association (out-of-fold level rate AUC)")
    print(profile.single_feature_auc.describe().round(4).to_string())
    print("top 10:", profile.nlargest(10, "single_feature_auc")[["column", "single_feature_auc"]].to_dict("records"))
    print("features with a level (n>=30) that fixes the target:", int((profile.target_fixing_rows > 0).sum()))
    rho = spearmanr(profile.file_position, profile.single_feature_auc)
    print(f"file position vs association: Spearman {rho.statistic:.3f}")
    for name in DESIGN:
        print(f"design variable {name}: AUC {oof_level_auc(pd.qcut(raw[name], 20, duplicates='drop').cat.codes if raw[name].nunique() > 60 else raw[name], y, fold):.4f}")

    print("\n== types"); print(profile.proposed_type.value_counts().to_string())
    unique = profile[profile.identical_to == ""]
    print(f"\n== redundancy: {int((profile.identical_to != '').sum())} identical copies, "
          f"{len(unique)} unique, {int((unique.coarsening_of != '').sum())} of those are coarsenings of a finer column, "
          f"{int((unique.coarsening_of == '').sum())} unique and not derivable")
    print(profile[profile.identical_to != ""][["column", "identical_to"]].to_string(index=False))

    cells = values.size
    print(f"\n== missingness over {cells} feature cells")
    print(f"skip (95/96) {structural.to_numpy().sum()} = {structural.to_numpy().mean():.3%}; "
          f"nonresponse (99) {missing.to_numpy().sum()} = {missing.to_numpy().mean():.3%}")
    print("columns with a skip code:", {c: int(structural[c].sum()) for c in features if structural[c].any()})
    per_row = missing.sum(axis=1)
    print("rows by number of nonresponse cells:", pd.cut(per_row, [-1, 0, 1, 2, 5, 10, 20, 50, 200]).value_counts().sort_index().to_dict())
    print(f"rows with no nonresponse: {int((per_row == 0).sum())} ({(per_row == 0).mean():.2%}); "
          f"no nonresponse and no skip: {int(((per_row == 0) & (structural.sum(axis=1) == 0)).sum())}")
    print("nonresponse share per column:", missing.mean().mul(100).describe().round(3).to_dict())
    print("worst columns:", missing.mean().mul(100).nlargest(8).round(2).to_dict())
    print(f"nonresponse count vs target AUC {roc_auc_score(y, -per_row):.4f}; "
          f"target rate: complete rows {y[per_row == 0].mean():.3f}, rows with nonresponse {y[per_row > 0].mean():.3f}, "
          f"rows with 10+ {y[per_row >= 10].mean():.3f}")
    unique_cols = unique.column.tolist()
    per_row_unique = missing[unique_cols].sum(axis=1)
    print(f"on the {len(unique_cols)} unique columns: nonresponse {missing[unique_cols].to_numpy().mean():.3%}, "
          f"complete rows {(per_row_unique == 0).mean():.2%}")

    print("\n== multivariate ceiling (HistGradientBoosting on raw codes, team folds)")
    splits = [(np.where(fold != k)[0], np.where(fold == k)[0]) for k in range(5)]
    for label, columns in (("150 candidate features", features), ("unique features", unique_cols),
                           ("design variables only", list(DESIGN))):
        p = cross_val_predict(HistGradientBoostingClassifier(random_state=464), raw[columns], y,
                              cv=splits, method="predict_proba")[:, 1]
        print(f"{label} ({len(columns)}): AUC {roc_auc_score(y, p):.4f}, accuracy {accuracy_score(y, p > 0.5):.4f}")
    print(f"majority-class accuracy {max(y.mean(), 1 - y.mean()):.4f}")


if __name__ == "__main__":
    main()
