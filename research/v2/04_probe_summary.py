"""V2-4. Summary of a strategy probe run: score spread and child-level agreement.

usage: 04_probe_summary.py [tag]   (tag: natural, mcar20, ...)
"""

from __future__ import annotations

import sys
from itertools import combinations

import numpy as np
import pandas as pd

from data import OUT

TAG = sys.argv[1] if len(sys.argv) > 1 else "natural"
BASE = "B0_typed_baseline"
MEETING = ["M_S1_naive", "M_S2_structural", "M_S3_knn"]


def main() -> None:
    scores = pd.read_csv(OUT / f"02_strategy_scores_{TAG}.csv")
    oof = pd.read_csv(OUT / f"02_oof_seed464_{TAG}.csv")
    y = oof["y"].to_numpy()
    pd.set_option("display.width", 220)
    print(f"== {TAG}: mean over {scores.repeat.nunique()} repeat(s)")
    print(scores.pivot_table(index="strategy", columns="classifier", values=["auc", "accuracy"], sort=False).round(4).to_string())
    wide = scores.pivot_table(index=["repeat", "strategy"], columns="classifier", values="auc")
    print("\n== AUC difference from the typed baseline (mean over repeats)")
    print((wide - wide.xs(BASE, level="strategy")).groupby("strategy", sort=False).mean().round(4).to_string())
    print("\nAUC range across the 12 strategies:", (wide.groupby("strategy").mean().max() - wide.groupby("strategy").mean().min()).round(4).to_dict())
    if scores.repeat.nunique() > 1:
        print("sd across fold seeds (mean over strategies):", wide.groupby("strategy").std().mean().round(4).to_dict())

    print("\n== child-level agreement on seed 464 (threshold 0.5)")
    for clf in ("logreg", "rf", "knn"):
        wrong = {c.split("|")[0]: (oof[c].to_numpy() >= 0.5).astype(int) != y for c in oof.columns if c.endswith("|" + clf)}
        jac = [(wrong[a] & wrong[b]).sum() / (wrong[a] | wrong[b]).sum() for a, b in combinations(wrong, 2)]
        flips = [(wrong[a] != wrong[b]).sum() for a, b in combinations(wrong, 2)]
        always = np.logical_and.reduce(list(wrong.values())).sum()
        ever = np.logical_or.reduce(list(wrong.values())).sum()
        trio = np.logical_and.reduce([wrong[m] for m in MEETING]).sum()
        print(f"{clf:7s} errors per strategy {min(w.sum() for w in wrong.values())}-{max(w.sum() for w in wrong.values())}; "
              f"error-set Jaccard min/mean {min(jac):.3f}/{np.mean(jac):.3f}; children flipping between two strategies "
              f"{min(flips)}-{max(flips)}; wrong under all 12: {always}; wrong under at least one: {ever}; "
              f"wrong under the meeting trio: {trio}")


if __name__ == "__main__":
    main()
