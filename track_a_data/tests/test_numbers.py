"""Every figure in the report and the slides must come from a file in results/ (A7)."""

import re

import pandas as pd
import pytest

from track_a_data.code import common, numbers, report_text, slides_text


TEXTS = {"report": report_text.all_texts(), "slides": slides_text.all_texts()}
PLACEHOLDER = re.compile(r"\{(\w*)\}")
# Digits that are names or fixed settings and not results.
NAMES = re.compile(
    r"\[[A-Z]\w+(?:, [A-Z]\w+)*\]"  # citation keys
    r"|\b(?:Tables?|Figs?\.|Figures?|Sects?\.|Sections?) [A-Z]?\d+(?:\.\d+)?[a-z]?"
    r"(?:(?:, | and | to )[A-Z]?\d+(?:\.\d+)?[a-z]?)*"
    r"|\b[\w-]*[A-Za-z][\w-]*\b"  # S0, RQ2, K8Q32, SHA-256
)
SETTINGS = {
    "2023",  # year of the survey
    "6 to 17", "6-17",  # age range of the sample and of one answer
    "0", "1", "95", "99",  # survey codes, columns of 0 and 1, mean 0 and SD 1
    "464 to 468", "464",  # seeds
    "0.001",  # tolerance, contract/DECISIONS.md section 2
    "90%",  # rule for sparse features, D2
    "20%",  # share of answers deleted in A5
    "0.6",  # distance at which the feature blocks were cut
}


@pytest.mark.parametrize("name, printed", [
    ("children", "32,934"),
    ("flourishing_share", "57.7%"),
    ("best_single_auc", "0.712"),
    ("na_contrasts", "six"),
    ("python", "3.11"),  # the other tracks ran another patch release
    ("sha256_start", "36bf8bfc0fc0"),
])
def test_number_is_read_from_its_file(name, printed):
    assert numbers.printed()[name] == printed


@pytest.mark.parametrize("name, file, row, column, form", [
    ("LogReg_S0_S1_auc", "strategy_effects_summary.csv",
     {"contrast": "S0_to_S1", "classifier": "LogReg"}, "mean_delta_auc", "{:.4f}"),
    ("kNN_S0_S1_auc", "strategy_effects_summary.csv",
     {"contrast": "S0_to_S1", "classifier": "kNN"}, "mean_delta_auc", "{:.4f}"),
    ("LogReg_S0_S1_children", "strategy_effects_summary.csv",
     {"contrast": "S0_to_S1", "classifier": "LogReg"}, "mean_delta_children", "{:.0f}"),
    ("LogReg_S0_S1_ca_464", "strategy_effects.csv",
     {"contrast": "S0_to_S1", "classifier": "LogReg", "seed": 464}, "delta_ca", "{:.3f}"),
    ("stress_HistGB_S3_auc", "stress_effects_summary.csv",
     {"contrast": "S1_to_S3", "classifier": "HistGB"}, "mean_delta_auc", "{:.4f}"),
    ("stress_kNN_S2_ca", "stress_effects_summary.csv",
     {"contrast": "S1_to_S2", "classifier": "kNN"}, "mean_delta_ca", "{:.4f}"),
])
def test_model_result_is_read_from_its_row(name, file, row, column, form):
    """Another processor may change the last digit, so the test reads the value and does not contain it."""
    table = pd.read_csv(common.RESULTS / file)
    for key, value in row.items():
        table = table[table[key].eq(value)]
    assert numbers.printed()[name] == form.format(abs(table[column].item()))


def test_fill_replaces_names_and_refuses_unknown_ones():
    assert numbers.fill("{children} children") == "32,934 children"
    with pytest.raises(KeyError):
        numbers.fill("{no_such_number}")


@pytest.mark.parametrize("document", TEXTS)
def test_texts_quote_only_registered_numbers(document):
    for text in TEXTS[document]:
        unknown = set(PLACEHOLDER.findall(text)) - set(numbers.SOURCES)
        assert not unknown, text


@pytest.mark.parametrize("document", TEXTS)
def test_texts_contain_no_typed_result(document):
    for text in TEXTS[document]:
        rest = PLACEHOLDER.sub("", text)
        for setting in sorted(SETTINGS, key=len, reverse=True):
            rest = re.sub(rf"(?<![\w.,]){re.escape(setting)}(?![\w%]|[.,]\d)", "", rest)
        rest = NAMES.sub("", rest)
        assert not re.search(r"\d", rest), text


def test_every_registered_number_is_quoted():
    quoted = {name for texts in TEXTS.values() for text in texts for name in PLACEHOLDER.findall(text)}
    assert set(numbers.SOURCES) == quoted


def test_number_list_names_the_file_and_field_of_every_number():
    table = numbers.table().set_index("name")
    assert set(table.index) == set(numbers.SOURCES)
    assert table.loc["children"].tolist() == ["32,934", "data_quality.json", "file.rows"]
    for file in table["file"].unique():
        assert (common.RESULTS / file).exists(), file
    stored = pd.read_csv(common.RESULTS / "report_numbers.csv", dtype="string", keep_default_na=False)
    pd.testing.assert_frame_equal(stored, numbers.table().astype("string"))
