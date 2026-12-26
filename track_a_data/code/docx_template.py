"""Turn the course's report template (.docm) into a macro-free .docx without body text.

    python -m track_a_data.code.docx_template "docs/odev/Course Project - Report - v00g.docm"

python-docx cannot open a .docm file, and docs/odev/ is not in Git. The result,
report/lncs_template.docx, is in Git, so this step runs only when the template
changes. All styles, numbering and page settings stay as they are.
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

from flourish import ROOT
from track_a_data.code.common import REPORT


TEMPLATE = REPORT / "lncs_template.docx"
DOCM_TYPE = "application/vnd.ms-word.document.macroEnabled.main+xml"
DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
# Macros, the ribbon that calls them, and the form data behind it.
DROPPED = re.compile(r"^(word/vbaProject\.bin|word/vbaData\.xml|customUI/|customXml/|word/_rels/vbaProject)")
CORE_PROPERTIES = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>LNCS report template without macros</dc:title>'
    '</cp:coreProperties>'
)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _without_dropped_parts(name: str, xml: bytes) -> bytes:
    """Remove the entries of dropped parts from [Content_Types].xml or a .rels file."""
    root = etree.fromstring(xml)
    for entry in list(root):
        target = (entry.get("PartName") or entry.get("Target") or "").lstrip("/").removeprefix("../")
        in_package = target if name != "word/_rels/document.xml.rels" or "/" in target else f"word/{target}"
        is_sample_link = entry.get("TargetMode") == "External"
        if DROPPED.match(in_package) or is_sample_link or entry.get("Extension") in {"bin", "ICO"}:
            root.remove(entry)
        elif entry.get("ContentType") == DOCM_TYPE:
            entry.set("ContentType", DOCX_TYPE)
        elif entry.get("ContentType") == "image/.png":
            entry.set("ContentType", "image/png")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _empty_body(xml: bytes) -> bytes:
    """Keep only the page settings of the body."""
    root = etree.fromstring(xml)
    body = root.find(f"{W}body")
    for child in list(body):
        if child.tag != f"{W}sectPr":
            body.remove(child)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def convert(source: Path, target: Path = TEMPLATE) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source) as docm, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as docx:
        for item in docm.infolist():
            if DROPPED.match(item.filename):
                continue
            content = docm.read(item)
            if item.filename == "[Content_Types].xml" or item.filename.endswith(".rels"):
                content = _without_dropped_parts(item.filename, content)
            elif item.filename == "word/document.xml":
                content = _empty_body(content)
            elif item.filename == "docProps/core.xml":
                content = CORE_PROPERTIES.encode()
            docx.writestr(zipfile.ZipInfo(item.filename), content, zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    convert(Path(sys.argv[1]))
    print(f"Wrote {TEMPLATE.relative_to(ROOT).as_posix()}")
