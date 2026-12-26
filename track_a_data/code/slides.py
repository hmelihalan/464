"""A7: slides 5 to 10 and 23 of the presentation.

    python -m track_a_data.code.slides

The slide numbers are reserved in section 4.5 of the plan, so there are two
files: one starts at slide 5 and one at slide 23. The slides use the plain 16:9
Office theme with its fonts and text colors. When they are pasted into the joint
presentation, its theme replaces both. Text, tables and charts can be edited.
"""

from __future__ import annotations

import copy

import pptx
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt

from flourish import ROOT, STRATEGIES
from flourish.plotstyle import STRATEGY_COLORS
from track_a_data.code import tables
from track_a_data.code.common import FIGURES, REPORT, save_office_file
from track_a_data.code.figures import CAUSE_COLORS, CLASS_COLORS, STRATEGY_SUMMARY
from track_a_data.code.numbers import fill
from track_a_data.code.slides_text import SLIDES


OUTPUTS = {"slides_05_10.pptx": range(5, 11), "slide_23.pptx": range(23, 24)}
LEFT, TOP, WIDTH = 0.6, 1.5, 12.13  # inches, the area below the title
TEXT, ON_COLOR = MSO_THEME_COLOR.TEXT_1, MSO_THEME_COLOR.BACKGROUND_1
PLAIN_TABLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # "No Style, No Grid"
THOUSANDS = '0","000'  # #,##0 would print 18.990 on a Turkish computer
HEADING, BODY, SMALL = 20, 16, 12  # points
ALIGNMENT = {"l": PP_ALIGN.LEFT, "r": PP_ALIGN.RIGHT}


def _presentation(first: int):
    """Return an empty 16:9 presentation in the Office theme that starts at slide `first`."""
    presentation = pptx.Presentation()
    stretch = Inches(13.333) / presentation.slide_width
    presentation.slide_width = Inches(13.333)
    presentation.element.set("firstSlideNum", str(first))
    master = presentation.slide_master
    for shape in [*master.shapes, *(shape for layout in master.slide_layouts for shape in layout.shapes)]:
        if shape._element.spPr.find(qn("a:xfrm")) is not None:  # the others inherit their position
            shape.left, shape.width = int(shape.left * stretch), int(shape.width * stretch)
    title = next(shape for shape in master.placeholders if shape.placeholder_format.type == PP_PLACEHOLDER.TITLE)
    title.left, title.top, title.width, title.height = Inches(LEFT), Inches(0.4), Inches(WIDTH), Inches(0.85)
    title.text_frame.margin_left = 0
    style = master._element.find(qn("p:txStyles")).find(qn("p:titleStyle")).find(qn("a:lvl1pPr"))
    style.set("algn", "l")
    style.find(qn("a:defRPr")).attrib.update({"sz": "3200", "b": "1"})
    return presentation


def _write(paragraph, text: str, size: float, bold: bool = False, color=TEXT) -> None:
    run = paragraph.add_run()
    run.text = fill(text)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.theme_color = color


def _text(slide, name: str, box: tuple, lines: list[tuple], anchor=MSO_ANCHOR.TOP):
    """Add a text box. A line is (text, size, bold) or (text, size, bold, space before in points)."""
    shape = slide.shapes.add_textbox(*(Inches(value) for value in box))
    shape.name = name
    frame = shape.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for index, (text, size, bold, *before) in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_before = Pt(before[0] if before else 0)
        _write(paragraph, text, size, bold)
    return shape


