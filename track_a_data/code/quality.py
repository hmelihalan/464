"""A3: data quality, class balance and the feature blocks.

    python -m track_a_data.code.quality
"""

from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import pandas as pd

from build_strict_feature_manifest import DATA, EXPECTED_SHA256, TARGET
from flourish import ROOT
from flourish.data import FEATURES, load_folds
from track_a_data.code.common import (
    CAUSES, INPUTS, RESULTS, na_causes, read_manifest, read_raw, read_xy, write_table)
from track_a_data.code.dictionary import TYPES, code_meanings
from track_a_data.code.exclusions import REMOVED_BY_AUTHORS, SMALLEST_LEVEL, screen_features


# The research branch names five features after their exact duplicates (contract/DECISIONS.md, section 7).
RENAMED = {
    "CSHCN_23": "SC_CSHCN", "MakeFriend_23": "MAKEFRIEND", "bullied_23": "BULLIED_R",
    "ScreenTime_23": "SCREENTIME", "SchlMiss_23": "K7Q02R_R",
}
# The names match the predictor importance of Track B. Only block 17 differs: one of its two questions is about
# arranging care and not about care at home.
BLOCK_NAMES = {
    1: "Bedtime routine", 2: "Screen time", 3: "Parents' health", 4: "Family resilience",
    5: "Sharing ideas and parental coping", 6: "Parenting strain and arguing", 7: "Parenting stress (composite)",
    8: "Picky eating", 9: "Low interest in eating", 10: "Bullying", 11: "Frustration getting services",
    12: "Shared decisions with doctors", 13: "Care coordination", 14: "Learning, delay and special services",
    15: "Autism", 17: "Weekly hours of health care", 18: "Depression", 19: "Health conditions and care needs",
    20: "Difficulty making friends", 21: "School contacts about problems", 22: "Social and relational risks, ACEs",
    23: "Teeth condition", 24: "General health", 25: "School grades", 26: "Missed school days",
}
# Arcos-Argudo et al. 2026, Table 2. The records removed here are not in our file.
PUBLISHED_SAMPLE_FLOW = {
    "source": "Arcos-Argudo et al. 2026, Data 11(5):103, Table 2",
    "raw_nsch_2023_records": 55_162,
    "aged_6_to_17": 33_638,
    "valid_answers_to_all_four_items": 32_934,
    "removed_without_valid_answers": 33_638 - 32_934,
}


# Arcos-Argudo et al. 2026, Sect. 2.4: how they chose the 150 candidate predictors.
PUBLISHED_SELECTION = {
    "source": "Arcos-Argudo et al. 2026, Data 11(5):103, Sect. 2.4",
    "method": "mutual information with the target on the training partition",
    "candidate_predictors": 150,
    "children_used": 23_053,
    "children_held_out": 9_881,
}


# Values of the column evidence in the table of map_strict_values.py that name a document. The others, such as
# unverified, mark a code that needs a review.
DOCUMENTED = (
    "official_answer_option", "official_code_label", "official_general_code",
    "exact_duplicate_of_official_question", "dataset_authors_rule",
)


def feature_blocks() -> pd.DataFrame:
    """Return the correlation block of each feature, from the preprocessing research."""
    table = pd.read_csv(INPUTS / "feature_blocks.csv")
    rows = [
        {"block": row.block, "column": RENAMED.get(name, name)}
        for row in table.itertuples() for name in row.members.split()
    ]
    blocks = pd.DataFrame(rows)
    return blocks[blocks["column"].isin(FEATURES)].reset_index(drop=True)


@lru_cache(maxsize=1)
def na_by_feature() -> pd.DataFrame:
    """Return the NA cells of each feature by cause. Do not modify the result."""
    rows = []
    for name in FEATURES:
        causes = na_causes(name)
        rows.append({"column": name} | {cause: int(causes[cause].sum()) for cause in CAUSES}
                    | {"na_share": round(float(causes.any(axis=1).mean()), 6)})
    return pd.DataFrame(rows)


