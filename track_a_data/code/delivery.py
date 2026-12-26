"""A6: the workbook that is handed in with the report.

    python -m track_a_data.code.delivery            an unchanged workbook is kept
    python -m track_a_data.code.delivery --fresh    writes and checks it again

results/Data.xlsx is about 25 MB and is not in Git. After writing, the two large
sheets are read back and compared cell by cell with the data they came from.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import xlsxwriter

from build_strict_feature_manifest import DATA, EXPECTED_SHA256, TARGET
from flourish import CONTRACT, CONTRACT_VERSION, ROOT
from flourish.data import FEATURES, load_folds
from track_a_data.code.common import RESULTS, read_raw, read_xy


WORKBOOK = RESULTS / "Data.xlsx"
CHECK = RESULTS / "data_xlsx_check.json"
LARGE_SHEETS = ("raw_data", "modelling_data")
TEXT_WIDTHS = {
    "README": {"Item": 24, "Description": 110},
    "data_dictionary": {"column": 22, "label_en": 60, "role": 28, "semantic_type": 14, "valid_codes": 70,
                        "special_codes": 50, "na_share": 10, "source": 50, "source_page": 16},
    "exclusions": {"column": 20, "in_file": 8, "reason": 90, "representative": 18},
}


def raw_data() -> pd.DataFrame:
    """Return the strict extract with numeric cells and unchanged values."""
    return read_raw().apply(pd.to_numeric)


def modelling_data() -> pd.DataFrame:
    """Return child_id, fold, target and the 131 features with NA cells, before any filling."""
    X, y, child_id = read_xy()
    keys = pd.DataFrame({"child_id": child_id, "fold": load_folds(), TARGET: y})
    return pd.concat([keys, X], axis=1)


def readme() -> pd.DataFrame:
    quality = json.loads((RESULTS / "data_quality.json").read_text(encoding="utf-8"))
    file, missing = quality["file"], quality["missing"]
    absent = pd.read_csv(RESULTS / "exclusions.csv")["in_file"].eq("no").sum()
    lines = [
        ("Content", "Data of the CENG 464 project on child flourishing (2023 National Survey of Children's Health)."),
        ("Source", "NSCH-Flourishing-ML, strict extract: Arcos-Argudo et al. 2026, Data 11(5):103, "
                   "DOI 10.3390/data11050103. File " + DATA.name + "."),
        ("SHA-256 of the source", EXPECTED_SHA256),
        ("Contract version", f"{CONTRACT_VERSION} (folder contract/ of the project code)"),
        ("Sheet raw_data", f"The source file with unchanged values: {file['rows']:,} children, "
                           f"{file['columns']} columns."),
        ("Sheet modelling_data", f"The input of every model: child_id, fold, the target {TARGET} and {len(FEATURES)} "
                                 f"features. An empty cell is a missing value (NA); there are {missing['cells']:,}."),
        ("Why cells are empty", "Codes 95 (legitimate skip) and 99 (nonresponse) became NA in every feature. Code 0 "
                                f"became NA in the {quality['features']['where_zero_means_not_applicable']} features "
                                "where it means not applicable. The sheet data_dictionary lists these codes per "
                                "column."),
        ("Why cells are not filled", "Strategies S0 to S3 fill them inside each cross-validation fold, from the "
                                     "training children only. One filled table for all children would leak the test "
                                     "folds."),
        ("Column fold", "Held-out fold 0 to 4 of a stratified 5-fold split "
                        "(StratifiedKFold, shuffle=True, random_state=464)."),
        ("Target", "1 = all four items answered always or usually, 0 = otherwise. It was not changed or recomputed."),
        ("Sheet data_dictionary", f"Label, role, type, codes, NA share and source page of all {file['columns']} "
                                  "columns."),
        ("Sheet exclusions", f"The {file['other_columns']} columns that are not features, and {absent} items of the "
                             "assignment that the file does not contain."),
        ("How to rebuild", "python -m track_a_data.code.run_all"),
    ]
    return pd.DataFrame(lines, columns=["Item", "Description"])


def write_workbook(path: Path, sheets: dict[str, pd.DataFrame]) -> None:
    """Write one sheet per table. NaN becomes an empty cell."""
    # constant_memory stays off: it silently drops cells that are not written in row order.
    with xlsxwriter.Workbook(path, {"nan_inf_to_errors": False}) as workbook:
        workbook.set_properties({"title": "CENG 464 project data", "created": datetime(2026, 12, 25)})
        header = workbook.add_format({"bold": True, "bg_color": "#E8EEF4", "bottom": 1, "valign": "top"})
        wrapped = workbook.add_format({"text_wrap": True, "valign": "top"})
        for name, table in sheets.items():
            sheet = workbook.add_worksheet(name)
            sheet.freeze_panes(1, 1)
            sheet.write_row(0, 0, table.columns, header)
            widths = TEXT_WIDTHS.get(name)
            for index, column in enumerate(table.columns):
                if widths:
                    sheet.set_column(index, index, widths[column], wrapped)
                else:
                    sheet.set_column(index, index, max(9, len(column) + 2))
            if name != "README":
                sheet.autofilter(0, 0, len(table), len(table.columns) - 1)
            for index, column in enumerate(table.columns):
                values = table[column].tolist()
                write = sheet.write_string if isinstance(values[0], str) else sheet.write_number
                for row, value in enumerate(values, start=1):
                    if value == value and value != "":
                        write(row, index, value)


def different_cells(path: Path, sheet: str, expected: pd.DataFrame) -> int:
    """Read a sheet back and count the cells that differ from the expected table."""
    found = pd.read_excel(path, sheet_name=sheet, engine="openpyxl", keep_default_na=False, na_values=[""])
    if found.columns.tolist() != expected.columns.tolist() or len(found) != len(expected):
        raise ValueError(f"{sheet}: read {found.shape} cells back, expected {expected.shape} with the same header")
    a, b = found.to_numpy(dtype=float), expected.to_numpy(dtype=float)
    return int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())


def _check_large_sheet(name: str) -> int:
    return different_cells(WORKBOOK, name, raw_data() if name == "raw_data" else modelling_data())


def _is_current(inputs: str) -> bool:
    if not (WORKBOOK.exists() and CHECK.exists()):
        return False
    check = json.loads(CHECK.read_text(encoding="utf-8"))
    return check["inputs"] == inputs and check["sha256"] == hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()


def main(fresh: bool = False) -> None:
    tables = {name: pd.read_csv(RESULTS / f"{name}.csv", keep_default_na=False)
              for name in ("data_dictionary", "exclusions")}
    sources = [Path(__file__), CONTRACT / "folds_seed464.csv", RESULTS / "data_quality.json",
               *(RESULTS / f"{name}.csv" for name in tables)]
    digest = hashlib.sha256(f"{EXPECTED_SHA256} {CONTRACT_VERSION}".encode())
    for source in sources:
        digest.update(source.read_bytes().replace(b"\r\n", b"\n"))
    inputs = digest.hexdigest()
    if not fresh and _is_current(inputs):
        print(f"{WORKBOOK.relative_to(ROOT).as_posix()} is up to date")
        return
    sheets = {"README": readme(), "raw_data": raw_data(), "modelling_data": modelling_data(), **tables}
    write_workbook(WORKBOOK, sheets)
    with ProcessPoolExecutor(2) as pool:
        different = dict(zip(LARGE_SHEETS, pool.map(_check_large_sheet, LARGE_SHEETS)))
    check = {
        "file": WORKBOOK.name, "megabytes": round(WORKBOOK.stat().st_size / 1e6, 2),
        "sha256": hashlib.sha256(WORKBOOK.read_bytes()).hexdigest(), "inputs": inputs,
        "sheets": {
            name: {"rows": len(table), "columns": table.shape[1]}
                  | ({"different_cells": different[name]} if name in different else {})
            for name, table in sheets.items()
        },
    }
    print(f"Wrote {WORKBOOK.relative_to(ROOT).as_posix()}, {check['megabytes']} MB")
    print(pd.DataFrame(check["sheets"]).T.to_string(float_format="{:.0f}".format, na_rep="-"))
    if any(different.values()):
        raise SystemExit("Data.xlsx differs from the source data")
    # Written last, so that the next run does not accept a workbook that failed the comparison.
    CHECK.write_text(json.dumps(check, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Write Data.xlsx and compare it with the source data.")
    parser.add_argument("--fresh", action="store_true", help="write the workbook even if nothing changed")
    main(parser.parse_args().fresh)
