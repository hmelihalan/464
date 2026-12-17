"""V2-5. What the revised data says: skip logic, nonresponse pattern, feature blocks, dose-response.

Descriptive only. The target is used to describe features, never to fit a
preprocessing step. Writes research/v2/out/05_feature_blocks.csv and
05_dose_response.csv.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import cross_val_predict

from data import OUT, TARGET, feature_columns, fold_vector, load_raw, redundancy, status_frames, type_map

pd.set_option("display.width", 230); pd.set_option("display.max_rows", 300); pd.set_option("display.max_colwidth", 90)


def main() -> None:
    raw = load_raw()
    y = raw[TARGET].to_numpy()
    all_features = feature_columns(raw)
    duplicate_of, _ = redundancy(raw, all_features)
    features = [c for c in all_features if c not in duplicate_of]
    values, structural, missing = status_frames(raw, features)

    print("== 1. design: unweighted vs weighted target share")
    w = raw["FWC"].to_numpy()
    print(f"unweighted {y.mean():.4f}; weighted by FWC {np.average(y, weights=w):.4f}; "
          f"weight range {w.min():.1f}-{w.max():.1f}, effective sample size {(w.sum() ** 2) / (w ** 2).sum():.0f}")
    by_state = raw.groupby("FIPSST")[TARGET].agg(["size", "mean"])
    print(f"states {len(by_state)}; rows per state {by_state['size'].min()}-{by_state['size'].max()}; "
          f"state target share {by_state['mean'].min():.3f}-{by_state['mean'].max():.3f}")
    print("STRATUM:", raw.groupby("STRATUM")[TARGET].agg(["size", "mean"]).round(3).to_dict("index"))

    print("\n== 2. skip-code logic")
    a2 = raw["A2_MENTHEALTH"] == 95
    print("A2_MENTHEALTH=95 (no second adult):", int(a2.sum()))
    for name in ("MotherMH_23", "MotherHSt_23", "FatherMH_23", "FatherHSt_23"):
        print(f"  {name}=95: {int((raw[name] == 95).sum())}; among A2 absent {int(((raw[name] == 95) & a2).sum())}")
    print("  mother 95 and father 95 together:", int(((raw.MotherMH_23 == 95) & (raw.FatherMH_23 == 95)).sum()),
          "| MotherMH 95 == MotherHSt 95:", bool(((raw.MotherMH_23 == 95) == (raw.MotherHSt_23 == 95)).all()),
          "| FatherMH 95 == FatherHSt 95:", bool(((raw.FatherMH_23 == 95) == (raw.FatherHSt_23 == 95)).all()))
    same = ((raw.RaiseConc_23 == 95) == (raw.BestChoice_23 == 95)) & ((raw.RaiseConc_23 == 95) == (raw.DiscussOpt_23 == 95))
    print("RaiseConc/BestChoice/DiscussOpt 95 on the same rows:", bool(same.all()),
          "| value 0 on the same rows:", bool(((raw.RaiseConc_23 == 0) == (raw.BestChoice_23 == 0)).all()))
    print("  DrCommR_23 by RaiseConc_23 code:"); print(pd.crosstab(raw.RaiseConc_23, raw.DrCommR_23).to_string())
    print("ASDDrType_23=96 vs AutismInd_23:"); print(pd.crosstab(raw.ASDDrType_23, raw.AutismInd_23).to_string())
    print("target share where the skip applies vs not:")
    for name in ("A2_MENTHEALTH", "MotherMH_23", "FatherMH_23", "RaiseConc_23"):
        flag = raw[name] == 95
        print(f"  {name}: skip {y[flag].mean():.3f} (n={int(flag.sum())}), answered {y[~flag].mean():.3f}")

    print("\n== 3. nonresponse pattern")
    share = missing.mean().sort_values(ascending=False)
    order = {c: i for i, c in enumerate(raw.columns)}
    per_row = missing.sum(axis=1)
    print("rows by nonresponse count:", pd.cut(per_row, [-1, 0, 2, 5, 10, 20, 132]).value_counts().sort_index().to_dict())
    heavy = per_row >= 10
    print(f"rows with 10+ nonresponse cells: {int(heavy.sum())}; they hold {missing[heavy].to_numpy().sum() / missing.to_numpy().sum():.1%} of all nonresponse")
    print("columns most often missing among those heavy rows:", missing[heavy].mean().nlargest(12).round(2).to_dict())
    print("columns most often missing among the other rows:", missing[~heavy].mean().nlargest(8).round(4).to_dict())
    corr = missing.loc[:, missing.sum() > 150].astype(float).corr()
    pairs = corr.where(np.triu(np.ones(corr.shape, bool), 1)).stack().sort_values(ascending=False)
    print("strongest co-missing pairs:", pairs.head(10).round(2).to_dict())
    print(f"share of column pairs with co-missing correlation > 0.5: {(pairs > 0.5).mean():.3f}")
    print("target share by nonresponse count:", pd.Series(y).groupby(pd.cut(per_row, [-1, 0, 2, 5, 10, 20, 132]).to_numpy()).mean().round(3).to_dict())

    print("\n== 4. feature blocks (average-linkage clustering on 1 - |Spearman|, cut at 0.6)")
    filled = values.fillna(values.median())
    rho = filled.rank().corr().abs().to_numpy().copy()
    np.fill_diagonal(rho, 1.0)
    tree = linkage(squareform(1 - rho, checks=False), method="average")
    block = pd.Series(fcluster(tree, t=0.6, criterion="distance"), index=features)
    profile = pd.read_csv(OUT / "01_feature_profile.csv").set_index("column")
    sizes = block.value_counts()
    table = []
    for b in sizes.index:
        members = block.index[block == b].tolist()
        best = profile.single_feature_auc[members].idxmax()
        table.append({"block": b, "n": len(members), "best_feature": best,
                      "best_auc": profile.single_feature_auc[best], "members": " ".join(members)})
    blocks = pd.DataFrame(table).sort_values("best_auc", ascending=False)
    blocks.to_csv(OUT / "05_feature_blocks.csv", index=False)
    print(f"{len(blocks)} blocks from {len(features)} unique features; {int((blocks.n == 1).sum())} singletons")
    print(blocks[blocks.n > 1].to_string(index=False))
    upper = rho[np.triu_indices_from(rho, 1)]
    print(f"pairs with |rho| > 0.9: {(upper > 0.9).sum()}, > 0.7: {(upper > 0.7).sum()}, of {upper.size}")

    print("\n== 5. dose-response of the leading feature in each strong block (target share per level)")
    rows = []
    for name in blocks[blocks.best_auc >= 0.60].best_feature.tolist():
        table = raw.groupby(name)[TARGET].agg(["size", "mean"])
        for level, record in table.iterrows():
            rows.append({"feature": name, "level": level, "n": int(record["size"]), "target_share": round(record["mean"], 3)})
        print(f"{name:20s}", " | ".join(f"{int(l)}: {r['mean']:.2f} (n={int(r['size'])})" for l, r in table.iterrows()))
    pd.DataFrame(rows).to_csv(OUT / "05_dose_response.csv", index=False)

    print("\n== 6. how much each block adds (HistGradientBoosting, team folds)")
    fold = fold_vector(y)
    splits = [(np.where(fold != k)[0], np.where(fold == k)[0]) for k in range(5)]

    def auc(columns: list[str]) -> float:
        p = cross_val_predict(HistGradientBoostingClassifier(random_state=464), raw[columns], y, cv=splits, method="predict_proba")[:, 1]
        return roc_auc_score(y, p)

    full = auc(features)
    print(f"all {len(features)} unique features: {full:.4f}")
    for _, record in blocks[blocks.n >= 3].iterrows():
        members = record.members.split()
        rest = [c for c in features if c not in members]
        print(f"block led by {record.best_feature:18s} (n={len(members):2d}): alone {auc(members):.4f}, all others without it {auc(rest):.4f} (drop {full - auc(rest):+.4f})")
    leaders = blocks.best_feature.tolist()
    print(f"one leader per block ({len(leaders)} features): {auc(leaders):.4f}")
    top = profile.loc[features].single_feature_auc.sort_values(ascending=False)
    for k in (5, 10, 20, 40, 80):
        print(f"top {k} by single-feature AUC (selected on all rows, optimistic): {auc(top.index[:k].tolist()):.4f}")


if __name__ == "__main__":
    main()
