"""Acceptance checks for the dictionary (A1), the exclusions (A2) and the data quality report (A3)."""

import re

import pandas as pd
import pytest
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

from flourish import validate
from flourish.data import FEATURES, load_folds
from track_a_data.code import common, dictionary, exclusions, quality


@pytest.fixture(scope="module")
def raw():
    return common.read_raw()


@pytest.fixture(scope="module")
def data_dictionary():
    return dictionary.build().set_index("column")


@pytest.fixture(scope="module")
def excluded():
    return exclusions.build().set_index("column")


@pytest.fixture(scope="module")
def screening():
    return exclusions.screen_features().set_index("column")


@pytest.fixture(scope="module")
def report():
    return quality.build()


def listed_codes(text):
    """Return the codes in "1 = yes; 2-4, 7 = no" as strings."""
    codes = set()
    for group in re.findall(r"(?:^|; )(\d+(?:-\d+)?(?:, \d+(?:-\d+)?)*) = ", text):
        for part in group.split(", "):
            first, _, last = part.partition("-")
            codes |= {str(code) for code in range(int(first), int(last or first) + 1)}
    return codes


# A1: data dictionary

def test_dictionary_has_one_row_per_column_in_file_order(data_dictionary, raw):
    assert data_dictionary.index.tolist() == raw.columns.tolist()
    expected = validate.TRACK_TABLES["a"]["data_dictionary.csv"].columns.split()
    assert ["column", *data_dictionary.columns] == expected


def test_dictionary_roles_match_the_contract(data_dictionary):
    predictors = data_dictionary.index[data_dictionary["role"].eq("predictor")]
    assert predictors.tolist() == FEATURES
    assert data_dictionary["role"].value_counts().to_dict() == {
        "predictor": 131, "excluded: exact duplicate": 18, "survey design": 2,
        "identifier": 1, "target": 1, "survey weight": 1, "excluded: NA share above 90%": 1,
    }


def test_dictionary_explains_every_observed_code(data_dictionary, raw):
    for name in raw.columns.drop(["child_id", "FWC"]):
        row = data_dictionary.loc[name]
        valid, special = listed_codes(row["valid_codes"]), listed_codes(row["special_codes"])
        assert not valid & special, name
        assert valid | special == set(raw[name]), name


def test_dictionary_marks_the_zero_that_means_not_applicable(data_dictionary):
    zero = [name for name, codes in data_dictionary["special_codes"].items() if "0" in listed_codes(codes)]
    assert len(zero) == 11
    assert len(set(zero) & set(FEATURES)) == 9
    assert "0" in listed_codes(data_dictionary.loc["CSHCNtype_23", "valid_codes"])


def test_dictionary_na_share_matches_the_model_input(data_dictionary):
    X, _, _ = common.read_xy()
    pd.testing.assert_series_equal(
        data_dictionary["na_share"][FEATURES], X.isna().mean(), check_names=False, atol=5e-7, rtol=0)
    assert data_dictionary["na_share"]["ASDDrType_23"] == pytest.approx(0.955, abs=5e-4)
    assert data_dictionary["na_share"][["child_id", "flourishing_all4", "FWC"]].eq(0).all()


def test_dictionary_is_complete_and_in_english(data_dictionary):
    text = data_dictionary.astype("string")
    may_be_empty = ["special_codes"]
    assert text.drop(columns=may_be_empty).apply(lambda column: column.str.strip().ne("")).all().all()
    assert text.apply(lambda column: column.map(str.isascii)).all().all()


# A2: exclusions and leakage

def test_exclusions_and_predictors_cover_the_file(excluded, raw):
    in_file = excluded.index[excluded["in_file"].eq("yes")]
    absent = excluded.index[excluded["in_file"].eq("no")]
    assert len(FEATURES) + len(in_file) == raw.shape[1] == 155
    assert set(FEATURES) | set(in_file) == set(raw.columns)
    assert set(absent) == validate.TARGET_ITEMS
    assert not set(absent) & set(raw.columns)


def test_every_excluded_duplicate_equals_a_kept_feature(excluded, raw):
    duplicates = excluded.loc[excluded["representative"].ne(""), "representative"]
    assert len(duplicates) == 18
    assert set(duplicates) <= set(FEATURES)
    for name, kept in duplicates.items():
        assert raw[name].equals(raw[kept]), name


def test_no_single_feature_determines_the_target(screening):
    assert screening.index.tolist() == FEATURES
    assert screening["auc"].idxmax() == "K8Q32"
    assert screening["auc"].max() == pytest.approx(0.712, abs=0.0005)
    assert screening["lowest_rate"].gt(0).all()
    assert screening["highest_rate"].lt(1).all()


def test_leakage_report_matches_the_screening(report, screening):
    leakage = report["leakage"]
    assert leakage["best_single_feature"] == {"column": "K8Q32", "auc": screening["auc"].max()}
    assert leakage["lowest_target_rate_of_an_answer"] == screening["lowest_rate"].min()
    assert leakage["highest_target_rate_of_an_answer"] == screening["highest_rate"].max()
    assert leakage["smallest_group_of_children"] == 30


def test_target_rates_of_the_answers_come_from_the_data(report):
    X, y, _ = common.read_xy()
    rates = pd.concat([y.groupby(X[name]).agg(["size", "mean"]) for name in FEATURES])
    rates = rates.loc[rates["size"].ge(30), "mean"]
    leakage = report["leakage"]
    assert leakage["lowest_target_rate_of_an_answer"] == pytest.approx(rates.min(), abs=1e-6)
    assert leakage["highest_target_rate_of_an_answer"] == pytest.approx(rates.max(), abs=1e-6)


