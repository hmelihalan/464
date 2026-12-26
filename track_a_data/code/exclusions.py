"""A2: which columns are not predictors, why, and whether a kept feature leaks the target.

    python -m track_a_data.code.exclusions
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from build_strict_feature_manifest import TARGET
from flourish.data import FEATURES, load_folds
from track_a_data.code.common import na_causes, read_manifest, read_raw, write_table


REASONS = {
    TARGET: "Target. It is used unchanged and never enters the predictors.",
    "child_id": "Row number without meaning for the child. It is used only to join tables.",
    "FWC": "Survey weight. The assignment excludes it.",
    "STRATUM": "Sampling stratum. The assignment excludes it.",
    "FIPSST": "State code of the sampling design. The assignment excludes it.",
    "ASDDrType_23": "{share:.1%} of its cells are NA, above the 90% limit. "
                    "It is defined only for children with an autism diagnosis.",
}
# The assignment lists these items. The authors removed them before publishing the file.
ABSENT_ITEMS = {
    "K6Q71_R": "Target item (interest and curiosity in learning new things).",
    "K7Q84_R": "Target item (works to finish tasks that are started).",
    "K7Q85_R": "Target item (stays calm and in control when faced with a challenge).",
    "K7Q82_R": "Target item (cares about doing well in school).",
    "K7Q83_R": "School engagement item next to the target items (does all required homework).",
}
# Arcos-Argudo et al. 2026, Sect. 2.3: further flourishing variables that they removed.
REMOVED_BY_AUTHORS = (
    "flrsh6to17ct", "flourish6mto17_23", "flrish6to17_23", "nomFlrish6to17_23", "resil6to17_23",
    "curious6to17_23", "finishes_23", "cares_23", "SchlEngage_23", "homework_23",
    "flrsh0to5ct", "flrish0to5_23", "nomFlrish6mto5_23",
)
SMALLEST_LEVEL = 30


def build() -> pd.DataFrame:
    """Return the 24 columns that are not features and the 5 listed items that the file lacks."""
    manifest = read_manifest()
    rows = []
    for name, entry in manifest[manifest["proposed_action"].ne("include_candidate")].iterrows():
        kept = entry["representative"]
        if kept:
            reason = f"Exact duplicate: equals {kept} for every child."
        else:
            reason = REASONS[name].format(share=na_causes(name).any(axis=1).mean())
        rows.append({"column": name, "in_file": "yes", "reason": reason, "representative": kept})
    rows += [{"column": name, "in_file": "no", "reason": reason, "representative": ""}
             for name, reason in ABSENT_ITEMS.items()]
    return pd.DataFrame(rows)


@lru_cache(maxsize=1)
def screen_features() -> pd.DataFrame:
    """Measure how much each feature says about the target on its own.

    A child's score is the target rate of its answer among the training
    children, on the contract folds. The raw codes are used, so a skip or
    nonresponse code counts as an answer too. lowest_rate and highest_rate are
    the extreme target rates among the answers of at least 30 children. Do not
    modify the result.
    """
    raw = read_raw()
    y = raw[TARGET].astype(int)
    folds = load_folds().to_numpy()
    rows = []
    for name in FEATURES:
        score = np.empty(len(y))
        for fold in range(5):
            train = folds != fold
            rate = y[train].groupby(raw.loc[train, name]).mean()
            score[~train] = raw.loc[~train, name].map(rate).astype(float).fillna(y[train].mean())
        levels = y.groupby(raw[name]).agg(["mean", "size"])
        large = levels.loc[levels["size"].ge(SMALLEST_LEVEL), "mean"]
        rows.append({
            "column": name, "auc": round(roc_auc_score(y, score), 6), "levels": len(levels),
            "levels_tested": len(large), "lowest_rate": round(large.min(), 6), "highest_rate": round(large.max(), 6),
        })
    return pd.DataFrame(rows)


def main() -> None:
    table = build()
    write_table(table, "exclusions.csv")
    in_file = table["in_file"].eq("yes")
    print(f"\n{len(FEATURES)} features + {in_file.sum()} excluded columns = {read_raw().shape[1]} columns in the file")
    print(f"Items of the assignment that the file does not contain: {', '.join(table.loc[~in_file, 'column'])}\n")
    screening = screen_features()
    write_table(screening, "feature_screening.csv")
    print("\nStrongest features when each one is used alone (out of fold):")
    print(screening.nlargest(5, "auc").to_string(index=False, float_format="{:.3f}".format))


if __name__ == "__main__":
    main()
