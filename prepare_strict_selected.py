"""Apply the accepted strict feature decisions without changing the source CSV.

Writes a raw selected copy, a selected copy with documented missing codes as
NA, and a per-column audit. Imputation and encoding still belong inside CV.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from build_strict_feature_manifest import DATA, EXPECTED_SHA256, ROOT, build
from special_code_policy import code_masks


OUTDIR = ROOT / "data/processed/strict_2023"
RAW_SELECTED = OUTDIR / "selected_raw_codes.csv"
WITH_MISSING = OUTDIR / "selected_with_missing.csv"
AUDIT = OUTDIR / "selection_and_code_audit.csv"
SUMMARY = OUTDIR / "summary.json"
UNCHANGED = ["child_id", "flourishing_all4", "FWC", "STRATUM", "FIPSST"]


def prepare() -> dict:
    manifest = build()
    raw = pd.read_csv(DATA, dtype="string", keep_default_na=False, low_memory=False)
    accepted = manifest.loc[manifest.proposed_action.eq("include_candidate"), "column"].tolist()
    excluded = manifest.loc[manifest.proposed_action.isin(["exclude_exact_duplicate", "exclude_sparse_asd"]), "column"].tolist()
    selected_columns = [name for name in raw if name not in excluded]
    if len(accepted) != 131 or len(selected_columns) != 136:
        raise AssertionError("Unexpected selected feature count")
    if set(selected_columns) != set(accepted) | set(UNCHANGED):
        raise AssertionError("Selected columns differ from the feature manifest")

    selected = raw[selected_columns].copy()
    cleaned = selected.copy()
    audit_rows = []
    for row in manifest.itertuples(index=False):
        name = row.column
        if row.proposed_action != "include_candidate":
            audit_rows.append({
                "column": name,
                "action": row.proposed_action,
                "semantic_type": row.semantic_type,
                "representative": row.representative,
                "structural_to_na": 0,
                "missing_code_to_na": 0,
                "not_applicable_zero_to_na": 0,
                "blank_to_na": 0,
                "output_na": 0,
            })
            continue

        original = selected[name]
        structural, missing, blank = code_masks(original)
        not_applicable_zero = original.eq("0") if row.zero_code_rule == "review_NA_not_applicable" else pd.Series(False, index=original.index)
        remove = structural | missing | blank | not_applicable_zero
        if row.semantic_type == "documented_count":
            values = pd.to_numeric(original, errors="coerce")
            invalid = values.isna() & ~remove
            if invalid.any():
                raise ValueError(f"Non-numeric count values in {name}: {int(invalid.sum())}")
            cleaned[name] = values.mask(remove).astype("Float64")
        else:
            cleaned[name] = original.mask(remove)
        audit_rows.append({
            "column": name,
            "action": row.proposed_action,
            "semantic_type": row.semantic_type,
            "representative": "",
            "structural_to_na": int(structural.sum()),
            "missing_code_to_na": int(missing.sum()),
            "not_applicable_zero_to_na": int(not_applicable_zero.sum()),
            "blank_to_na": int(blank.sum()),
            "output_na": int(cleaned[name].isna().sum()),
        })

    if not cleaned[UNCHANGED].equals(raw[UNCHANGED]):
        raise AssertionError("Target or metadata changed")
    for name in excluded:
        if name in cleaned:
            raise AssertionError(f"Excluded column remains: {name}")
    if cleaned.columns.tolist() != selected.columns.tolist() or len(cleaned) != len(raw):
        raise AssertionError("Rows or selected columns changed")

    audit = pd.DataFrame(audit_rows)
    if len(audit) != 155:
        raise AssertionError("Every source column needs an audit row")
    OUTDIR.mkdir(parents=True, exist_ok=True)
    selected.to_csv(RAW_SELECTED, index=False, encoding="utf-8")
    cleaned.to_csv(WITH_MISSING, index=False, encoding="utf-8", na_rep="")
    audit.to_csv(AUDIT, index=False, encoding="utf-8-sig")
    summary = {
        "source": str(DATA.relative_to(ROOT)),
        "source_sha256": EXPECTED_SHA256,
        "source_rows": len(raw),
        "source_columns": len(raw.columns),
        "selected_columns": len(selected.columns),
        "selected_features": len(accepted),
        "exact_duplicates_excluded": 18,
        "sparse_asd_excluded": True,
        "target_and_metadata_preserved": True,
        "structural_to_na": int(audit.structural_to_na.sum()),
        "missing_code_to_na": int(audit.missing_code_to_na.sum()),
        "not_applicable_zero_to_na": int(audit.not_applicable_zero_to_na.sum()),
        "blank_to_na": int(audit.blank_to_na.sum()),
        "feature_na_cells": int(cleaned[accepted].isna().sum().sum()),
        "outputs": [str(path.relative_to(ROOT)) for path in (RAW_SELECTED, WITH_MISSING, AUDIT)],
    }
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(prepare(), ensure_ascii=False, indent=2))
