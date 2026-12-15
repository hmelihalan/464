"""Column-aware handling of NSCH project sentinel codes.

Only the agreed exact-duplicate-column extract is changed. Survey skips and
nonresponses both become NA for modeling, but their separate origins remain
visible in the per-column audit. Genuine numeric values are protected by
source-supported measurement ranges.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


INPUT = Path("data/interim/nsch_2023_unique_columns.csv")
OUTPUT = Path("data/interim/nsch_2023_special_codes_na.csv")
DECISIONS = Path("data/interim/special_code_decisions.csv")
SUMMARY = Path("data/interim/special_code_policy_summary.json")
TARGET = "flourishing_all4"
IDENTIFIERS = {"child_id"}
STRUCTURAL_CODES = frozenset({90, 95, 995, 9990})
MISSING_CODES = frozenset({96, 99, 999, 9999})
ALL_CODES = tuple(sorted(STRUCTURAL_CODES | MISSING_CODES))

# Official 2023 variable list ranges. These are measurements, so an integer
# such as 99 can be a real value. FWC is a numeric survey weight, and child_id
# is an identifier; neither is a predictor or a missing-code target.
VALID_NUMERIC_RANGES = {
    "HEIGHT": (96, 209),
    "WEIGHT": (8, 140),
    "BIRTHWT_OZ_S": (72, 155),
    **{f"FPL_I{i}": (50, 400) for i in range(1, 7)},
    "FWC": (0, float("inf")),
}


def code_masks(series: pd.Series) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Return masks for structural, missing, and pre-existing blank cells."""
    text = series.astype("string").str.strip()
    numeric = pd.to_numeric(text, errors="coerce")
    blank = text.isna() | text.eq("").fillna(False)
    structural = numeric.isin(STRUCTURAL_CODES)
    missing = numeric.isin(MISSING_CODES)
    name = str(series.name)
    if name == TARGET or name in IDENTIFIERS:
        structural = pd.Series(False, index=series.index)
        missing = pd.Series(False, index=series.index)
    elif name in VALID_NUMERIC_RANGES:
        low, high = VALID_NUMERIC_RANGES[name]
        valid_number = numeric.between(low, high, inclusive="both")
        structural &= ~valid_number
        missing &= ~valid_number
    return structural, missing, blank


def normalise_series(series: pd.Series, *, continuous: bool = False) -> tuple[pd.Series, dict]:
    structural, missing, blank = code_masks(series)
    remove = structural | missing | blank
    text = series.astype("string").str.strip()
    if continuous:
        output = pd.to_numeric(text, errors="coerce").mask(remove).astype(float)
    else:
        output = text.mask(remove).astype(object)
        output[pd.isna(output)] = np.nan
    counts = {"structural": int(structural.sum()),
              "missing_code": int(missing.sum()),
              "blank": int(blank.sum()),
              "total_na": int(pd.isna(output).sum())}
    return output, counts


def write_normalised_extract(input_path: Path = INPUT,
                             output_path: Path = OUTPUT) -> dict:
    frame = pd.read_csv(input_path, dtype="string", keep_default_na=False)
    if TARGET not in frame or "child_id" not in frame:
        raise ValueError("Target and child_id are required")
    out = {}
    decisions = []
    for name in frame:
        series = frame[name]
        structural, missing, blank = code_masks(series)
        stripped = series.str.strip()
        cleaned = stripped.mask(structural | missing | blank)
        out[name] = cleaned
        numeric = pd.to_numeric(stripped, errors="coerce")
        for code in ALL_CODES:
            seen = numeric.eq(code)
            if not seen.any():
                continue
            converted = (structural | missing) & seen
            decisions.append({
                "column": name, "code": code,
                "code_group": "structural" if code in STRUCTURAL_CODES else "missing",
                "seen": int(seen.sum()),
                "converted_to_na": int(converted.sum()),
                "preserved_as_valid_numeric": int((seen & ~converted).sum()) if name in VALID_NUMERIC_RANGES else 0,
                "preserved_identifier": int((seen & ~converted).sum()) if name in IDENTIFIERS else 0,
                "numeric_range_exception": name in VALID_NUMERIC_RANGES,
            })
    result = pd.DataFrame(out, index=frame.index)
    if result.columns.tolist() != frame.columns.tolist() or len(result) != len(frame):
        raise AssertionError("Rows or columns changed")
    if not result[TARGET].equals(frame[TARGET]) or not result.child_id.equals(frame.child_id):
        raise AssertionError("Target or child_id changed")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False, na_rep="", encoding="utf-8")
    audit = pd.DataFrame(decisions)
    audit.to_csv(DECISIONS, index=False, encoding="utf-8-sig")
    summary = {
        "rows": len(result), "columns": len(result.columns),
        "structural_codes_to_na": int(audit.loc[audit.code_group.eq("structural"), "converted_to_na"].sum()),
        "missing_codes_to_na": int(audit.loc[audit.code_group.eq("missing"), "converted_to_na"].sum()),
        "valid_numeric_code_occurrences_preserved": int(audit.preserved_as_valid_numeric.sum()),
        "identifier_code_occurrences_preserved": int(audit.preserved_identifier.sum()),
        "pre_existing_blank_cells": int(frame.apply(lambda s: s.str.strip().eq("").sum()).sum()),
        "total_output_na": int(result.isna().sum().sum()),
        "per_code": {str(code): {"seen": int(part.seen.sum()),
                                  "converted_to_na": int(part.converted_to_na.sum()),
                                  "preserved_numeric": int(part.preserved_as_valid_numeric.sum()),
                                  "preserved_identifier": int(part.preserved_identifier.sum())}
                     for code, part in audit.groupby("code")},
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(write_normalised_extract(), ensure_ascii=True, indent=2))
