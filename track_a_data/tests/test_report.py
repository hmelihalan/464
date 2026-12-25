"""Acceptance checks for the report sections (A7)."""

import re

import docx
import pandas as pd
import pytest
from docx.oxml.ns import qn

from track_a_data.code import common, report, report_text


REPORT = common.REPORT / "report_sections.docx"
LABEL = re.compile(r"(Table|Fig\.) ([A-Z]?\d+[a-z]?)\.")
KEY = re.compile(r"[A-Z][A-Za-z]+\d{4}")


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
        "3", "3.1", "3.2", "4", "4.1", "4.2", "4.3", "4.4", "5", "5.1", "7", "7.1", "", ""]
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
    assert {("Table", "1"), ("Table", "3"), ("Table", "4"), ("Table", "5"), ("Table", "A1"),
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


def test_pictures_have_an_alternative_text_and_fit_the_column(document):
    pictures = list(document.element.body.iter(qn("wp:inline")))
    assert len(pictures) == 10
    for picture in pictures:
        assert len(picture.docPr.get("descr")) > 20
        assert picture.extent.cx <= report.TEXT_WIDTH


def test_column_names_are_never_hyphenated(document):
    """Word leaves a run without proofing in one piece, so no name gets a hyphen that is not part of it."""
    runs = [run for paragraph in document.paragraphs for run in paragraph.runs if re.search(r"\w_\w", run.text)]
    assert {"flourishing_all4", "FamResilience_23", "data_dictionary"} <= {run.text for run in runs}
    assert all(run.font.no_proof for run in runs)


def test_no_placeholder_or_personal_data_is_left(document, body):
    assert not any("{" in text or "}" in text for _, text, *_ in body)
    properties = document.core_properties
    assert (properties.author, properties.last_modified_by) == ("", "")


def test_every_citation_key_has_a_checked_reference(body):
    cited = {key for _, text, *_ in body for group in re.findall(r"\[([^\]]+)\]", text) for key in KEY.findall(group)}
    references = pd.read_csv(common.REPORT / "references.csv").set_index("key")
    assert cited == set(references.index)
    assert references[["reference", "url", "supports", "checked"]].notna().all().all()
