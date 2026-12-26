"""Acceptance checks for the report sections (A7)."""

import json
import re

import docx
import pandas as pd
import pytest
from docx.oxml.ns import qn

from track_a_data.code import common, report, report_text, slides_text, tables


REPORT = common.REPORT / "report_sections.docx"
LABEL = re.compile(r"(Table|Fig\.) ([A-Z]?\d+[a-z]?)\.")


@pytest.fixture(scope="module")
def document():
    return docx.Document(REPORT)


@pytest.fixture(scope="module")
def body(document):
    """Return (style, text, has picture, is table) for every block in reading order."""
    blocks = []
    for element in document.element.body.iterchildren(qn("w:p"), qn("w:tbl")):
        is_table = element.tag == qn("w:tbl")
        style = "" if is_table else docx.text.paragraph.Paragraph(element, document).style.name
        text = "".join(node.text or "" for node in element.iter(qn("w:t")))
        blocks.append((style, text, next(element.iter(qn("w:drawing")), None) is not None, is_table))
    return blocks


def test_stored_report_is_the_one_that_the_code_builds(office_parts, tmp_path):
    common.save_office_file(report.build(), tmp_path / "report.docx")
    assert office_parts(REPORT) == office_parts(tmp_path / "report.docx")


def test_sections_carry_the_reserved_numbers(document):
    numbering = document.part.numbering_part.element
    start = {num.numId: num.find(f"{qn('w:lvlOverride')}/{qn('w:startOverride')}") for num in numbering.num_lst}
    numbers, section, subsection = [], 0, 0
    for paragraph in document.paragraphs:
        if paragraph.style.name not in ("heading1", "heading2"):
            continue
        number = paragraph._p.pPr.numPr.numId.val
        if number == 0:
            numbers.append(("", paragraph.text))
        elif paragraph.style.name == "heading1":
            section, subsection = int(start[number].get(qn("w:val"))), 0
            numbers.append((str(section), paragraph.text))
        else:
            subsection += 1
            numbers.append((f"{section}.{subsection}", paragraph.text))
    assert [number for number, _ in numbers] == [
        "3", "3.1", "3.2", "4", "4.1", "4.2", "4.3", "4.4", "5", "5.1", "7", "7.1", "", "", ""]
    expected = [item for item in [*report_text.CONTENT, *report_text.APPENDIX] if isinstance(item, report_text.Heading)]
    assert numbers == [(item.number, item.title) for item in expected]


def test_captions_stand_above_tables_and_below_figures(body):
    styles = [style for style, *_ in body]
    for position, (style, text, has_picture, is_table) in enumerate(body):
        if is_table:
            assert styles[position - 1] == "tablecaption"
        if has_picture:
            assert styles[position + 1] == "figurecaption"
    assert styles.count("tablecaption") == sum(is_table for *_, is_table in body)
    assert styles.count("figurecaption") == sum(has_picture for _, _, has_picture, _ in body)


def test_reserved_tables_and_figures_are_present_and_cited(body):
    captions = [LABEL.match(text).groups() for style, text, *_ in body if style in ("tablecaption", "figurecaption")]
    assert {("Table", "1"), ("Table", "3"), ("Table", "4"), ("Table", "5"), ("Table", "A1"), ("Table", "A2"),
            ("Fig.", "1"), ("Fig.", "2a"), ("Fig.", "2b"), ("Fig.", "3")} <= set(captions)
    assert len(captions) == len(set(captions))
    prose = " ".join(text for style, text, _, is_table in body
                     if not is_table and style not in ("tablecaption", "figurecaption"))
    for kind, number in captions:
        name = "Table" if kind == "Table" else r"(?:Fig\.|Figure)"
        assert re.search(rf"{name} {number}(?![\w])", prose), f"{kind} {number} is not cited"


def test_tables_are_word_tables_with_a_repeated_header(document):
    for table in document.tables:
        assert table.rows[0]._tr.trPr.find(qn("w:tblHeader")) is not None
    assert max(len(table.rows) for table in document.tables) == 156


def test_table_properties_have_the_order_of_the_word_schema(document):
    """Word reads another order too, but other programs may refuse the file."""
    order = ["tblStyle", "tblW", "jc", "tblLayout", "tblCellMar", "tblLook"]
    for table in document.tables:
        names = [child.tag.split("}")[1] for child in table._tbl.tblPr]
        assert names == sorted(names, key=order.index)


def test_pictures_have_an_alternative_text_and_fit_the_column(document):
    pictures = list(document.element.body.iter(qn("wp:inline")))
    assert len(pictures) == 11
    for picture in pictures:
        assert len(picture.docPr.get("descr")) > 20
        assert picture.extent.cx <= report.TEXT_WIDTH


def test_column_names_are_never_hyphenated(document):
    """Word leaves a run without proofing in one piece, so no name gets a hyphen that is not part of it."""
    runs = [run for paragraph in document.paragraphs for run in paragraph.runs if re.search(r"\w_\w", run.text)]
    assert {"flourishing_all4", "FamResilience_23", "data_dictionary"} <= {run.text for run in runs}
    assert all(run.font.no_proof for run in runs)


def test_pages_in_the_attribute_list_name_their_document():
    pages = {row[1]: row[6] for row in tables.dictionary().rows}
    assert pages["K8Q31"] == "T56; C16"  # topical variable list, codebook
    assert pages["mhneeds_23"] == "C70; C71"
    assert pages["SC_CSHCN"] == "S2"  # screener variable list
    assert pages["child_id"] == "Sect. 2.3"  # paper of the dataset authors
    assert all(re.fullmatch(r"[CST]\d+(?:; [CST]\d+)*|Sect\. .+", page) for page in pages.values())


