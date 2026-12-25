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


VERDICTS = {"effect": "yes", "negligible": "too small", "no measurable effect": "no"}
# Initials of the documents behind the page numbers of Table A1
DOCUMENTS = {
    "CAHMI/DRC 2023 NSCH SPSS Codebook v1.1": "C",
    "Census 2023 NSCH Screener Variable List": "S",
    "Census 2023 NSCH Topical Variable List": "T",
    "Arcos-Argudo et al. 2026, Data 11(5):103": "",  # its pages are given as sections
}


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
        "Table 1", "The four preprocessing strategies. S0, S2 and S3 each differ from S1 in one decision.",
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
        "AUC: the strongest feature is used alone and scored on the held-out folds. ACEs: adverse childhood "
        "experiences.")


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


def _contrasts(number: str, title: str, file: str, note: str) -> Table:
    rows = []
    for row in result(file).itertuples():
        cells = [CONTRAST_NAMES[row.contrast], row.classifier]
        for metric in ("auc", "ca"):
            mean, sd = getattr(row, f"mean_delta_{metric}"), getattr(row, f"sd_delta_{metric}")
            verdict = getattr(row, f"verdict_{metric}")
            cells += [f"{signed(mean)} ± {sd:.4f}", VERDICTS[verdict]]
        rows.append(cells)
    return Table(number, title, ["Decision", "Classifier", "Δ AUC", "Effect", "Δ CA", "Effect"],
                 rows, [0.32, 0.11, 0.1825, 0.1025, 0.1825, 0.1025], "llrcrc", note)


def effects() -> Table:
    return _contrasts(
        "Table 5", "Change in AUC and CA when one preprocessing decision changes: mean ± SD over five seeds.",
        "strategy_effects_summary.csv",
        "Second strategy minus first, on the same folds. Effect = yes: the size of the mean exceeds the SD, all five "
        "seeds agree on the sign, and the size is at least 0.001. Effect = too small: only the last condition fails.")


def effects_after_deletion() -> Table:
    return _contrasts(
        "Table A2", "The comparisons of Table 5 after 20% of the answers were deleted at random.",
        "stress_effects_summary.csv", "Mean ± SD over five seeds. The column Effect is explained below Table 5.")


def _pages(source: str, pages: str) -> str:
    """Return "T56; C16" for the pages of two documents."""
    if source.count("; ") != pages.count("; "):
        raise ValueError(f"The pages {pages} do not match the documents {source}")
    return "; ".join(DOCUMENTS[name] + page for name, page in zip(source.split("; "), pages.split("; ")))


def dictionary() -> Table:
    """Return the attribute list of the appendix. The answer codes are in Data.xlsx."""
    labels = read_labels()
    rows = [
        [str(number), row.column, labels[row.column], row.semantic_type,
         row.role.removeprefix("excluded: ").removeprefix("exact "), f"{row.na_share:.1%}",
         _pages(row.source, row.source_page)]
        for number, row in enumerate(result("data_dictionary.csv").itertuples(), start=1)
    ]
    return Table(
        "Table A1", "All {columns} attributes of the strict extract.",
        ["No.", "Attribute", "Description", "Type", "Role", "NA", "Page"], rows,
        [0.045, 0.215, 0.37, 0.10, 0.095, 0.07, 0.105], "rllllrr",
        "Page of the PDF file: C = codebook [CAHMI2026], T = topical variable list [CensusTopical2025], S = screener "
        "variable list [CensusScreener2024]. Sect. = section of [Arcos2026].")
