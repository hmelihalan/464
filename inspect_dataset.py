"""Build a source-backed inventory of every retained NSCH dataset column."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
from pypdf import PdfReader


DATA = Path("data/interim/nsch_2023_unique_columns.csv")
CATALOG = Path("outputs/column_catalog/catalog_data.json")
TOPICAL = Path("references/2023-NSCH-Topical-Variable-List.pdf")
SCREENER = Path("references/2023-NSCH-Screener-Variable-List.pdf")
OUTPUT = Path("data/interim/column_inventory_641.csv")


def source_labels() -> dict[str, dict]:
    result = {}
    for path, scope_pattern, kind in [
        (TOPICAL, r"T[123](?:\s+T[123])*", "Census topical"),
        (SCREENER, r"S1", "Census screener"),
    ]:
        pattern = re.compile(
            rf"^([A-Z][A-Z0-9_]+)\s+-\s+(.+?)\s+\(({scope_pattern})\)\s*$",
            re.MULTILINE,
        )
        reader = PdfReader(path)
        for page_number, page in enumerate(reader.pages, start=1):
            for name, title, scope in pattern.findall(page.extract_text() or ""):
                result[name] = {
                    "title": title.strip(), "scope": " ".join(scope.split()),
                    "source": kind, "pdf_page": page_number,
                }
    return result


def main() -> None:
    frame = pd.read_csv(DATA, low_memory=False)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    metadata = {row["Sütun"]: row for row in catalog["rows"]}
    labels = source_labels()
    rows = []
    for position, name in enumerate(frame.columns, start=1):
        series = frame[name]
        source_name = name
        if name not in labels and name.startswith("SC_"):
            source_name = name.replace("SC_", "C_", 1)
        item = labels.get(source_name)
        if item:
            description = item["title"]
            source = item["source"]
            scope = item["scope"]
            page = item["pdf_page"]
        elif metadata[name]["PDF açıklaması (kısa)"]:
            description = metadata[name]["PDF açıklaması (kısa)"]
            source = "Provided variable directory (short label)"
            scope = ""
            page = ""
        else:
            description = ""
            source = "Definition not verified"
            scope = ""
            page = ""
        text = series.astype("string").str.strip()
        numeric = pd.to_numeric(series, errors="coerce")
        count = lambda value: int(numeric.eq(value).sum())
        top = ", ".join(f"{str(k)}:{v}" for k, v in series.value_counts(dropna=False).head(5).items())
        if name == "flourishing_all4":
            review = "Target; do not modify"
        elif name in {"child_id", "FWC", "STRATUM", "FIPSST"}:
            review = "Technical field; exclusion required/reviewed by brief"
        elif name == "YEAR":
            review = "Constant column"
        elif name in {"K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R"}:
            review = "Explicit target component exclusion"
        elif name == "ASDDrType_23":
            review = "Anomalous association with target; investigate"
        elif name.startswith("FPL_I") and name != "FPL_I1":
            review = "Poverty multiple-imputation replicate; decide treatment"
        else:
            review = "Joint review pending"
        rows.append({
            "position": position,
            "column": name,
            "domain": metadata[name]["Konu grubu"],
            "description": description,
            "description_source": source,
            "source_variable": source_name if item else "",
            "source_page": page,
            "questionnaire_form": scope,
            "dtype_in_csv": str(series.dtype),
            "distinct_values": int(series.nunique(dropna=False)),
            "native_nulls": int(series.isna().sum()),
            "blank_text": int(text.eq("").fillna(False).sum()),
            "value_90": count(90), "value_95": count(95),
            "value_96": count(96), "value_99": count(99),
            "value_995": count(995), "value_999": count(999),
            "value_9990": count(9990), "value_9999": count(9999),
            "top_values": top,
            "review_note": review,
        })
    pd.DataFrame(rows).to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    result = {
        "rows": len(frame), "columns": len(rows),
        "description_sources": pd.Series([row["description_source"] for row in rows]).value_counts().to_dict(),
        "domains": pd.Series([row["domain"] for row in rows]).value_counts().to_dict(),
        "target_counts": {str(k): int(v) for k, v in frame.flourishing_all4.value_counts().items()},
        "age_groups": {"0_to_5": int(frame.SC_AGE_YEARS.le(5).sum()),
                       "6_to_17": int(frame.SC_AGE_YEARS.ge(6).sum())},
    }
    OUTPUT.with_name("dataset_inventory_summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
