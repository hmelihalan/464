"""A5: do the preprocessing decisions matter more when many more answers are missing?

    python -m track_a_data.code.stress            finished runs are reused
    python -m track_a_data.code.stress --fresh    repeats all 60 runs

A4 is repeated on data in which each answer of a child was deleted with a
probability of 20%, whatever the answer was (missing completely at random). For
a given seed, every strategy and classifier gets the same gaps, in the training
folds and in the held-out fold alike.
"""

from __future__ import annotations

import argparse

import pandas as pd

from track_a_data.code import common, effects, runs


DELETED = 0.2


def change_table(before: pd.DataFrame, after: pd.DataFrame) -> pd.DataFrame:
    """Return the scores before and after the deletion and their mean difference (12 rows)."""
    cell, metrics = ["strategy", "classifier"], ["auc", "ca"]
    before, after = (table.set_index([*cell, "seed", "fold"])[metrics] for table in (before, after))
    delta = (after - before).groupby([*cell, "seed"], sort=False).mean()
    mean_before, mean_after = before.groupby(cell).mean(), after.groupby(cell).mean()
    rows = []
    for name, part in delta.groupby(cell, sort=False):
        row = dict(zip(cell, name))
        for metric in metrics:
            mean, sd, same_sign = effects.spread(part[metric])
            row |= {f"{metric}_before": round(mean_before.loc[name, metric], 8),
                    f"{metric}_after": round(mean_after.loc[name, metric], 8),
                    f"mean_delta_{metric}": mean, f"sd_delta_{metric}": sd,
                    f"seeds_with_same_sign_{metric}": same_sign}
        rows.append(row)
    return pd.DataFrame(rows)


def main(fresh: bool = False) -> None:
    before = pd.read_csv(common.RESULTS / "strategy_fold_metrics.csv")
    after = runs.run_all(deleted=DELETED, fresh=fresh)
    common.write_table(after, "stress_fold_metrics.csv")
    change = change_table(before, after)
    common.write_table(change, "stress_mcar20.csv")
    summary = effects.summarise(effects.contrast_table(after))
    common.write_table(summary, "stress_effects_summary.csv")
    print("\nMean scores over five seeds, before and after 20% of the answers are deleted")
    print(change[["strategy", "classifier", "auc_before", "auc_after", "ca_before", "ca_after"]].to_string(
        index=False, float_format="{:.4f}".format))
    effects.print_contrasts(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Repeat A4 with 20% of the answers deleted.")
    parser.add_argument("--fresh", action="store_true", help="repeat all 60 cross-validation runs")
    main(parser.parse_args().fresh)
