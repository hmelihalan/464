"""Summarise the strategy probe: effect sizes against fold noise, and error overlap (E3 preview)."""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd

from common import OUT, load_raw

MEETING = ["M_S1_naive", "M_S2_structural", "M_S3_knn"]
TEAM = ["T_median_mode", "T_mean_constant", "T_knn_mode"]


def main() -> None:
    pd.set_option("display.width", 250)
    scores = pd.read_csv(OUT / "03_strategy_scores.csv")
    print(f"repeats available: {scores.repeat.nunique()}")
    for metric in ("auc", "accuracy", "f1"):
        mean = scores.pivot_table(index="strategy", columns="classifier", values=metric, aggfunc="mean", sort=False)
        sd = scores.pivot_table(index="strategy", columns="classifier", values=metric, aggfunc="std", sort=False)
        print(f"\n== {metric}: mean over repeats (sd across fold seeds)")
        print((mean.round(4).astype(str) + " (" + sd.round(4).astype(str) + ")").to_string())
    print("\n== paired AUC difference against B0_typed_baseline (mean, sd over repeats, share of repeats > 0)")
    wide = scores.pivot_table(index=["repeat", "classifier"], columns="strategy", values="auc")
    diff = wide.sub(wide["B0_typed_baseline"], axis=0).drop(columns="B0_typed_baseline")
    rows = []
    for clf, part in diff.groupby(level="classifier"):
        for name in part.columns:
            d = part[name]
            rows.append({"classifier": clf, "strategy": name, "mean_diff": d.mean(), "sd": d.std(),
                         "share_positive": (d > 0).mean()})
    table = pd.DataFrame(rows).pivot(index="strategy", columns="classifier", values=["mean_diff", "sd", "share_positive"])
    print(table.round(4).to_string())
    # Like-for-like spread: standard deviation across strategies (fold seed fixed)
    # against standard deviation across fold seeds (strategy fixed).
    between = scores.groupby(["classifier", "repeat"]).auc.std().groupby("classifier").mean()
    noise = scores.groupby(["classifier", "strategy"]).auc.std().groupby("classifier").mean()
    print("\nmean AUC sd across the 15 strategies within one fold seed:", between.round(4).to_dict())
    print("mean AUC sd of one strategy across fold seeds:           ", noise.round(4).to_dict())

    oof = pd.read_csv(OUT / "03_oof_seed464.csv")
    y = oof.y.to_numpy()
    raw = load_raw()
    print("\n== error overlap on the team folds (seed 464)")
    for clf in ("logreg", "rf", "knn"):
        wrong = {c.split("|")[0]: ((oof[c] >= 0.5).astype(int) != y).to_numpy() for c in oof.columns if c.endswith("|" + clf)}
        rates = pd.Series({k: v.mean() for k, v in wrong.items()})
        jac = [(a, b, (wrong[a] & wrong[b]).sum() / (wrong[a] | wrong[b]).sum()) for a, b in combinations(wrong, 2)]
        jac = pd.DataFrame(jac, columns=["a", "b", "jaccard"])
        print(f"\n[{clf}] error rate min {rates.min():.3f} max {rates.max():.3f}; "
              f"pairwise error-set Jaccard min {jac.jaccard.min():.3f} mean {jac.jaccard.mean():.3f} max {jac.jaccard.max():.3f}")
        for label, trio in (("meeting S1/S2/S3", MEETING), ("team draft trio", TEAM)):
            stack = np.vstack([wrong[t] for t in trio])
            all3, any3 = stack.all(axis=0), stack.any(axis=0)
            independent = np.prod([wrong[t].mean() for t in trio])
            print(f"  {label}: wrong in all three {all3.sum()} ({all3.mean():.1%}); wrong in at least one {any3.sum()} "
                  f"({any3.mean():.1%}); expected under independence {independent:.1%}")
            if clf == "rf":
                frame = pd.DataFrame({"always_wrong": all3, "form": raw.FORMTYPE, "y": y,
                                      "ASDDrType_23": raw.ASDDrType_23})
                print("    always-wrong rate by form:", frame.groupby("form").always_wrong.mean().round(3).to_dict())
                print("    always-wrong rate by true class:", frame.groupby("y").always_wrong.mean().round(3).to_dict())
                print("    always-wrong rate by excluded ASDDrType_23:",
                      frame.groupby("ASDDrType_23").always_wrong.mean().round(3).to_dict())
        everything = np.vstack(list(wrong.values()))
        print(f"  wrong under all {len(wrong)} strategies: {everything.all(axis=0).sum()} "
              f"({everything.all(axis=0).mean():.1%}); never wrong: {(~everything.any(axis=0)).sum()}")


if __name__ == "__main__":
    main()
