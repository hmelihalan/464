"""Reproduce three facts about the strict extract that affect preprocessing.

1. Target rule. The four source items were removed from the strict file, so the
   target cannot be recomputed there. Rows of the original extract that match a
   strict row on every shared column still carry the items and test the rule.
2. Strategies. Whether the draft strategies in nsch_preprocess.py still differ.
3. ASDDrType_23. Whether the reason for its quarantine still holds.

The script reads both raw files and writes nothing. It stops with an error if
the target rule does not hold.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedKFold

from nsch_preprocess import CONTINUOUS, STRATEGIES, TARGET, make_preprocessor, prepare_dataset


ORIGINAL = Path("data/raw/nsch_2023_ml_ready_full.csv")
STRICT = Path("data/raw/nsch_2023_ml_ready_strict.csv")
TARGET_ITEMS = ["K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R"]
ALWAYS_OR_USUALLY = ["1", "2"]


def check_target(original: pd.DataFrame, strict: pd.DataFrame) -> dict:
    """Compare the strict target with the four items on rows found in both files."""
    shared = [c for c in strict if c in original and c not in {"child_id", TARGET}]
    if strict.duplicated(shared).any() or original.duplicated(shared).any():
        raise ValueError("Shared columns do not identify a row; linking would be ambiguous")
    linked = original[shared + TARGET_ITEMS + [TARGET]].merge(
        strict[shared + [TARGET]], on=shared, suffixes=("_original", "_strict"))
    if linked.empty:
        raise ValueError("No row of the original extract was found in the strict extract")
    rule = linked[TARGET_ITEMS].isin(ALWAYS_OR_USUALLY).all(axis=1).astype(int).astype(str)
    exceptions = int(rule.ne(linked[f"{TARGET}_strict"]).sum())
    if exceptions:
        raise ValueError(f"{exceptions} of {len(linked)} linked rows break the target rule")
    return {
        "linking_columns": len(shared),
        "linked_rows": len(linked),
        "rows_following_rule": len(linked) - exceptions,
        "rows_where_original_target_differs": int(
            linked[f"{TARGET}_original"].ne(linked[f"{TARGET}_strict"]).sum()),
    }


def check_strategies(strict: pd.DataFrame) -> dict:
    """Count held-out cells that differ between each pair of draft strategies."""
    X, y, _ = prepare_dataset(strict)
    differing = {}
    shapes_differ = set()
    for train, test in StratifiedKFold(n_splits=5, shuffle=True, random_state=464).split(X, y):
        output = {name: make_preprocessor(X, name).fit(X.iloc[train]).transform(X.iloc[test]).tocsr()
                  for name in STRATEGIES}
        for i, first in enumerate(STRATEGIES):
            for second in STRATEGIES[i + 1:]:
                pair = f"{first} vs {second}"
                if output[first].shape != output[second].shape:
                    shapes_differ.add(pair)
                else:
                    differing[pair] = differing.get(pair, 0) + int((output[first] != output[second]).nnz)
    return {
        "features": X.shape[1],
        "continuous_features": sum(c in CONTINUOUS for c in X),
        "differing_cells_over_five_folds": differing,
        "different_feature_count": sorted(shapes_differ),
    }


def check_quarantine(original: pd.DataFrame, strict: pd.DataFrame) -> dict:
    """Return the positive-class share per ASDDrType_23 code in both files."""
    def share(frame: pd.DataFrame) -> dict:
        grouped = frame[TARGET].astype(int).groupby(frame["ASDDrType_23"].astype(int))
        return {str(code): {"rows": int(part.size), "positive_share": round(float(part.mean()), 3)}
                for code, part in grouped}
    return {"original": share(original), "strict": share(strict)}


def main() -> None:
    original = pd.read_csv(ORIGINAL, dtype="string", keep_default_na=False)
    strict = pd.read_csv(STRICT, dtype="string", keep_default_na=False)
    result = {
        "target": check_target(original, strict),
        "strategies": check_strategies(pd.read_csv(STRICT, low_memory=False)),
        "ASDDrType_23": check_quarantine(original, strict),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
