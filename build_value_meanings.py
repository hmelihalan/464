"""Document observed NSCH codes using only the project CSV and public question lists.

This is an inspection aid. It never changes the source or modeling datasets.
Unknown derived-variable codes remain explicitly unverified.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pandas as pd

from audit_k_questions import OPTION, SCREENER, TOPICAL, pdf_text, section_for
from special_code_policy import MISSING_CODES, STRUCTURAL_CODES, code_masks


ROOT = Path("data/interim")
INPUT = ROOT / "nsch_2023_unique_columns.csv"
INVENTORY = ROOT / "column_inventory_641.csv"
DECISIONS = ROOT / "special_code_decisions.csv"
FORM_AUDIT = ROOT / "form_90_integrity.csv"
SKIP_AUDIT = ROOT / "skip_95_integrity.csv"
OUTPUT = ROOT / "observed_value_meanings.csv"
NUMERIC_OUTPUT = ROOT / "numeric_field_meanings.csv"
SUMMARY = ROOT / "value_meanings_summary.json"

URLS = {
    "Census topical": "https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf",
    "Census screener": "https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf",
}
RANGE = re.compile(r"\[(\d+)(?:\s+or\s+less)?-(\d+)(?:\s+or\s+(?:older|more))?\]", re.I)
PDF_OPTIONS_NOT_EXTRACTED = {
    # The local PDF text extraction returns the HOUSE_GEN heading without its
    # option lines. The options are visible on the cited PDF page.
    "HOUSE_GEN": {
        1: "1st generation household",
        2: "2nd generation household",
        3: "3rd+ generation household",
        4: "Other",
    },
}


def source_options(inventory: pd.DataFrame) -> dict[str, dict]:
    documents = {
        "Census topical": pdf_text(TOPICAL),
        "Census screener": pdf_text(SCREENER),
    }
    result = {}
    for row in inventory.itertuples():
        if row.description_source not in documents:
            continue
        text, spans = documents[row.description_source]
        section, page = section_for(text, row.source_variable, spans)
        options = {int(code): " ".join(label.split()) for code, label in OPTION.findall(section)}
        if row.column in PDF_OPTIONS_NOT_EXTRACTED and not options:
            options = PDF_OPTIONS_NOT_EXTRACTED[row.column]
        ranges = RANGE.findall(section)
        numeric_range = tuple(map(int, ranges[0])) if ranges else None
        result[row.column] = {
            "options": options,
            "range": numeric_range,
            "reference": f"{URLS[row.description_source]}#page={page}",
        }
    return result


def write_csv(path: Path, rows: list[dict], columns: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    frame = pd.read_csv(INPUT, dtype="string", keep_default_na=False)
    inventory = pd.read_csv(INVENTORY, dtype="string", keep_default_na=False).set_index("column")
    sources = source_options(inventory.reset_index())
    decisions = pd.read_csv(DECISIONS)
    converted = {(r.column, int(r.code)): int(r.converted_to_na) for r in decisions.itertuples()}
    form = pd.read_csv(FORM_AUDIT).set_index("column")
    skip = pd.read_csv(SKIP_AUDIT)
    verified_skip = set(skip.loc[(skip.status == "Evaluated") & (skip.skip_without_rule == 0), "column"])
    rows = []
    numeric_rows = []
    for name in frame:
        item = inventory.loc[name]
        source = sources.get(name, {})
        options = source.get("options", {})
        numeric_range = source.get("range")
        reference = source.get("reference", "")
        counts = frame[name].str.strip().value_counts(dropna=False).sort_index()
        if name in {"child_id", "FWC"} or numeric_range:
            vals = pd.to_numeric(frame[name].str.strip(), errors="coerce")
            structural, missing, blank = code_masks(frame[name].rename(name))
            valid_vals = vals.mask(structural | missing | blank)
            numeric_rows.append({
                "column": name,
                "description": item.description,
                "form": item.questionnaire_form,
                "kind": "identifier" if name == "child_id" else "survey weight" if name == "FWC" else "numeric range",
                "official_range": f"{numeric_range[0]}–{numeric_range[1]}" if numeric_range else "",
                "valid_min": valid_vals.min(),
                "valid_max": valid_vals.max(),
                "distinct_valid_values": valid_vals.nunique(),
                "source_reference": reference or ("Project description" if name in {"child_id", "FWC"} else ""),
            })
        for value, count in counts.items():
            value = str(value)
            value_reference = reference
            if name in {"child_id", "FWC"}:
                continue
            number = pd.to_numeric(value, errors="coerce")
            integer = int(number) if pd.notna(number) and float(number).is_integer() else None
            in_range = numeric_range is not None and pd.notna(number) and numeric_range[0] <= number <= numeric_range[1]
            if in_range and integer in STRUCTURAL_CODES | MISSING_CODES:
                # Officially defined measurements take precedence over a code-shaped number.
                meaning, evidence, action = "Gerçek sayısal ölçüm", "official_numeric_range", "keep_valid_numeric"
            elif integer in options:
                meaning, evidence, action = options[integer], "official_answer_option", "keep"
            elif integer in STRUCTURAL_CODES | MISSING_CODES and converted.get((name, integer), 0) == count:
                if integer in STRUCTURAL_CODES:
                    meaning, evidence, action = "Yapısal/uygulanmayan değer; model girdisinde NA", "user_policy", "na_structural"
                    if integer in {90, 9990} and name in form.index and int(form.loc[name, "false_ineligible_code"]) == 0 and int(form.loc[name, "missing_ineligible_code"]) == 0:
                        meaning, evidence = "Çocuğun yaş formu dışında", "form_audit"
                        value_reference = "FORM_SKIP_INTEGRITY.md"
                    elif integer in {95, 995} and name in verified_skip:
                        meaning, evidence = "Önceki yanıta bağlı geçerli soru atlama", "skip_audit"
                        value_reference = "FORM_SKIP_INTEGRITY.md"
                    else:
                        value_reference = "special_code_policy.py"
                else:
                    meaning, evidence, action = "Eksik olarak işaretlendi; model girdisinde NA", "user_policy", "na_missing"
                    value_reference = "special_code_policy.py"
            elif value == "":
                meaning, evidence, action = "Orijinal boş hücre; model girdisinde NA", "observed_blank", "na_blank"
                value_reference = "data/interim/nsch_2023_unique_columns.csv"
            elif in_range:
                meaning, evidence, action = "Gerçek sayısal ölçüm", "official_numeric_range", "keep"
            elif numeric_range and pd.notna(number) and integer not in STRUCTURAL_CODES | MISSING_CODES:
                meaning, evidence, action = "Resmî aralığın dışında gözlenen sayısal değer; incele", "numeric_range_exception", "review"
            elif name == "flourishing_all4" and value in {"0", "1"}:
                meaning = "Dört flourishing ölçütünü karşılamıyor" if value == "0" else "Dört flourishing ölçütünü karşılıyor"
                evidence, action, value_reference = "project_brief", "target_only", "Project-description.pdf, page 1"
            elif name == "FORMTYPE" and value in {"1", "2", "3"}:
                meaning = {"1": "T1: 0–5 yaş formu", "2": "T2: 6–11 yaş formu", "3": "T3: 12–17 yaş formu"}[value]
                evidence, action, value_reference = "form_audit", "metadata_only", "FORM_SKIP_INTEGRITY.md"
            elif name == "YEAR" and value == "2023":
                meaning, evidence, action = "2023 anket yılı", "dataset_metadata", "metadata_only"
            else:
                meaning, evidence, action = "Kod anlamı doğrulanmadı", "unverified", "review"
            rows.append({
                "column": name,
                "description": item.description,
                "form": item.questionnaire_form,
                "observed_value": value,
                "row_count": int(count),
                "meaning": meaning,
                "evidence": evidence,
                "cleaning_action": action,
                "source_reference": value_reference,
            })
    write_csv(OUTPUT, rows, ["column", "description", "form", "observed_value", "row_count", "meaning", "evidence", "cleaning_action", "source_reference"])
    write_csv(NUMERIC_OUTPUT, numeric_rows, ["column", "description", "form", "kind", "official_range", "valid_min", "valid_max", "distinct_valid_values", "source_reference"])
    table = pd.DataFrame(rows)
    summary = {
        "dataset_rows": len(frame),
        "dataset_columns": len(frame.columns),
        "observed_column_value_pairs": len(rows),
        "numeric_or_identifier_columns_summarized": len(numeric_rows),
        "source_columns_with_official_options_or_ranges": len(sources),
        "evidence_counts": table.evidence.value_counts().to_dict(),
        "unverified_columns": int(table.loc[table.evidence.eq("unverified"), "column"].nunique()),
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
