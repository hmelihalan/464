"""A1: the data dictionary, one row per column of the strict extract.

    python -m track_a_data.code.dictionary

Labels and types come from contract/. Code meanings and their pages come from
map_strict_values.py, which reads the official 2023 documents in references/.
"""

from __future__ import annotations

import contextlib
import io
import re
import tempfile
import textwrap
from functools import lru_cache
from pathlib import Path

import pandas as pd

import map_strict_values
from flourish import ROOT
from track_a_data.code.common import na_causes, read_labels, read_manifest, read_raw, write_table


ROLES = {
    "include_candidate": "predictor",
    "exclude_exact_duplicate": "excluded: exact duplicate",
    "exclude_sparse_asd": "excluded: NA share above 90%",
}
TYPES = {
    "nominal_category": "nominal",
    "ordinal_category": "ordinal",
    "binary_category": "binary",
    "documented_count": "count",
    "mixed_category": "mixed",
}
# The manifest gives these five columns a role instead of a data type.
ROLE_AND_TYPE = {
    "child_id": ("identifier", "identifier"),
    "flourishing_all4": ("target", "binary"),
    "FWC": ("survey weight", "continuous"),
    "STRATUM": ("survey design", "nominal"),
    "FIPSST": ("survey design", "nominal"),
}
AUTHORS_PAPER = "Arcos-Argudo et al. 2026, Data 11(5):103"
CENSUS_LIST = "Census 2023 NSCH Topical Variable List"
# The code table has no row for child_id and FWC and describes the target in Turkish.
BY_HAND = {
    "child_id": {
        "valid_codes": "{minimum}-{maximum} = Row number, unique",
        "source": AUTHORS_PAPER, "source_page": "Sect. 2.3",
    },
    "flourishing_all4": {
        "valid_codes": "0 = At least one of the four items answered sometimes or never; "
                       "1 = All four items answered always or usually",
        "source": AUTHORS_PAPER, "source_page": "Sect. 2.2, Table 1",
    },
    "FWC": {
        "valid_codes": "Positive number, observed {minimum:.2f} to {maximum:.2f} (documented range 0 to 999999)",
        "source": CENSUS_LIST, "source_page": "26",
    },
}
REFERENCE = re.compile(r"(?P<source>.+), PDF page (?P<page>\d+)")
CENSUS_LINK = re.compile(r"/2023-NSCH-(?P<form>Topical|Screener)-Variable-List\.pdf#page=(?P<page>\d+)$")


@lru_cache(maxsize=1)
def code_meanings() -> pd.DataFrame:
    """Return the observed codes of 153 columns with their meaning and source. Do not modify the result."""
    with tempfile.TemporaryDirectory() as folder, contextlib.chdir(ROOT):
        with contextlib.redirect_stdout(io.StringIO()):
            map_strict_values.main(map_strict_values.DEFAULT_INPUT, Path(folder))
        return pd.read_csv(
            Path(folder) / "observed_value_meanings.csv", dtype="string", keep_default_na=False)


def _ranges(codes: list[int]) -> str:
    """Return [1, 2, 3, 7] as "1-3, 7"."""
    parts = []
    for code in sorted(codes):
        if parts and code == parts[-1][1] + 1:
            parts[-1][1] = code
        else:
            parts.append([code, code])
    return ", ".join(str(first) if first == last else f"{first}-{last}" for first, last in parts)


def _describe(rows: pd.DataFrame) -> str:
    """Return "1 = yes; 2 = no". Codes that share a meaning become one range."""
    by_meaning: dict[str, list[int]] = {}
    for row in rows.itertuples():
        by_meaning.setdefault(row.meaning.replace("; ", ", "), []).append(int(row.observed_value))
    entries = sorted((min(codes), _ranges(codes), meaning) for meaning, codes in by_meaning.items())
    return "; ".join(f"{codes} = {meaning}" for _, codes, meaning in entries)


def _na_reason(row: pd.Series) -> str:
    if row["cleaning_action"] == "na_structural":
        return "legitimate skip"
    # Code 96 of ASDDrType_23 means that the child was never diagnosed.
    if row["cleaning_action"] == "review" or row["observed_value"] == "96":
        return "not applicable"
    return "nonresponse"


def _source(reference: str) -> tuple[str, str]:
    """Split a reference of the code table into the document and the PDF page."""
    link = CENSUS_LINK.search(reference)
    if link:
        return f"Census 2023 NSCH {link['form']} Variable List", link["page"]
    match = REFERENCE.fullmatch(reference)
    if not match:
        raise ValueError(f"Unknown reference: {reference}")
    return match["source"], match["page"]


def build() -> pd.DataFrame:
    """Return the dictionary with the columns that flourish.validate expects."""
    raw, manifest, labels = read_raw(), read_manifest(), read_labels()
    meanings = code_meanings()
    rows = []
    for name in raw.columns:
        entry = manifest.loc[name]
        role, semantic_type = ROLE_AND_TYPE.get(name) or (
            ROLES[entry["proposed_action"]], TYPES[entry["semantic_type"]])
        row = {"column": name, "label_en": labels[name], "role": role, "semantic_type": semantic_type}
        if name in BY_HAND:
            values = pd.to_numeric(raw[name])
            text = BY_HAND[name]["valid_codes"].format(minimum=values.min(), maximum=values.max())
            row |= BY_HAND[name] | {"valid_codes": text, "special_codes": ""}
        else:
            codes = meanings[meanings["column"].eq(name)]
            is_valid = codes["cleaning_action"].eq("keep")
            special = codes[~is_valid].copy()
            if len(special):
                special["meaning"] += " [NA: " + special.apply(_na_reason, axis=1) + "]"
            references = [*codes[is_valid]["source_reference"], *special["source_reference"]]
            sources = list(dict.fromkeys(_source(reference) for reference in references))
            row |= {
                "valid_codes": _describe(codes[is_valid]),
                "special_codes": _describe(special),
                "source": "; ".join(source for source, _ in sources),
                "source_page": "; ".join(page for _, page in sources),
            }
        row["na_share"] = round(float(na_causes(name).any(axis=1).mean()), 6)
        rows.append(row)
    return pd.DataFrame(rows)[[
        "column", "label_en", "role", "semantic_type", "valid_codes", "special_codes", "na_share",
        "source", "source_page"]]


def main() -> None:
    table = build()
    write_table(table, "data_dictionary.csv")
    print("\nColumns by role and type")
    print(pd.crosstab(table["role"], table["semantic_type"]).rename_axis(None).to_string())
    print("\nOne of the rows")
    for field, value in table.set_index("column", drop=False).loc["SpEdAge_23"].items():
        print(textwrap.fill(str(value), 96, initial_indent=f"  {field:<15}", subsequent_indent=" " * 17))


if __name__ == "__main__":
    main()
