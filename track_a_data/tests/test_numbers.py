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
    ("LogReg_S0_S1_auc", "0.0061"),
    ("kNN_S0_S1_auc", "0.0053"),
    ("LogReg_S0_S1_children", "171"),
    ("LogReg_S0_S1_ca_464", "0.007"),
    ("stress_HistGB_S3_auc", "0.0074"),
    ("stress_kNN_S2_ca", "0.0192"),
    ("best_single_auc", "0.712"),
    ("na_contrasts", "six"),
    ("python", "3.11"),  # the other tracks ran another patch release
    ("sha256_start", "36bf8bfc0fc0"),
])
def test_number_is_read_from_its_file(name, printed):
    assert numbers.printed()[name] == printed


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
