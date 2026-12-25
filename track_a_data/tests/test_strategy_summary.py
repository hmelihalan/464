"""Acceptance checks for the numbers behind Table 1."""

import pytest

from track_a_data.code import strategy_summary


@pytest.fixture(scope="module")
def summary():
    return strategy_summary.build()


def test_strategies_leave_no_missing_value(summary):
    outputs, _ = summary
    assert outputs["strategy"].tolist() == ["S0", "S1", "S2", "S3"]
    assert outputs["output_columns"].tolist() == [131, 392, 497, 392]
    assert outputs["nan_cells_left"].eq(0).all()


def test_fill_example_shows_what_children_without_special_education_get(summary):
    _, example = summary
    assert example.groupby("strategy")["children"].sum().eq(26_552).all()
    written = example.groupby("strategy")["written_code"].apply(list).to_dict()
    assert written == {"S0": ["3"], "S1": ["3"], "S2": ["MISSING"], "S3": ["1", "2", "3"]}
    meaning = example.set_index("written_code")["meaning"]
    assert meaning["MISSING"] == "Own level, no answer is written"
    assert set(meaning["3"]) == {"At age 6-17 years old"}