@lru_cache(maxsize=1)
def structural_na() -> pd.DataFrame:
    """Name the question that best reveals to whom a feature did not apply.

    Structural NA is a legitimate skip or a zero that means not applicable. The
    other features with structural NA are no candidates, because a strategy
    fills them at the same time. share_revealed is the share of all children
    that the raw codes of revealed_by sort correctly into applies and does not
    apply. Do not modify the result.
    """
    raw = read_raw()
    applies_not = {name: na_causes(name)[["legitimate_skip", "not_applicable"]].any(axis=1).to_numpy()
                   for name in FEATURES}
    codes = {name: pd.factorize(raw[name])[0] for name in FEATURES if not applies_not[name].any()}
    rows = []
    for name in FEATURES:
        if name in codes:
            continue
        # Each code is assigned to the larger of the two groups.
        correct = {other: np.bincount(2 * values + applies_not[name], minlength=2 * values.max() + 2)
                   .reshape(-1, 2).max(axis=1).sum() for other, values in codes.items()}
        best = max(correct, key=correct.get)
        rows.append({"column": name, "children": int(applies_not[name].sum()), "revealed_by": best,
                     "share_revealed": round(correct[best] / len(raw), 6)})
    return pd.DataFrame(rows)


def block_table() -> pd.DataFrame:
    """Return one row per block (Table 3), strongest single feature first."""
    blocks = feature_blocks().merge(na_by_feature(), on="column").merge(screen_features(), on="column")
    blocks["type"] = blocks["column"].map(read_manifest()["semantic_type"]).map(TYPES)
    children = len(read_raw())
    rows = []
    for number, part in blocks.groupby("block"):
        best = part.loc[part["auc"].idxmax()]
        na_cells = int(part[list(CAUSES)].sum().sum())
        types = part["type"].value_counts()
        rows.append({
            "block": BLOCK_NAMES[number], "features": len(part),
            "types": ", ".join(f"{types[kind]} {kind}" for kind in TYPES.values() if kind in types),
            "na_cells": na_cells, "na_share": round(na_cells / (len(part) * children), 6),
            "best_feature": best["column"], "best_auc": best["auc"], "members": " ".join(part["column"]),
        })
    return pd.DataFrame(rows).sort_values("best_auc", ascending=False, ignore_index=True)


def observed_codes(raw: pd.DataFrame) -> set[tuple[str, str]]:
    """Return every pair of column and code in the file. The row number and the weight have no codes."""
    coded = raw.drop(columns=["child_id", "FWC"])
    return {(name, value) for name in coded for value in coded[name].unique()}


def undocumented_codes(raw: pd.DataFrame, meanings: pd.DataFrame) -> set[tuple[str, str]]:
    """Return the observed pairs that no document explains.

    The table of meanings has a row for every observed code, so a row proves
    nothing. Its column evidence says where the meaning comes from.
    """
    known = meanings[meanings["evidence"].isin(DOCUMENTED)]
    return observed_codes(raw) - set(zip(known["column"], known["observed_value"]))