def _box(slide, name: str, box: tuple, lines: list[tuple], fill_color=None, color=TEXT, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE):
    """Add a rectangle with text. Without a color it is light grey."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *(Inches(value) for value in box))
    shape.name = name
    shape.shadow.inherit = False
    shape.line.fill.background()
    shape.fill.solid()
    if fill_color is None:
        shape.fill.fore_color.theme_color = MSO_THEME_COLOR.BACKGROUND_1
        shape.fill.fore_color.brightness = -0.05
    else:
        shape.fill.fore_color.rgb = RGBColor.from_string(fill_color.removeprefix("#"))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    margin = Inches(0.25 if align == PP_ALIGN.LEFT else 0.08)
    frame.margin_left = frame.margin_right = margin
    frame.margin_top = frame.margin_bottom = Inches(0.2) if align == PP_ALIGN.LEFT else Inches(0.05)
    for index, (text, size, bold, *before) in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_before = Pt(before[0] if before else 0)
        _write(paragraph, text, size, bold, color)
    return shape


def _arrow(slide, start: tuple, end: tuple) -> None:
    connector = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *(Inches(value) for value in (*start, *end)))
    connector.name = "Arrow"
    connector.line.width = Pt(1.5)
    connector.line.color.theme_color = TEXT
    connector.line.color.brightness = 0.5
    connector.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle"/>'))
    connector.shadow.inherit = False


def _rule(cell, side: str, points: float, light: bool = False) -> None:
    """Draw one border of a cell: side T is the top and B the bottom."""
    tint = '<a:lumMod val="25000"/><a:lumOff val="75000"/>' if light else ""
    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<a:ln{side} {nsdecls("a")} w="{Pt(points)}"><a:solidFill><a:schemeClr val="tx1">{tint}</a:schemeClr>'
        f"</a:solidFill></a:ln{side}>"))


def _table(slide, name: str, box: tuple, rows: list[list[str]], shares: list[float], align: str,
           size: float = BODY) -> object:
    """Add a table with rules above and below the header and at the end, like the tables of the report."""
    left, top, width, row_height = box
    frame = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top), Inches(width),
                                   Inches(row_height * len(rows)))
    frame.name = name
    table = frame.table
    table._tbl.tblPr.find(qn("a:tableStyleId")).text = PLAIN_TABLE
    table.horz_banding = False
    for column, share in zip(table.columns, shares):
        column.width = Inches(width * share)
    for number, (row, texts) in enumerate(zip(table.rows, rows)):
        row.height = Inches(row_height)
        for cell, text, how in zip(row.cells, texts, align):
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.13)
            cell.text_frame.paragraphs[0].alignment = ALIGNMENT[how]
            _write(cell.text_frame.paragraphs[0], text, size, number == 0)
            if number == 0:
                _rule(cell, "T", 1.5)
            last = number == len(rows) - 1
            _rule(cell, "B", 1.5 if last else 0.75, light=0 < number < len(rows) - 1)
    return table


def _chart(slide, kind, box: tuple, title: str, alt: str, values: dict[str, int], colors: list[str]):
    """Add a bar chart with one bar per category, its value as label and no value axis."""
    data = CategoryChartData(number_format=THOUSANDS)
    data.categories = list(values)
    data.add_series(title, list(values.values()))
    frame = slide.shapes.add_chart(kind, *(Inches(value) for value in box), data)
    frame.name = title
    frame._element.nvGraphicFramePr.cNvPr.set("descr", fill(alt))
    chart = frame.chart
    chart.font.size = Pt(BODY)
    chart.font.color.theme_color = TEXT
    chart.has_legend = False
    chart.has_title = True
    _write(chart.chart_title.text_frame.paragraphs[0], title, BODY, bold=True)
    chart.value_axis.visible = False
    chart.value_axis.has_major_gridlines = False
    chart.value_axis.minimum_scale = 0
    chart.category_axis.format.line.color.theme_color = TEXT
    chart.category_axis.format.line.color.brightness = 0.5
    chart.category_axis.has_major_gridlines = False
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    plot.data_labels.show_value = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    for point, color in enumerate(colors):
        bar = plot.series[0].points[point].format.fill
        bar.solid()
        bar.fore_color.rgb = RGBColor.from_string(color.removeprefix("#"))
    return chart


def _pairs(items: list[str]) -> list[tuple[str, str]]:
    return list(zip(items[::2], items[1::2]))


def _target(slide, texts: dict) -> None:
    target = tables.quality()["target"]
    for index, (fact, detail) in enumerate(_pairs(texts["facts"])):
        _text(slide, f"Fact {index + 1}", (LEFT, TOP + 0.1 + index * 1.6, 6.1, 1.4),
              [(fact, HEADING, True), (detail, BODY, False, 4)])
    _chart(slide, XL_CHART_TYPE.COLUMN_CLUSTERED, (7.2, TOP, 5.53, 4.9), texts["chart"], texts["chart_alt"],
           {"Flourishing (1)": target["flourishing"], "Not flourishing (0)": target["not_flourishing"]},
           [CLASS_COLORS["flourishing"], CLASS_COLORS["not_flourishing"]])
    _text(slide, "Source", (LEFT, 6.6, 9, 0.3), [(texts["source"], SMALL, False)])


def _features(slide, texts: dict) -> None:
    content = tables.exclusion_groups()
    groups = {row[0]: [row[1], row[0], row[3]] for row in content.rows}
    order = ["Kept features", "Exact duplicates", "Survey design", "Too few values", "Row number", "Target"]
    _table(slide, "Columns by group", (LEFT, TOP, 7.75, 0.66), [texts["header"], *(groups[name] for name in order)],
           [0.155, 0.265, 0.58], "rll")
    question, *answers = texts["panel"]
    _box(slide, "Leakage check", (8.75, TOP, 3.98, 4.62),
         [(question, HEADING, True), *((answer, 18, False, 14) for answer in answers)], align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP)


def _missing_values(slide, texts: dict) -> None:
    causes = tables.quality()["missing"]["by_cause"]
    _text(slide, "Main result", (LEFT, TOP + 0.2, 4.4, 3.0),
          [(texts["number"], 72, True), (texts["number_label"], HEADING, False, 4)])
    order = ["not_applicable", "legitimate_skip", "nonresponse"]
    chart = _chart(slide, XL_CHART_TYPE.BAR_CLUSTERED, (5.9, TOP, 6.83, 3.5), texts["chart"], texts["chart_alt"],
                   dict(zip(texts["categories"], (causes[cause] for cause in order))),
                   [CAUSE_COLORS[cause] for cause in order])
    chart.category_axis.reverse_order = True
    label, example = texts["example"]
    box = _box(slide, "Example", (LEFT, 5.3, WIDTH, 1.1), [(label, 18, True)], align=PP_ALIGN.LEFT)
    _write(box.text_frame.paragraphs[0], f" {example}", 18)


def _pipeline(slide, texts: dict) -> None:
    width, gap = 2.65, 0.51
    lefts = [LEFT + index * (width + gap) for index in range(4)]
    centers = [left + width / 2 for left in lefts]
    first, second, third, last = TOP, 3.05, 4.95, 6.35
    for left, (title, detail) in zip(lefts, _pairs(texts["boxes"])):
        _box(slide, title, (left, first, width, 1.05), [(title, 18, True), (detail, 14, False)])
    for left in lefts[1:]:
        _arrow(slide, (left - gap, first + 0.52), (left, first + 0.52))
    _arrow(slide, (centers[3], first + 1.05), (centers[3], second))
    title, detail = texts["strategies"]
    _box(slide, title, (LEFT, second, WIDTH, 1.4), [])
    _text(slide, f"{title}, text", (LEFT + 0.25, second, 3.0, 1.4), [(title, 18, True), (detail, 14, False)],
          MSO_ANCHOR.MIDDLE)
    for index, (name, short) in enumerate(STRATEGY_SUMMARY.items()):
        _box(slide, name, (3.95 + index * 2.18, second + 0.2, 2.05, 1.0), [(name, 18, True), (short, 14, False)],
             STRATEGY_COLORS[name], ON_COLOR)
    for left, center, (title, detail) in zip(lefts, centers, _pairs(texts["analyses"])):
        _arrow(slide, (center, second + 1.4), (center, third))
        _box(slide, title, (left, third, width, 0.95), [(title, 18, True), (detail, 14, False)])
    _text(slide, "Research question", (LEFT, last, 11.2, 0.4), [(texts["question"], 18, True)])


def _strategies(slide, texts: dict) -> None:
    rows = [[*row[:4], example] for row, example in zip(tables.strategies().rows, texts["example"])]
    table = _table(slide, "Strategies", (LEFT, TOP, WIDTH, 0.55), [texts["header"], *rows],
                   [0.09, 0.26, 0.26, 0.09, 0.30], "lllrl")
    for index, name in enumerate(STRATEGIES, start=1):
        cell = table.cell(index, 0)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string(STRATEGY_COLORS[name].removeprefix("#"))
        run = cell.text_frame.paragraphs[0].runs[0]
        run.font.color.theme_color, run.font.bold = ON_COLOR, True
    for index, (step, meaning) in enumerate(_pairs(texts["steps"])):
        _box(slide, step, (LEFT + index * 4.145, 5.15, 3.84, 1.15), [(step, 22, True), (meaning, BODY, False)])


def _effects(slide, texts: dict) -> None:
    picture = slide.shapes.add_picture(str(FIGURES / "fig03_strategy_effects.png"), Inches(LEFT), Inches(1.35),
                                       height=Inches(5.1))
    picture.name = "Figure 3"
    picture._element.nvPicPr.cNvPr.set("descr", fill(texts["picture_alt"]))
    lines = []
    for index, (point, detail) in enumerate(_pairs(texts["points"])):
        lines += [(point, 18, True, 18 if index else 0), (detail, BODY, False, 3)]
    _text(slide, "Findings", (7.9, TOP, 4.83, 4.8), lines)
    _text(slide, "Definition", (LEFT, 6.6, 9, 0.3), [(texts["source"], SMALL, False)])


def _limitations(slide, texts: dict) -> None:
    for index, name in enumerate(("limits", "use")):
        heading, *points = texts[name]
        box = _box(slide, heading, (LEFT + index * 6.215, TOP, 5.915, 4.0),
                   [(heading, 22, True), *((point, 18, False, 18) for point in points)], align=PP_ALIGN.LEFT,
                   anchor=MSO_ANCHOR.TOP)
        for paragraph in box.text_frame.paragraphs[1:]:
            properties = paragraph._p.get_or_add_pPr()
            properties.set("marL", "285750")
            properties.set("indent", "-285750")
            properties.append(parse_xml(f'<a:buFont {nsdecls("a")} typeface="Arial"/>'))
            properties.append(parse_xml(f'<a:buChar {nsdecls("a")} char="•"/>'))


DRAW = {5: _target, 6: _features, 7: _missing_values, 8: _pipeline, 9: _strategies, 10: _effects, 23: _limitations}


def build(numbers) -> object:
    """Return a presentation with the slides that have these consecutive numbers."""
    presentation = _presentation(numbers[0])
    layout = next(layout for layout in presentation.slide_layouts if layout.name == "Title Only")
    field = next(shape for shape in layout.placeholders if shape.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER)
    for number in numbers:
        item = SLIDES[number]
        slide = presentation.slides.add_slide(layout)
        slide.shapes.title.text_frame.text = fill(item.title)
        DRAW[number](slide, item.texts)
        # python-pptx does not copy the slide number from the layout.
        element = copy.deepcopy(field._element)
        element.find(".//" + qn("a:t")).text = str(number)
        element.nvSpPr.cNvPr.set("id", str(max(shape.shape_id for shape in slide.shapes) + 1))
        slide.shapes._spTree.append(element)
        slide.notes_slide.notes_text_frame.text = f"{fill(item.notes)}\n\nSources: {item.sources}"
    presentation.core_properties.title = f"CENG 464 project: slides {', '.join(map(str, numbers))}"
    return presentation


def main() -> None:
    for name, numbers in OUTPUTS.items():
        save_office_file(build(numbers), REPORT / name)
        print(f"Wrote {(REPORT / name).relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
