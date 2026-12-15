"""Compare K-question codes in the curated CSV with Census 2023 options."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


DATA = Path("data/interim/nsch_2023_unique_columns.csv")
TOPICAL = Path("references/2023-NSCH-Topical-Variable-List.pdf")
SCREENER = Path("references/2023-NSCH-Screener-Variable-List.pdf")
OUTPUT = Path("data/interim/k_question_value_audit.csv")
LONG_OUTPUT = Path("data/interim/k_question_value_mapping.csv")
JSON_OUTPUT = Path("data/interim/k_question_value_tables.json")
HEADING = re.compile(r"(?m)^([A-Z][A-Z0-9_]+) - ")
OPTION = re.compile(r"(?m)^\s*(\d+)\s*=\s*(.+?)\s*$")


def pdf_text(path: Path) -> tuple[str, list[tuple[int, int]]]:
    pages = []
    spans = []
    total = 0
    for number, page in enumerate(PdfReader(path).pages, 1):
        part = page.extract_text() or ""
        pages.append(part)
        spans.append((total, number))
        total += len(part) + 1
    return "\n".join(pages), spans


def section_for(text: str, name: str, spans: list[tuple[int, int]]) -> tuple[str, int]:
    match = re.search(rf"(?m)^{re.escape(name)} - ", text)
    if not match:
        raise ValueError(f"Source question not found: {name}")
    next_match = HEADING.search(text, match.end())
    page = max(number for offset, number in spans if offset <= match.start())
    return text[match.start():next_match.start() if next_match else None], page


def clean_line(value: str) -> str:
    return " ".join(value.split())


def main() -> None:
    frame = pd.read_csv(DATA, low_memory=False)
    topical_text, topical_pages = pdf_text(TOPICAL)
    screener_text, screener_pages = pdf_text(SCREENER)
    rows = []
    long_rows = []
    for name in frame.columns:
        if not re.match(r"^(?:SC_)?K\d+Q", name):
            continue
        source_name = name.replace("SC_", "C_", 1) if name.startswith("SC_") else name
        if name.startswith("SC_"):
            section, page = section_for(screener_text, source_name, screener_pages)
            form = "S1"
            source_url = "https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf"
        else:
            section, page = section_for(topical_text, source_name, topical_pages)
            heading = section.splitlines()[0]
            form_match = re.search(r"\((T[123](?:\s+T[123])*)\)", section[:200])
            form = clean_line(form_match.group(1)) if form_match else ""
            source_url = "https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf"
        options = {int(code): clean_line(label) for code, label in OPTION.findall(section)}
        range_match = re.search(r"\[(\d+)\s*-\s*(\d+)\s+or\s+(?:older|more)\]", section)
        if range_match:
            start, end = map(int, range_match.groups())
            options.update({code: f"{code} (numeric range)" for code in range(start, end)})
            options[end] = f"{end} or more"
        observed = frame[name].value_counts(dropna=False).sort_index()
        seen = {str(code): int(count) for code, count in observed.items()}
        beyond = {str(code): int(count) for code, count in observed.items()
                  if pd.notna(code) and int(code) not in options}
        rows.append({
            "column": name,
            "source_variable": source_name,
            "source_pdf_page": page,
            "source_url": source_url,
            "form": form,
            "question_title": clean_line(re.sub(r"\s*\([^)]*\)\s*$", "", section.splitlines()[0].split(" - ", 1)[1])),
            "survey_options": " | ".join(f"{k}={v}" for k, v in options.items()),
            "observed_counts": " | ".join(f"{k}:{v}" for k, v in seen.items()),
            "observed_outside_survey_options": " | ".join(f"{k}:{v}" for k, v in beyond.items()),
            "outside_count": sum(beyond.values()),
            "has_skip_instruction": "yes" if re.search(r"(?m)^(?:Skip if|If FORMTYPE)", section) else "no",
        })
        for code, count in observed.items():
            numeric_code = int(code) if pd.notna(code) else None
            listed = numeric_code in options if numeric_code is not None else False
            if listed:
                interpretation = "Listed answer"
            else:
                interpretation = "Not an answer option; inspect form and skip rules"
            long_rows.append({
                "column": name,
                "observed_value": code,
                "row_count": int(count),
                "in_official_answer_options": "yes" if listed else "no",
                "official_meaning": options.get(numeric_code, ""),
                "interpretation_status": interpretation,
                "source_variable": source_name,
                "source_pdf_page": page,
                "source_url": source_url,
            })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    with LONG_OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=long_rows[0].keys())
        writer.writeheader()
        writer.writerows(long_rows)
    JSON_OUTPUT.write_text(json.dumps({"questions": rows, "values": long_rows},
                                      ensure_ascii=False, default=str), encoding="utf-8")
    print(f"Audited {len(rows)} K-question columns; output: {OUTPUT}")
    print(f"Missing option lists: {sum(not row['survey_options'] for row in rows)}")
    print(f"Columns with values outside listed options: {sum(bool(row['outside_count']) for row in rows)}")
    print(f"Observed value mappings: {len(long_rows)}; output: {LONG_OUTPUT}")


if __name__ == "__main__":
    main()
