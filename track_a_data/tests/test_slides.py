"""Acceptance checks for slides 5 to 10 and 23 (A7)."""

import re

import pptx
import pytest
from pptx.oxml.ns import qn

from track_a_data.code import common, slides


EXPECTED = {"slides_05_10.pptx": range(5, 11), "slide_23.pptx": range(23, 24)}


@pytest.fixture(scope="module", params=EXPECTED)
def deck(request):
    return request.param, pptx.Presentation(common.REPORT / request.param)


def texts(slide):
    return [node.text for node in slide._element.iter(qn("a:t"))]


def test_slides_carry_the_reserved_numbers(deck):
    name, presentation = deck
    first = int(presentation.element.get("firstSlideNum"))
    assert list(range(first, first + len(presentation.slides))) == list(EXPECTED[name])
    for number, slide in enumerate(presentation.slides, start=first):
        field = [node for node in slide._element.iter(qn("a:fld")) if node.get("type") == "slidenum"]
        assert [node.findtext(qn("a:t")) for node in field] == [str(number)]


def test_format_is_16_to_9(deck):
    _, presentation = deck
    assert presentation.slide_width * 9 == pytest.approx(presentation.slide_height * 16, rel=1e-3)


def test_every_slide_has_a_title_and_notes_with_sources(deck):
    _, presentation = deck
    for slide in presentation.slides:
        assert 10 < len(slide.shapes.title.text_frame.text) < 70
        notes = slide.notes_slide.notes_text_frame.text
        files = re.findall(r"results/([\w.]+)", notes)
        assert files, slide.shapes.title.text_frame.text
        assert all((common.RESULTS / file.rstrip(".")).exists() for file in files), files


def test_shapes_stay_on_the_slide_and_text_is_readable(deck):
    _, presentation = deck
    for slide in presentation.slides:
        for shape in slide.shapes:
            assert shape.left >= 0 and shape.top >= 0, shape.name
            assert shape.left + shape.width <= presentation.slide_width, shape.name
            assert shape.top + shape.height <= presentation.slide_height, shape.name
        sizes = [int(node.get("sz")) for node in slide._element.iter(qn("a:rPr"), qn("a:defRPr")) if node.get("sz")]
        assert all(size >= 1200 for size in sizes)


def test_pictures_and_charts_have_an_alternative_text(deck):
    _, presentation = deck
    for slide in presentation.slides:
        for shape in slide.shapes:
            if shape.has_chart or shape.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
                assert len(shape._element.xpath(".//p:cNvPr")[0].get("descr", "")) > 20


def test_file_names_no_author(deck):
    _, presentation = deck
    assert not presentation.core_properties.author and not presentation.core_properties.last_modified_by


def test_no_placeholder_is_left(deck):
    _, presentation = deck
    for slide in presentation.slides:
        assert not any("{" in text for text in [*texts(slide), slide.notes_slide.notes_text_frame.text])


def test_stored_slides_are_the_ones_that_the_code_builds(deck, office_parts, tmp_path):
    name, _ = deck
    common.save_office_file(slides.build(EXPECTED[name]), tmp_path / name)
    assert office_parts(common.REPORT / name) == office_parts(tmp_path / name)
