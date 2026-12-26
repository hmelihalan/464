"""A4: how much does each single preprocessing decision change the results?

    python -m track_a_data.code.effects            finished runs are reused
    python -m track_a_data.code.effects --fresh    repeats all 60 runs

S0, S2 and S3 each differ from S1 in one decision (contract/DECISIONS.md,
section 2). The two strategies of a comparison are scored on the same folds, so
their difference is not blurred by the variation between folds. Five seeds
change the folds and the fill values of S3 and show how much a difference moves
by chance.
"""

from __future__ import annotations

import argparse
import itertools
import json

import pandas as pd

from flourish import ROOT
from flourish.data import load_folds
from track_a_data.code import common, runs
from track_a_data.code.runs import CLASSIFIERS, SEEDS


CONTRASTS = ("S0_to_S1", "S1_to_S2", "S1_to_S3")
# contract/DECISIONS.md, section 2: AUC and CA may differ by this much between computers.
TOLERANCE = 0.001


def contrast_table(metrics: pd.DataFrame) -> pd.DataFrame:
    """Return the mean paired difference per contrast, classifier and seed (45 rows).

    delta is the second strategy minus the first, averaged over the same five folds.
    """
    values = metrics.set_index(["strategy", "classifier", "seed", "fold"])[["auc", "ca"]]
    rows = []
    for contrast in CONTRASTS:
        first, second = contrast.split("_to_")
        delta = (values.loc[second] - values.loc[first]).groupby(["classifier", "seed"]).mean()
        for classifier, seed in itertools.product(CLASSIFIERS, SEEDS):
            row = delta.loc[(classifier, seed)]
            rows.append({"contrast": contrast, "classifier": classifier, "seed": seed,
                         "delta_auc": round(row["auc"], 8), "delta_ca": round(row["ca"], 8)})
    return pd.DataFrame(rows)


def spread(values: pd.Series) -> tuple[float, float, int]:
    """Return the mean, the SD and the number of seeds that agree on the sign."""
    same_sign = int(max(values.gt(0).sum(), values.lt(0).sum()))
    return round(values.mean(), 8), round(values.std(ddof=1), 8), same_sign


def _verdict(mean: float, sd: float, same_sign: int) -> str:
    """Classify a difference.

    The first rule was fixed before the runs: the mean must exceed its SD over
    the five seeds, and all seeds must agree on the sign. The paired SDs turned
    out so small that differences of 0.0003 passed it. The size limit was added
    after that and only makes the verdict stricter.
    """
    if abs(mean) <= sd or same_sign < len(SEEDS):
        return "no measurable effect"
    return "effect" if abs(mean) >= TOLERANCE else "too small"


def summarise(effects: pd.DataFrame) -> pd.DataFrame:
    """Return the mean difference, its SD over the seeds and the verdict (Table 5, 9 rows)."""
    children = len(load_folds())
    rows = []
    for (contrast, classifier), part in effects.groupby(["contrast", "classifier"], sort=False):
        row = {"contrast": contrast, "classifier": classifier}
        for metric in ("auc", "ca"):
            mean, sd, same_sign = spread(part[f"delta_{metric}"])
            row |= {f"mean_delta_{metric}": mean, f"sd_delta_{metric}": sd,
                    f"seeds_with_same_sign_{metric}": same_sign,
                    f"verdict_{metric}": _verdict(mean, sd, same_sign)}
        rows.append(row | {"mean_delta_children": round(row["mean_delta_ca"] * children)})
    return pd.DataFrame(rows)


def classifier_gap(metrics: pd.DataFrame) -> pd.DataFrame:
    """Return LogReg minus HistGB per strategy: does the better of the two depend on the strategy?"""
    values = metrics.set_index(["classifier", "strategy", "seed", "fold"])[["auc", "ca"]]
    gaps = (values.loc["LogReg"] - values.loc["HistGB"]).groupby(["strategy", "seed"]).mean()
    rows = []
    for strategy, part in gaps.groupby("strategy"):
        row = {"strategy": strategy}
        for metric in ("auc", "ca"):
            row |= dict(zip((f"mean_gap_{metric}", f"sd_gap_{metric}", f"seeds_with_same_sign_{metric}"),
                            spread(part[metric])))
        rows.append(row)
    return pd.DataFrame(rows)


def context(metrics: pd.DataFrame, summary: pd.DataFrame) -> dict:
    """Return the figures that the report needs to put Table 5 into perspective.

    The missing-value contrasts are S1_to_S2 and S1_to_S3. fold_sd_auc is the SD
    of AUC over the five folds, averaged over strategies and seeds.
    """
    na = summary[summary["contrast"].ne("S0_to_S1")]
    fold_sd = metrics.groupby(["classifier", "strategy", "seed"])["auc"].std(ddof=1).groupby("classifier").mean()
    return {
        "na_contrasts": len(na),
        "largest_na_delta_auc": float(na["mean_delta_auc"].abs().max()),
        "largest_na_delta_ca": float(na["mean_delta_ca"].abs().max()),
        "na_contrasts_with_effect": {
            metric: int(na[f"verdict_{metric}"].eq("effect").sum()) for metric in ("auc", "ca")},
        "na_contrasts_with_consistent_sign_auc": int(na["seeds_with_same_sign_auc"].eq(len(SEEDS)).sum()),
        "fold_sd_auc": {classifier: round(float(fold_sd[classifier]), 6) for classifier in CLASSIFIERS},
    }


def print_contrasts(summary: pd.DataFrame) -> None:
    for metric in ("auc", "ca"):
        print(f"\nChange in {metric.upper()}, second strategy minus first, {len(SEEDS)} seeds")
        short = {f"mean_delta_{metric}": "mean", f"sd_delta_{metric}": "SD",
                 f"seeds_with_same_sign_{metric}": "same sign", f"verdict_{metric}": "verdict"}
        print(summary[["contrast", "classifier", *short]].rename(columns=short).to_string(
            index=False, formatters={"mean": "{:+.4f}".format, "SD": "{:.4f}".format}))


def main(fresh: bool = False) -> None:
    metrics = runs.run_all(deleted=0, fresh=fresh)
    common.write_table(metrics, "strategy_fold_metrics.csv")
    effects = contrast_table(metrics)
    common.write_table(effects, "strategy_effects.csv")
    summary = summarise(effects)
    common.write_table(summary, "strategy_effects_summary.csv")
    gap = classifier_gap(metrics)
    common.write_table(gap, "classifier_gap.csv")
    path = common.RESULTS / "strategy_effects_context.json"
    path.write_text(json.dumps(context(metrics, summary), indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {path.relative_to(ROOT).as_posix()}")
    print_contrasts(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare the strategies on the same folds.")
    parser.add_argument("--fresh", action="store_true", help="repeat all 60 cross-validation runs")
    main(parser.parse_args().fresh)
