"""The report tables as text cells. The report, the slides and the images in figures/ share them."""

from __future__ import annotations

import json
import re
from typing import NamedTuple

import pandas as pd

from track_a_data.code.common import RESULTS, read_labels


class Table(NamedTuple):
    number: str
    title: str  # title and note may contain names such as {children}, see numbers.py
    header: list[str]
    rows: list[list[str]]
    widths: list[float]  # share of the table width per column
    align: str  # l, c or r per column
    note: str = ""


NUMBER_AND_WORD = re.compile(r"(\d+) ")  # keeps "5 nominal" on one line
CONTRAST_NAMES = {
    "S0_to_S1": "S0 → S1: encoding",
    "S1_to_S2": "S1 → S2: representation of NA",
    "S1_to_S3": "S1 → S3: fill method",
}


VERDICTS = {"effect": "yes", "negligible": "< 0.001", "no measurable effect": "no"}


def result(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / name, keep_default_na=False)


def quality() -> dict:
    return json.loads((RESULTS / "data_quality.json").read_text(encoding="utf-8"))


def signed(value: float, digits: int = 4) -> str:
    """Return +0.0060 or −0.0012, with a real minus sign. Zero has no sign."""
    text = f"{value:+.{digits}f}"
    return text[1:] if float(text) == 0 else text.replace("-", "−")


def strategies() -> Table:
    columns = result("strategy_outputs.csv").set_index("strategy")["output_columns"]
    rows = [
        ["S0", "Most frequent code", "Code kept as a number, standardized", "Baseline"],
        ["S1", "Most frequent code", "One-hot", CONTRAST_NAMES["S0_to_S1"]],
        ["S2", "Own level MISSING", "One-hot", CONTRAST_NAMES["S1_to_S2"]],
        ["S3", "Random draw from the training answers", "One-hot", CONTRAST_NAMES["S1_to_S3"]],
    ]
    return Table(
        "Table 1", "The four preprocessing strategies. Neighboring strategies differ in one decision.",
        ["Strategy", "Value written into an NA cell", "Encoding", "Columns", "Decision measured"],
        [[name, fill, encoding, str(columns[name]), decision] for name, fill, encoding, decision in rows],
        [0.115, 0.245, 0.26, 0.12, 0.26], "lllrl",
        "The {counts} count features are filled with the median and standardized in all four strategies.")


def blocks() -> Table:
    rows = [
        [row.block, str(row.features), NUMBER_AND_WORD.sub("\\1\u00a0", row.types), f"{row.na_share:.1%}",
         row.best_feature, f"{row.best_auc:.3f}"]
        for row in result("feature_blocks.csv").itertuples()
    ]
    return Table(
        "Table 3",
        "The {features} features in {blocks} blocks of related questions, ordered by their strongest feature.",
        ["Block", "Features", "Types", "NA cells", "Strongest feature", "AUC"],
        rows, [0.255, 0.105, 0.225, 0.105, 0.235, 0.075], "lrlrlr",
        "AUC: the strongest feature is used alone and scored on the held-out folds.")


def exclusion_groups() -> Table:
    excluded = result("exclusions.csv").set_index("column")
    duplicates = excluded.index[excluded["representative"].ne("")]
    absent = excluded.index[excluded["in_file"].eq("no")]
    info = quality()
    share = result("data_dictionary.csv").set_index("column")["na_share"]["ASDDrType_23"]
    rows = [
        ["Target", "1", "flourishing_all4", "Outcome, used unchanged"],
        ["Row number", "1", "child_id", "No meaning for the child, used to join tables"],
        ["Survey design", "3", "FWC, STRATUM, FIPSST", "Weight, stratum and state; excluded by the assignment"],
        ["Exact duplicates", str(len(duplicates)), "for example CSHCN_23 (equals SC_CSHCN)",
         "The same values for every child as a kept feature"],
        ["Too few values", "1", "ASDDrType_23", f"{share:.1%} NA; the limit is 90%"],
        ["Kept features", str(info["file"]["features"]), "Table 3",
         "Valid predictors, the same set in every experiment"],
        ["Total in the file", str(info["file"]["columns"]), info["file"]["name"], ""],
        ["Not in the file", str(len(absent)), ", ".join(absent),
         "Four target items and one school engagement item, removed by the dataset authors"],
    ]
    if sum(int(row[1]) for row in rows[:5]) != info["file"]["other_columns"]:
        raise ValueError("Table 4 does not cover every excluded column")
    return Table(
        "Table 4", "Division of the columns into valid features and excluded columns.",
        ["Group", "Columns", "Names", "Reason"], rows, [0.17, 0.105, 0.335, 0.39], "lrll",
        "The first five groups are the {excluded} excluded columns; {features} + {excluded} = {columns}.")


def effects() -> Table:
    rows = []
    for row in result("strategy_effects_summary.csv").itertuples():
        cells = [CONTRAST_NAMES[row.contrast], row.classifier]
        for metric in ("auc", "ca"):
            mean, sd = getattr(row, f"mean_delta_{metric}"), getattr(row, f"sd_delta_{metric}")
            verdict = getattr(row, f"verdict_{metric}")
            cells += [f"{signed(mean)} ± {sd:.4f}", VERDICTS[verdict]]
        rows.append(cells)
    return Table(
        "Table 5", "Change in AUC and CA when one preprocessing decision changes: mean ± SD over five seeds.",
        ["Decision", "Classifier", "Δ AUC", "Effect", "Δ CA", "Effect"],
        rows, [0.32, 0.115, 0.195, 0.0875, 0.195, 0.0875], "llrcrc",
        "Second strategy minus first, on the same folds. Effect = yes: the mean exceeds the SD, all five seeds agree "
        "on the sign, and the size is at least 0.001. Effect = < 0.001: only the size condition fails.")


def dictionary() -> Table:
    """Return the attribute list of the appendix. The answer codes are in Data.xlsx."""
    labels = read_labels()
    rows = [
        [str(number), row.column, labels[row.column], row.semantic_type,
         row.role.removeprefix("excluded: ").removeprefix("exact "), f"{row.na_share:.1%}",
         row.source_page]
        for number, row in enumerate(result("data_dictionary.csv").itertuples(), start=1)
    ]
    return Table(
        "Table A1", "All {columns} attributes of the strict extract.",
        ["No.", "Attribute", "Description", "Type", "Role", "NA", "Page"], rows,
        [0.045, 0.215, 0.38, 0.10, 0.095, 0.07, 0.095], "rllllrr")
