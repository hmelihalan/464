"""Rebuild the tables in contract/.

    python map_strict_values.py
    python -m flourish.build_contract

The first command writes the column descriptions used as English labels.
"""

from __future__ import annotations

import pandas as pd
from sklearn.model_selection import StratifiedKFold

from build_strict_feature_manifest import DATA, TARGET, build
from flourish import CONTRACT, ROOT


DESCRIPTIONS = ROOT / "data/strict_2023/column_summary.csv"
# map_strict_values.py gives no description for these three columns.
OWN_LABELS = {
    "child_id": "Row number assigned by the dataset authors",
    "flourishing_all4": "Flourishing: all four items answered always or usually",
    "FWC": "Selected Child Weight (Operational)",
}


def make_folds(y: pd.Series, seed: int) -> pd.Series:
    """Return the held-out fold (0-4) of every row under the contract's split rule."""
    folds = pd.Series(0, index=y.index, name="fold")
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    for number, (_, held_out) in enumerate(splitter.split(y, y)):
        folds.iloc[held_out] = number
    return folds


def make_labels() -> pd.DataFrame:
    """Return one English label per column of the strict extract."""
    if not DESCRIPTIONS.exists():
        raise SystemExit(f"{DESCRIPTIONS.relative_to(ROOT)} is missing. Run map_strict_values.py first.")
    described = pd.read_csv(DESCRIPTIONS, dtype="string", keep_default_na=False)
    labels = described["column"].map(OWN_LABELS).fillna(described["description"])
    if labels.eq("").any():
        raise ValueError(f"No label for {described['column'][labels.eq('')].tolist()}")
    return pd.DataFrame({"column": described["column"], "label_en": labels})


def main() -> None:
    manifest = build()  # also checks the SHA-256 of the strict extract
    raw = pd.read_csv(DATA, usecols=["child_id", TARGET])
    tables = {
        "feature_manifest.csv": manifest,
        "folds_seed464.csv": pd.DataFrame({"child_id": raw["child_id"], "fold": make_folds(raw[TARGET], 464)}),
        "feature_labels.csv": make_labels(),
    }
    CONTRACT.mkdir(exist_ok=True)
    for name, table in tables.items():
        table.to_csv(CONTRACT / name, index=False, encoding="utf-8", lineterminator="\n")
        print(f"Wrote {len(table)} rows to contract/{name}")


if __name__ == "__main__":
    main()