def build() -> dict:
    """Return the content of data_quality.json."""
    raw, manifest = read_raw(), read_manifest()
    X, y, child_id = read_xy()
    folds = load_folds()
    causes = na_by_feature()
    weight = pd.to_numeric(raw["FWC"])
    features = raw[FEATURES]
    na_cells = int(X.isna().sum().sum())
    by_cause = {cause: int(causes[cause].sum()) for cause in CAUSES}
    types = manifest.loc[FEATURES, "semantic_type"].map(TYPES).value_counts()
    structural = causes[["legitimate_skip", "not_applicable"]].any(axis=1)
    block_sizes = feature_blocks()["block"].value_counts()
    screening = screen_features().set_index("column")
    most_missing = causes.loc[causes["na_share"].idxmax()]
    never_special = by_cause_of("SpEdAge_23")
    return {
        "file": {
            "name": DATA.name, "sha256": EXPECTED_SHA256, "rows": raw.shape[0], "columns": raw.shape[1],
            "features": len(FEATURES), "other_columns": raw.shape[1] - len(FEATURES),
        },
        "published_sample_flow": PUBLISHED_SAMPLE_FLOW,
        "published_selection": PUBLISHED_SELECTION,
        "target": {
            "column": TARGET, "flourishing": int(y.sum()), "not_flourishing": int((1 - y).sum()),
            "flourishing_share": round(float(y.mean()), 6),
            "flourishing_share_weighted": round(float((y * weight).sum() / weight.sum()), 6),
            "per_fold": [
                {"fold": int(fold), "children": len(part), "flourishing": int(part.sum()),
                 "not_flourishing": int((1 - part).sum()), "flourishing_share": round(float(part.mean()), 6)}
                for fold, part in y.groupby(folds)
            ],
        },
        "identifier": {
            "column": "child_id", "unique_values": int(child_id.nunique()),
            "minimum": int(child_id.min()), "maximum": int(child_id.max()),
        },
        "duplicate_rows": {
            "all_columns": int(raw.duplicated().sum()),
            "ignoring_child_id": int(raw.drop(columns="child_id").duplicated().sum()),
            "same_answers_to_all_features": int(features.duplicated().sum()),
        },
        "features": {
            "types": {kind: int(types[kind]) for kind in TYPES.values()},
            "where_zero_means_not_applicable": int(causes["not_applicable"].gt(0).sum()),
            "with_structural_na": int(structural.sum()),
            "without_structural_na": int((~structural).sum()),
            "without_na": int(causes["na_share"].eq(0).sum()),
            "mean_na_share_without_structural_na": round(float(causes.loc[~structural, "na_share"].mean()), 6),
            "revealed_by_another_question": int(structural_na()["share_revealed"].eq(1).sum()),
            "blocks": len(block_sizes), "largest_block": int(block_sizes.max()),
        },
        "duplicate_columns": int(manifest["proposed_action"].eq("exclude_exact_duplicate").sum()),
        "constant_columns": int((raw.nunique() == 1).sum()),
        "codes": {
            "distinct_column_value_pairs": len(observed_codes(raw)),
            "undocumented_values": len(undocumented_codes(raw, code_meanings())),
            "blank_cells": int(raw.apply(lambda column: column.str.strip().eq("")).sum().sum()),
            "feature_cells_with_code_90": int(features.eq("90").sum().sum()),
            "feature_cells_with_code_95": int(features.eq("95").sum().sum()),
            "feature_cells_with_code_96": int(features.eq("96").sum().sum()),
            "feature_cells_with_code_99": int(features.eq("99").sum().sum()),
        },
        "missing": {
            "cells": na_cells, "share_of_cells": round(na_cells / X.size, 8),
            "by_cause": by_cause,
            "share_not_nonresponse": round((na_cells - by_cause["nonresponse"]) / na_cells, 6),
            "children_with_any": int(X.isna().any(axis=1).sum()),
            "share_of_children_with_any": round(float(X.isna().any(axis=1).mean()), 6),
            "children_without_any": int(X.notna().all(axis=1).sum()),
            "median_cells_per_child": float(X.isna().sum(axis=1).median()),
            "highest_feature": {"column": most_missing["column"], "na_share": float(most_missing["na_share"])},
            "never_received_special_education": never_special["not_applicable"],
        },
        "leakage": {
            "target_variables_removed_by_the_authors": len(REMOVED_BY_AUTHORS),
            "of_these_in_the_file": len(set(REMOVED_BY_AUTHORS) & set(raw.columns)),
            "best_single_feature": {"column": screening["auc"].idxmax(), "auc": float(screening["auc"].max())},
            "smallest_group_of_children": SMALLEST_LEVEL,
            "lowest_target_rate_of_an_answer": float(screening["lowest_rate"].min()),
            "highest_target_rate_of_an_answer": float(screening["highest_rate"].max()),
        },
    }


def summary(report: dict) -> list[tuple[str, str]]:
    """Return the main findings as pairs of text."""
    target, missing, codes = report["target"], report["missing"], report["codes"]
    causes = missing["by_cause"]
    return [
        ("Children and columns", f"{report['file']['rows']:,} x {report['file']['columns']}"),
        ("Flourishing / not flourishing", f"{target['flourishing']:,} / {target['not_flourishing']:,}"),
        ("Duplicate rows, ignoring child_id", str(report["duplicate_rows"]["ignoring_child_id"])),
        ("Columns that repeat another column", str(report["duplicate_columns"])),
        ("Constant columns", str(report["constant_columns"])),
        ("Codes without documentation", f"{codes['undocumented_values']} of {codes['distinct_column_value_pairs']}"),
        ("Missing cells (NA) in the 131 features", f"{missing['cells']:,} ({missing['share_of_cells']:.2%})"),
        ("  item does not apply (code 0)", f"{causes['not_applicable']:,}"),
        ("  legitimate skip (code 95)", f"{causes['legitimate_skip']:,}"),
        ("  no valid answer (code 99)", f"{causes['nonresponse']:,}"),
        ("Children with at least one NA",
         f"{missing['children_with_any']:,} ({missing['share_of_children_with_any']:.1%})"),
    ]


def by_cause_of(name: str) -> dict[str, int]:
    return {cause: int(count) for cause, count in na_causes(name).sum().items()}


def main() -> None:
    report = build()
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "data_quality.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {path.relative_to(ROOT).as_posix()}")
    write_table(na_by_feature(), "na_by_feature.csv")
    write_table(block_table(), "feature_blocks.csv")
    write_table(structural_na(), "structural_na.csv")
    print()
    for name, value in summary(report):
        print(f"{name:<46}{value}")


if __name__ == "__main__":
    main()
