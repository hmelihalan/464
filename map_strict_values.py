"""Map observed codes in the strict extract to 2023 NSCH question-list options.

This is a new audit of the strict extract, not a transfer of old row/form audits.
Derived indicators are absent from the Census question lists; their labels come
from CODE_MEANINGS, which cites a source document and PDF page for every code.
Its "*" rows define 95 and 99 for columns without a label of their own. Skip
eligibility in the Census questions remains unverified.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import pandas as pd

from build_value_meanings import source_options
from special_code_policy import MISSING_CODES, STRUCTURAL_CODES


DEFAULT_INPUT = Path("data/raw/nsch_2023_ml_ready_strict.csv")
DEFAULT_OUTPUT = Path("data/strict_2023")
COLUMN_DESCRIPTIONS = Path("references/strict_2023_column_descriptions.csv")
CODE_MEANINGS = Path("references/strict_2023_code_meanings.csv")
FIELDS = [
    "column", "description", "form", "source_variable", "duplicate_of", "meaning_inherited_from",
    "observed_value", "row_count", "meaning", "evidence", "cleaning_action",
    "source_reference",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def exact_duplicates(frame: pd.DataFrame) -> list[dict[str, str]]:
    """Find exact full-extract copies, keeping the first column in source order."""
    representatives: dict[int, list[str]] = {}
    duplicates = []
    for name in frame:
        fingerprint = int(pd.util.hash_pandas_object(frame[name], index=False).sum())
        group = representatives.setdefault(fingerprint, [])
        first = next((other for other in group if frame[name].equals(frame[other])), None)
        if first is None:
            group.append(name)
        else:
            duplicates.append({"column": name, "duplicate_of": first})
    return duplicates


def load_code_meanings(path: Path = CODE_MEANINGS) -> dict[str, list[dict[str, str]]]:
    """Return the cited code meanings per column, one entry per code or count range."""
    meanings: dict[str, list[dict[str, str]]] = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for item in csv.DictReader(handle):
            meanings.setdefault(item["column"], []).append(item)
    return meanings


def find_code(entries: list[dict[str, str]], code: int | None) -> dict[str, str] | None:
    if code is None:
        return None
    return next((e for e in entries if int(e["code_from"]) <= code <= int(e["code_to"])), None)


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main(input_path: Path, output_dir: Path) -> None:
    frame = pd.read_csv(input_path, dtype="string", keep_default_na=False, low_memory=False)
    if frame.columns.duplicated().any():
        raise ValueError("Duplicate column names require manual review")
    if "flourishing_all4" not in frame or "child_id" not in frame:
        raise ValueError("Expected target or row identifier is absent")

    duplicates = exact_duplicates(frame)
    duplicate_of = {item["column"]: item["duplicate_of"] for item in duplicates}
    old_inventory = pd.read_csv(COLUMN_DESCRIPTIONS, dtype="string", keep_default_na=False).set_index("column")
    groups: dict[str, list[str]] = {}
    for item in duplicates:
        groups.setdefault(item["duplicate_of"], [item["duplicate_of"]]).append(item["column"])
    group_of = {member: members for members in groups.values() for member in members}
    meaning_inherited_from: dict[str, str] = {}
    metadata = []
    for name in frame:
        # The original inventory supplies descriptions, never old row counts or
        # old code decisions. Its omitted aliases are resolved only through a
        # verified exact copy in this strict extract.
        lookup = name if name in old_inventory.index else next(
            (member for member in group_of.get(name, [])
             if member in old_inventory.index
             and old_inventory.loc[member, "description_source"] in {"Census topical", "Census screener"}),
            next((member for member in group_of.get(name, []) if member in old_inventory.index), ""),
        )
        if lookup != name and lookup:
            meaning_inherited_from[name] = lookup
        if lookup in old_inventory.index:
            item = old_inventory.loc[lookup]
            metadata.append({
                "column": name,
                "description": item.description,
                "description_source": item.description_source,
                "source_variable": item.source_variable,
                "questionnaire_form": item.questionnaire_form,
            })
        else:
            metadata.append({"column": name, "description": "", "description_source": "",
                             "source_variable": "", "questionnaire_form": ""})
    inventory = pd.DataFrame(metadata).set_index("column")
    sources = source_options(inventory.reset_index())
    code_meanings = load_code_meanings()

    rows = []
    column_rows = []
    for name in frame:
        item = inventory.loc[name]
        source = sources.get(name, {})
        options = source.get("options", {})
        numeric_range = source.get("range")
        cited = code_meanings.get(name, [])
        description = cited[0]["description"] if cited else item.description
        if cited:
            meaning_inherited_from.pop(name, None)
        duplicate = duplicate_of.get(name, "")
        counts = frame[name].str.strip().value_counts(dropna=False).sort_index()
        status_counts: dict[str, int] = {}

        for observed, count in counts.items():
            value = str(observed)
            number = pd.to_numeric(value, errors="coerce")
            integer = int(number) if pd.notna(number) and float(number).is_integer() else None
            in_range = numeric_range is not None and pd.notna(number) and numeric_range[0] <= number <= numeric_range[1]
            reference = source.get("reference", "")

            if name == "child_id":
                continue
            if name == "FWC":
                continue
            if name == "flourishing_all4" and value in {"0", "1"}:
                meaning = "Dört maddenin en az biri Sometimes/Never" if value == "0" else "Dört maddenin hepsi Always/Usually"
                evidence, action, reference = "dataset_authors_rule", "target_only", "NSCH-CuratedDataSet, 01_prepare_dataset.py; tested in check_strict_extract.py"
            elif in_range:
                meaning, evidence, action = "Resmî sayısal aralıktaki ölçüm", "official_numeric_range", "keep_valid_numeric"
            elif integer in options:
                meaning = options[integer]
                evidence = "exact_duplicate_of_official_question" if name in meaning_inherited_from else "official_answer_option"
                action = "keep"
            elif value == "":
                meaning, evidence, action, reference = "Boş hücre", "observed_blank", "na_blank", ""
            elif integer in STRUCTURAL_CODES:
                meaning, evidence, action, reference = (
                    "Yapısal kod olarak NA; uygulanabilirlik bu dosyada doğrulanmadı",
                    "user_policy_unverified_skip", "na_structural", "special_code_policy.py",
                )
            elif integer in MISSING_CODES:
                meaning, evidence, action, reference = (
                    "Eksik değer kodu olarak NA; anket anlamı bu dosyada doğrulanmadı",
                    "user_policy_missing", "na_missing", "special_code_policy.py",
                )
            elif numeric_range is not None and pd.notna(number):
                meaning, evidence, action = "Resmî sayısal aralığın dışında; incele", "numeric_range_exception", "review"
            else:
                meaning, evidence, action = "Kod anlamı doğrulanmadı", "unverified", "review"

            entry = find_code(cited or code_meanings["*"], integer)
            if entry and evidence in {"unverified", "user_policy_unverified_skip", "user_policy_missing"}:
                # A cited label replaces the meaning only. The agreed NA policy
                # stays; a "not applicable" zero is left for the team to decide.
                if evidence == "unverified":
                    action = "review" if entry["code_type"] == "not_applicable" else "keep"
                meaning = entry["meaning"]
                evidence = "official_code_label" if cited else "official_general_code"
                reference = f"{entry['source']}, PDF page {entry['pdf_page']}"

            rows.append({
                "column": name,
                "description": description,
                "form": item.questionnaire_form,
                "source_variable": item.source_variable,
                "duplicate_of": duplicate,
                "meaning_inherited_from": meaning_inherited_from.get(name, ""),
                "observed_value": value,
                "row_count": int(count),
                "meaning": meaning,
                "evidence": evidence,
                "cleaning_action": action,
                "source_reference": reference,
            })
            status_counts[evidence] = status_counts.get(evidence, 0) + 1

        column_rows.append({
            "column": name,
            "description": description,
            "form": item.questionnaire_form,
            "source_variable": item.source_variable,
            "duplicate_of": duplicate,
            "meaning_inherited_from": meaning_inherited_from.get(name, ""),
            "distinct_observed_values": len(counts),
            "official_options_found": bool(options or numeric_range or cited),
            "unverified_value_count": status_counts.get("unverified", 0),
            "source_reference": source.get("reference", "") or (f"{cited[0]['source']}, PDF page {cited[0]['pdf_page']}" if cited else ""),
        })

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "observed_value_meanings.csv", rows, FIELDS)
    write_csv(output_dir / "column_summary.csv", column_rows, list(column_rows[0]))
    write_csv(output_dir / "exact_duplicate_columns.csv", duplicates, ["column", "duplicate_of"])
    evidence = pd.Series([item["evidence"] for item in rows]).value_counts().to_dict()
    summary = {
        "input": str(input_path), "sha256": sha256(input_path),
        "rows": len(frame), "columns": len(frame.columns),
        "observed_value_pairs_excluding_identifier_and_weight": len(rows),
        "official_source_columns": len(sources),
        "exact_duplicate_columns": len(duplicates),
        "evidence_counts": evidence,
        "unverified_columns": len({item["column"] for item in rows if item["evidence"] == "unverified"}),
    }
    (output_dir / "mapping_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    main(args.input, args.output_dir)