def test_no_placeholder_or_personal_data_is_left(document, body):
    assert not any("{" in text or "}" in text for _, text, *_ in body)
    properties = document.core_properties
    assert (properties.author, properties.last_modified_by) == ("", "")


def test_every_citation_key_has_a_checked_reference(body):
    cited = {key for _, text, *_ in body for group in re.findall(r"\[([^\]]+)\]", text) for key in group.split(", ")}
    references = pd.read_csv(common.REPORT / "references.csv").set_index("key")
    assert cited == set(references.index)
    assert {"Arcos2026", "Bethell2019", "Census2025", "HRSAGuide"} < cited  # the keys of Track B's reference list
    assert references[["reference", "url", "supports", "checked"]].notna().all().all()


def test_findings_in_words_agree_with_the_results():
    """Sect. 5.1 and slide 10 state these findings without quoting a number."""
    summary = pd.read_csv(common.RESULTS / "strategy_effects_summary.csv").set_index(["contrast", "classifier"])
    effect = summary[["verdict_auc", "verdict_ca"]].eq("effect")
    assert effect.index[effect.all(axis=1)].tolist() == [("S0_to_S1", "LogReg"), ("S0_to_S1", "kNN")]
    assert effect.any(axis=1).sum() == 2
    means = summary[["mean_delta_auc", "mean_delta_ca"]]
    assert means.loc[("S0_to_S1", "LogReg")].gt(0).all()  # "raises", "+"
    assert means.loc[("S0_to_S1", "kNN")].lt(0).all()  # "lowers", "−"
    missing_values = summary.drop(index="S0_to_S1", level="contrast")
    largest = missing_values.loc[missing_values["mean_delta_ca"].abs().idxmax()]
    assert largest.name[1] == "kNN" and largest["seeds_with_same_sign_ca"] < 5
    assert largest["mean_delta_ca"] / largest["sd_delta_ca"] == pytest.approx(1, abs=0.2)
    gap = pd.read_csv(common.RESULTS / "classifier_gap.csv").set_index("strategy")
    for metric in ("auc", "ca"):
        assert gap[f"mean_gap_{metric}"].gt(0).to_dict() == {"S0": False, "S1": True, "S2": True, "S3": True}
        assert gap[f"seeds_with_same_sign_{metric}"].eq(5).all()
    lead = gap["mean_gap_auc"].drop("S0")
    assert (lead.idxmin(), lead.idxmax()) == ("S2", "S1")  # the range in the text
    context = json.loads((common.RESULTS / "strategy_effects_context.json").read_text(encoding="utf-8"))
    fold_sd = pd.Series(context["fold_sd_auc"])
    assert (fold_sd.idxmin(), fold_sd.idxmax()) == ("LogReg", "kNN")  # the range in Sect. 3.2
    deltas = pd.read_csv(common.RESULTS / "strategy_effects.csv")
    encoding = deltas[deltas["contrast"].eq("S0_to_S1") & deltas["classifier"].eq("LogReg")]
    assert encoding.set_index("seed")["delta_ca"].idxmax() == 464


def test_demographic_gaps_agree_with_the_columns():
    """Sect. 7.1 and slide 23 may call data missing only when no column of the file is about them."""
    dictionary = pd.read_csv(common.RESULTS / "data_dictionary.csv").set_index("column")
    described = dictionary.index + " " + dictionary["label_en"]
    for word in ("sex", "race", "insurance"):
        assert not described.str.contains(rf"\b{word}\b", case=False).any(), word
    about_income = dictionary[described.str.contains("income", case=False)]
    assert about_income.index.tolist() == ["ACEincome_23"]  # a copy of the feature ACE1
    assert dictionary.loc["ACE1", ["label_en", "role"]].tolist() == [about_income["label_en"].item(), "predictor"]
    mentions = [text for text in [*report_text.all_texts(), *slides_text.all_texts()] if "income" in text.lower()]
    assert mentions and all("direct" in text for text in mentions)


def test_findings_of_the_stress_test_agree_with_the_results():
    """Sect. 5.1 and slide 10 state these findings in words. The quoted range belongs to the two named rows."""
    summary = pd.read_csv(common.RESULTS / "stress_effects_summary.csv").set_index(["contrast", "classifier"])
    own_level, random_draw = summary.loc["S1_to_S2"], summary.loc["S1_to_S3"].loc[["LogReg", "HistGB"]]
    means = own_level[["mean_delta_auc", "mean_delta_ca"]]
    assert means.gt(0).all(axis=None)
    assert means.stack().idxmax() == ("kNN", "mean_delta_ca")
    assert own_level[["verdict_auc", "verdict_ca"]].eq("effect").to_numpy().sum() == 3
    assert random_draw["mean_delta_auc"].lt(0).all() and random_draw["verdict_auc"].eq("effect").all()
    draw_for_knn = summary.loc[("S1_to_S3", "kNN")]
    assert draw_for_knn["mean_delta_ca"] > 0 and draw_for_knn["verdict_ca"] == "effect"
    change = pd.read_csv(common.RESULTS / "stress_mcar20.csv").set_index(["strategy", "classifier"])
    assert change["mean_delta_auc"].max() < 0
    assert (change["mean_delta_auc"].idxmax(), change["mean_delta_auc"].idxmin()) == (("S0", "LogReg"), ("S1", "kNN"))
    for metric in ("auc_after", "ca_after"):
        assert change.loc[["S1", "S2", "S3"], metric].unstack("strategy").idxmax(axis=1).eq("S2").all()
