"""Paths, inputs and the missing-value causes shared by the steps of Track A."""

from __future__ import annotations

import io
import re
import zipfile
from functools import lru_cache
from pathlib import Path

import pandas as pd

from build_strict_feature_manifest import DATA
from flourish import CONTRACT, ROOT, TRACK_DIRS
from flourish.data import load_xy
from special_code_policy import code_masks


TRACK = ROOT / TRACK_DIRS["a"]
INPUTS = TRACK / "inputs"
RESULTS = TRACK / "results"
FIGURES = TRACK / "figures"
REPORT = TRACK / "report"
CACHE = TRACK / "cache"

CAUSES = ("legitimate_skip", "not_applicable", "nonresponse")
FIXED_DATE = b"2026-12-25T00:00:00Z"


@lru_cache(maxsize=1)
def read_raw() -> pd.DataFrame:
    """Return the strict extract as text, exactly as stored. Do not modify the result."""
    return pd.read_csv(DATA, dtype="string", keep_default_na=False)


@lru_cache(maxsize=1)
def read_xy() -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Return load_xy() without reading the file again. Do not modify the result."""
    return load_xy()


@lru_cache(maxsize=1)
def read_manifest() -> pd.DataFrame:
    """Return the frozen feature manifest, indexed by column. Do not modify the result."""
    return pd.read_csv(CONTRACT / "feature_manifest.csv", dtype="string", keep_default_na=False).set_index("column")


@lru_cache(maxsize=1)
def read_labels() -> pd.Series:
    """Return the frozen English label of every column."""
    return pd.read_csv(CONTRACT / "feature_labels.csv", dtype="string").set_index("column")["label_en"]


@lru_cache(maxsize=None)
def na_causes(name: str) -> pd.DataFrame:
    """Return one Boolean column per cause: why load_xy() stores NaN for a child.

    The strategies treat the three causes alike. They are told apart only for
    the report. test_missing_values_per_feature_add_up compares the sum with
    load_xy(). Do not modify the result.
    """
    values = read_raw()[name]
    skip, missing, blank = code_masks(values)
    zero_rule = read_manifest().loc[name, "zero_code_rule"]
    not_applicable = values.eq("0") & (zero_rule == "review_NA_not_applicable")
    return pd.DataFrame({"legitimate_skip": skip, "not_applicable": not_applicable, "nonresponse": missing | blank})


def write_table(frame: pd.DataFrame, name: str) -> None:
    """Write results/<name> with LF line endings on every system."""
    RESULTS.mkdir(parents=True, exist_ok=True)
    frame.to_csv(RESULTS / name, index=False, encoding="utf-8", lineterminator="\n")
    print(f"Wrote {len(frame)} rows to {(RESULTS / name).relative_to(ROOT).as_posix()}")


def _without_dates(package: bytes) -> bytes:
    """Return an Office file with a fixed date in place of the time of writing."""
    result = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(package)) as source, zipfile.ZipFile(result, "w") as target:
        for item in source.infolist():
            content = source.read(item)
            if item.filename.endswith(".xlsx"):  # the data behind a chart
                content = _without_dates(content)
            elif item.filename == "docProps/core.xml":
                content = re.sub(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", FIXED_DATE, content)
            target.writestr(zipfile.ZipInfo(item.filename), content, zipfile.ZIP_DEFLATED)
    return result.getvalue()


def save_office_file(document, path: Path) -> None:
    """Save a Word or PowerPoint file. On one computer, the same content always gives the same bytes."""
    document.core_properties.author = ""
    document.core_properties.last_modified_by = ""
    package = io.BytesIO()
    document.save(package)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_without_dates(package.getvalue()))
