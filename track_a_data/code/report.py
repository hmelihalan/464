"""A7: report/report_sections.docx, the report sections of Track A in the course template.

    python -m track_a_data.code.report

The text is in report_text.py and the tables are in tables.py. Paragraphs,
captions and headings use the styles of the template, so the sections can be
pasted into the joint report without new formatting.
"""

from __future__ import annotations

import re

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from flourish import ROOT
from track_a_data.code import tables
from track_a_data.code.common import FIGURES, REPORT, save_office_file
from track_a_data.code.docx_template import TEMPLATE
from track_a_data.code.numbers import fill
from track_a_data.code.report_text import APPENDIX, CONTENT, Figure, Heading, Paragraph


OUTPUT = REPORT / "report_sections.docx"
TEXT_WIDTH = Cm(12.2)
HEADING_NUMBERING = 2  # abstractNumId of "1", "1.1" in the template
FONT_SIZES = {"Table 1": 9, "Table A1": 6.5}  # the others use 8
ALIGNMENT = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}
LONG_TABLE = 12  # rows; a shorter table stays on one page
COLUMN_NAME = re.compile(r"(\w+_\w+)")
AFTER_HYPHENS = ("w:spacing", "w:ind", "w:contextualSpacing", "w:jc", "w:rPr")  # order of the schema


def _numbering_from(document, first: str) -> int:
    """Return a numbering of the template's headings that starts at section `first`."""
    numbering = document.part.numbering_part.element
    number = numbering.add_num(HEADING_NUMBERING)
    number.add_lvlOverride(ilvl=0).add_startOverride(int(first))
    return number.numId


def _add_heading(document, item: Heading, numbering: int) -> None:
    paragraph = document.add_paragraph(item.title, style=f"heading{item.level}")
    properties = paragraph._p.get_or_add_pPr().get_or_add_numPr()
    properties.get_or_add_numId().val = numbering
    if numbering:
        properties.get_or_add_ilvl().val = item.level - 1


def _add_text(paragraph, text: str, size: float | None = None) -> None:
    """Add text with its numbers. Word does not hyphenate the runs that are marked as not to be proofed."""
    for part in COLUMN_NAME.split(fill(text)):
        if part:
            font = paragraph.add_run(part).font
            font.no_proof = COLUMN_NAME.fullmatch(part) is not None or None
            font.size = Pt(size) if size else None


def _add_paragraph(document, item: Paragraph) -> None:
    paragraph = document.add_paragraph(style="p1a" if item.first else "Normal")
    if item.lead:
        paragraph.add_run(f"{item.lead} ").style = "heading3"
    _add_text(paragraph, item.text)


def _add_caption(document, style: str, label: str, text: str):
    paragraph = document.add_paragraph(style=style)
    paragraph.add_run(f"{label}.").bold = True
    _add_text(paragraph, f" {text}")
    return paragraph


def _border(cell, **sides: int) -> None:
    borders = OxmlElement("w:tcBorders")
    for side, width in sides.items():
        line = OxmlElement(f"w:{side}")
        for name, value in (("val", "single"), ("sz", str(width)), ("space", "0"), ("color", "000000")):
            line.set(qn(f"w:{name}"), value)
        borders.append(line)
    cell._tc.get_or_add_tcPr().append(borders)


def _add_table(document, content: tables.Table) -> None:
    """Add a table in the look of the template: rules above and below the header and at the end."""
    _add_caption(document, "tablecaption", content.number, content.title)
    rows = [content.header, *content.rows]
    size = FONT_SIZES.get(content.number, 8)
    table = document.add_table(len(rows), len(content.header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    margins = OxmlElement("w:tblCellMar")
    for side in ("left", "right"):
        margin = OxmlElement(f"w:{side}")
        margin.set(qn("w:w"), "50")
        margin.set(qn("w:type"), "dxa")
        margins.append(margin)
    table._tbl.tblPr.find(qn("w:tblLook")).addprevious(margins)
    widths = [int(TEXT_WIDTH * share) for share in content.widths]
    for column, width in zip(table.columns, widths):
        column.width = width
    for index, (row, texts) in enumerate(zip(table.rows, rows)):
        properties = row._tr.get_or_add_trPr()
        properties.append(OxmlElement("w:cantSplit"))
        if index == 0:
            properties.append(OxmlElement("w:tblHeader"))
        for cell, text, width, align in zip(row.cells, texts, widths, content.align):
            cell.width = width
            paragraph = cell.paragraphs[0]
            paragraph.alignment = ALIGNMENT[align]
            layout = paragraph.paragraph_format
            layout.first_line_indent = 0
            layout.line_spacing = Pt(1.2 * size)
            layout.space_before = layout.space_after = Pt(1.5)
            layout.keep_with_next = len(rows) <= LONG_TABLE and index < len(rows) - 1
            paragraph._p.get_or_add_pPr().insert_element_before(OxmlElement("w:suppressAutoHyphens"), *AFTER_HYPHENS)
            run = paragraph.add_run(text)
            run.font.size = Pt(size)
            run.bold = index == 0 or None
            if index == 0:
                _border(cell, top=12, bottom=6)
            elif index == len(rows) - 1:
                _border(cell, bottom=12)
    note = document.add_paragraph(style="p1a")
    note.paragraph_format.space_before = Pt(3)
    note.paragraph_format.space_after = Pt(10)
    if content.note:
        _add_text(note, content.note, size=8)


def _add_figure(document, item: Figure) -> None:
    paragraph = document.add_paragraph(style="image")
    paragraph.paragraph_format.keep_with_next = True
    picture = paragraph.add_run().add_picture(str(FIGURES / f"{item.file}.png"), width=Cm(item.width))
    picture._inline.docPr.set("descr", fill(item.alt))
    picture._inline.docPr.set("name", f"Fig. {item.number}")
    _add_caption(document, "figurecaption", f"Fig. {item.number}", item.caption)


def build():
    document = docx.Document(TEMPLATE)
    numbering = 0
    for item in [*CONTENT, *APPENDIX]:
        if isinstance(item, Heading):
            if item.level == 1:
                numbering = _numbering_from(document, item.number) if item.number else 0
            _add_heading(document, item, numbering)
        elif isinstance(item, Paragraph):
            _add_paragraph(document, item)
        elif isinstance(item, Figure):
            _add_figure(document, item)
        else:
            _add_table(document, item.build())
    document.core_properties.title = "CENG 464 project report: sections 3.1, 3.2, 4, 5.1 and 7.1"
    return document


def main() -> None:
    save_office_file(build(), OUTPUT)
    print(f"Wrote {OUTPUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
