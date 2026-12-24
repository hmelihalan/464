"""Checks for the strict extract's code meanings and target rule.

The strict CSV is not tracked by Git, so tests that read it are skipped when
the file is absent. See README.md for its expected location.
"""

import csv
import json

import pandas as pd
import pytest

import map_strict_values as mapping
from check_strict_extract import ORIGINAL, STRICT, check_target


# Number of pages in each cited PDF.
SOURCE_PAGES = {
    "CAHMI/DRC 2023 NSCH SPSS Codebook v1.1": 623,
    "Census 2023 NSCH Topical Variable List": 75,
}
needs_strict = pytest.mark.skipif(not STRICT.exists(), reason=f"{STRICT} is not available locally")


@pytest.fixture(scope="module")
def strict():
    return pd.read_csv(STRICT, dtype="string", keep_default_na=False)


def test_every_code_meaning_is_cited_and_unambiguous():
    for column, entries in mapping.load_code_meanings().items():
        covered = []
        for entry in entries:
            assert entry["meaning"] and entry["description"], column
            assert 1 <= int(entry["pdf_page"]) <= SOURCE_PAGES[entry["source"]], column
            assert entry["code_type"] in {"valid", "not_applicable", "skip", "nonresponse"}, column
            covered.extend(range(int(entry["code_from"]), int(entry["code_to"]) + 1))
        assert len(covered) == len(set(covered)), f"{column} has overlapping codes"


def test_find_code_handles_ranges_and_unknown_codes():
    entries = mapping.load_code_meanings()["ACEct_23"]
    assert mapping.find_code(entries, 0)["meaning"] == "No adverse childhood experiences"
    assert mapping.find_code(entries, 7)["code_to"] == "10"
    assert mapping.find_code(entries, 95) is None
    assert mapping.find_code(entries, None) is None


@needs_strict
def test_code_meanings_describe_only_the_supplied_file(strict):
    for column, entries in mapping.load_code_meanings().items():
        if column == "*":
            continue
        observed = set(strict[column].astype(int))
        for entry in entries:
            low, high = int(entry["code_from"]), int(entry["code_to"])
            assert any(low <= code <= high for code in observed), (column, low, high)


@needs_strict
@pytest.mark.parametrize("column, label, source, codes", [
    ("MedRisk2more_23", "No risk", "MedRiskct_23", {0}),
    ("SocRisk1more_23", "No risks", "SocRiskct_23", {0}),
    ("RelHlthRisk2more_23", "2-4 risks", "RelHlthRiskct_23", {2, 3, 4}),
    ("nomACE2more_23", "Experienced 2 or more adverse childhood experiences", "ACEct_23", set(range(2, 11))),
    ("Diff2more_23", "Does not have any difficulties", "cntdiff", {0}),
    ("Cond2more_23", "None", "CondCnt_23", {0}),
    ("DiffCare_23", "Usually or always", "K8Q31", {4, 5}),
    ("ParCoping_23", "Very well", "K8Q30", {1}),
    ("BedTime_23", "Rarely or never", "BEDTIME", {4, 5}),
    ("ChHlthSt_23", "Fair or poor", "K2Q01", {4, 5}),
    ("SpEdAge_23", "Never received the services", "K6Q15", {2}),
    ("qualnum4_23", "Non-CSHCN", "SC_CSHCN", {2}),
    ("ASDDrType_23", "Never told that child has ASD", "autism_23", {1}),
])
def test_label_selects_the_same_children_as_its_source_column(strict, column, label, source, codes):
    """Catch swapped or reversed labels by comparing them with a related column."""
    code = next(int(e["code_from"]) for e in mapping.load_code_meanings()[column] if e["meaning"] == label)
    assert strict[column].astype(int).eq(code).equals(strict[source].astype(int).isin(codes))


@needs_strict
def test_mapping_cites_every_code_and_keeps_the_na_policy(tmp_path):
    mapping.main(STRICT, tmp_path)
    summary = json.loads((tmp_path / "mapping_summary.json").read_text(encoding="utf-8"))
    assert summary["unverified_columns"] == 0
    with (tmp_path / "observed_value_meanings.csv").open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        assert row["meaning"] and row["source_reference"], (row["column"], row["observed_value"])
        assert not row["evidence"].startswith("user_policy"), (row["column"], row["observed_value"])
        if row["observed_value"] == "95":
            assert row["cleaning_action"] == "na_structural", row["column"]
        if row["observed_value"] in {"96", "99"}:
            assert row["cleaning_action"] == "na_missing", row["column"]
    undecided = {row["column"] for row in rows if row["cleaning_action"] == "review"}
    assert undecided == {
        "BestChoice_23", "CareCoorR_23", "CareCoor_23", "DailyAct_23", "DiscussOpt_23", "DrCommR_23",
        "RaiseConc_23", "SpEdAge_23", "SpSerAge_23", "npmCareCoorR_23", "qualnum4_23",
    }


@needs_strict
def test_target_follows_the_four_item_rule(strict):
    original = pd.read_csv(ORIGINAL, dtype="string", keep_default_na=False)
    result = check_target(original, strict)
    assert result["linked_rows"] == 1415
    assert result["rows_following_rule"] == result["linked_rows"]