def test_target_variables_removed_by_the_authors_are_not_in_the_file(raw):
    assert len(exclusions.REMOVED_BY_AUTHORS) == 13
    assert not set(exclusions.REMOVED_BY_AUTHORS) & set(raw.columns)


# A3: data quality

def test_target_counts(report):
    target = report["target"]
    assert (target["flourishing"], target["not_flourishing"]) == (18_990, 13_944)
    per_fold = pd.DataFrame(target["per_fold"])
    assert per_fold[["flourishing", "not_flourishing"]].sum().tolist() == [18_990, 13_944]
    assert per_fold["children"].tolist() == load_folds().value_counts().sort_index().tolist()


def test_duplicates_constants_and_invalid_codes(report):
    assert report["duplicate_rows"]["ignoring_child_id"] == 0
    assert report["duplicate_columns"] == 18
    assert report["constant_columns"] == 0
    assert report["codes"]["undocumented_values"] == 0
    assert report["codes"]["blank_cells"] == 0
    assert report["identifier"] == {"column": "child_id", "unique_values": 32_934, "minimum": 0, "maximum": 32_933}


def test_a_code_without_an_official_meaning_counts_as_undocumented(raw):
    """map_strict_values.py writes a row for every observed code, also for one that no document explains."""
    meanings = dictionary.code_meanings()
    assert quality.undocumented_codes(raw, meanings) == set()
    code = meanings["column"].eq("K8Q31") & meanings["observed_value"].eq("5")
    unverified = meanings.assign(evidence=meanings["evidence"].mask(code, "unverified"))
    assert quality.undocumented_codes(raw, unverified) == {("K8Q31", "5")}
    assert quality.undocumented_codes(raw, meanings[~code]) == {("K8Q31", "5")}


def test_missing_values(report):
    missing = report["missing"]
    assert missing["cells"] == 249_155
    assert missing["share_of_cells"] == pytest.approx(0.0578, abs=5e-5)
    assert missing["share_of_children_with_any"] == pytest.approx(0.971, abs=5e-4)
    assert missing["by_cause"] == {"legitimate_skip": 40_760, "not_applicable": 167_708, "nonresponse": 40_687}
    assert missing["share_not_nonresponse"] == pytest.approx(0.837, abs=5e-4)
    assert missing["children_without_any"] == 945 == 32_934 - missing["children_with_any"]


def test_features_by_type_and_missing_cause(report):
    features = report["features"]
    assert sum(features["types"].values()) == 131
    assert features["types"]["count"] == 11
    assert features["where_zero_means_not_applicable"] == 9
    assert features["with_structural_na"] == 14
    assert features["without_structural_na"] == 117
    assert (features["blocks"], features["largest_block"]) == (25, 40)
    assert 0 < features["mean_na_share_without_structural_na"] < 0.01


def test_published_sample_flow_ends_with_our_children(report):
    flow = report["published_sample_flow"]
    assert flow["valid_answers_to_all_four_items"] == report["file"]["rows"]
    assert flow["removed_without_valid_answers"] == 704


def test_structural_na_table_names_the_question_that_reveals_the_children(raw):
    table = quality.structural_na().set_index("column")
    assert len(table) == 14
    assert table["children"].sum() == 40_760 + 167_708
    never = table.loc["SpEdAge_23"]
    assert (never["children"], never["revealed_by"], never["share_revealed"]) == (26_552, "K6Q15", 1)
    assert set(raw.loc[raw["SpEdAge_23"].eq("0"), "K6Q15"]) == {"2"}
    assert table["share_revealed"].between(0.5, 1).all()
    assert not set(table["revealed_by"]) & set(table.index)


def test_missing_values_per_feature_add_up(report):
    table = quality.na_by_feature().set_index("column")
    assert table.index.tolist() == FEATURES
    causes = table[["legitimate_skip", "not_applicable", "nonresponse"]]
    X, _, _ = common.read_xy()
    assert causes.sum(axis=1).tolist() == X.isna().sum().tolist()
    assert causes.sum().to_dict() == report["missing"]["by_cause"]


def test_blocks_cover_the_features_once():
    blocks = quality.feature_blocks()
    assert sorted(blocks["column"]) == sorted(FEATURES)
    summary = quality.block_table()
    assert len(summary) == blocks["block"].nunique() == 25
    assert summary["features"].sum() == 131
    assert summary["na_cells"].sum() == 249_155
    assert summary["best_auc"].is_monotonic_decreasing


def test_blocks_follow_from_the_rank_correlations(raw):
    """Section 4.4 of the report states the method: average linkage on 1 - |Spearman|, cut at 0.6, no target."""
    columns = [*FEATURES, "ASDDrType_23"]  # the research grouped this column too
    codes = raw[columns].apply(pd.to_numeric)
    codes = codes.mask(codes.isin([95, 96, 99]))
    correlation = codes.fillna(codes.median()).corr("spearman").abs().to_numpy()
    distance = squareform((1 - correlation).round(12), checks=False)
    labels = fcluster(linkage(distance, "average"), 0.6, "distance")
    computed = {frozenset(part) for _, part in pd.Series(columns).groupby(labels)}
    stored = {frozenset(part) for _, part in quality.feature_blocks().groupby("block")["column"]}
    assert computed == stored | {frozenset(["ASDDrType_23"])}
