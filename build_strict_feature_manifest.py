"""Build a reviewable feature manifest for the strict NSCH CSV.

This script documents proposed model inputs. It never edits the source dataset
or applies missing-value transformations.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/raw/nsch_2023_ml_ready_strict.csv"
TYPES = ROOT / "data/strict_2023/column_types_roles.csv"
MEANINGS = ROOT / "references/strict_2023_code_meanings.csv"
OUTPUT = ROOT / "data/strict_2023/feature_manifest.csv"
EXPECTED_SHA256 = "36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab"

TYPE = {
    "ID": "identifier",
    "Y": "target",
    "W": "survey_weight",
    "D": "design_metadata",
    "N": "nominal_category",
    "O": "ordinal_category",
    "B": "binary_category",
    "C": "documented_count",
    "M": "mixed_category",
}
METADATA = {"child_id", "FWC", "STRATUM", "FIPSST"}
TARGET = "flourishing_all4"
SPARSE_ASD_COLUMN = "ASDDrType_23"


def build() -> pd.DataFrame:
    digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"Unexpected strict CSV SHA-256: {digest}")

    raw = pd.read_csv(DATA, dtype="string", keep_default_na=False, low_memory=False)
    types = pd.read_csv(TYPES, dtype="string", keep_default_na=False)
    meanings = pd.read_csv(MEANINGS, dtype="string", keep_default_na=False)
    if len(raw) != 32934 or len(raw.columns) != 155:
        raise ValueError("Unexpected strict CSV shape")
    if list(raw.columns) != types["sutun"].tolist():
        raise ValueError("Type review does not match the strict CSV column order")

    not_applicable_zero = set(
        meanings.loc[
            meanings["code_from"].eq("0") & meanings["code_type"].eq("not_applicable"),
            "column",
        ]
    )
    valid_zero = set(
        meanings.loc[
            meanings["code_from"].eq("0") & meanings["code_type"].eq("valid"),
            "column",
        ]
    )
    if not_applicable_zero & valid_zero:
        raise ValueError("Conflicting zero code meanings")

    rows = []
    for row in types.itertuples(index=False):
        name = row.sutun
        representative = row.temsilci
        if row.tur_kodu not in TYPE:
            raise ValueError(f"Unknown type for {name}: {row.tur_kodu}")
        if representative and representative != name:
            if representative not in raw or not raw[name].equals(raw[representative]):
                raise ValueError(f"Duplicate mapping is not exact: {name} -> {representative}")
            action = "exclude_exact_duplicate"
            reason = f"Exact duplicate of {representative} on all 32,934 records"
        elif name == TARGET:
            action = "target_only"
            reason = "Outcome; keep unchanged and never use in X"
        elif name in METADATA:
            action = "exclude_metadata"
            reason = "Identifier, survey weight or survey design metadata"
        elif name == SPARSE_ASD_COLUMN:
            action = "exclude_sparse_asd"
            reason = "96 is a structural ASD applicability code in about 95% of rows; current policy maps it to NA"
        else:
            action = "include_candidate"
            reason = "No direct target component or exact duplicate found in the strict extract"

        if name == TARGET or name == "child_id":
            zero_rule = "not_a_predictor"
        elif name in not_applicable_zero:
            zero_rule = "review_NA_not_applicable"
        elif name in valid_zero:
            zero_rule = "keep_valid_zero"
        elif raw[name].eq("0").any():
            zero_rule = "review_zero_meaning"
        else:
            zero_rule = "zero_not_observed"

        codebook_rows = meanings.loc[meanings["column"].eq(name)]
        codebook_refs = sorted({
            f"{source}, p. {page}"
            for source, page in zip(codebook_rows["source"], codebook_rows["pdf_page"])
            if source and page
        })
        special_counts_apply = action in {"include_candidate", "exclude_sparse_asd", "exclude_exact_duplicate"}
        rows.append({
            "position": int(row.sira),
            "column": name,
            "description_tr": row.aciklama,
            "semantic_type": TYPE[row.tur_kodu],
            "proposed_action": action,
            "representative": representative if action == "exclude_exact_duplicate" else "",
            "reason": reason,
            "zero_code_rule": zero_rule,
            "observed_zero_rows": int(raw[name].eq("0").sum()) if special_counts_apply else "",
            "observed_95_rows": int(raw[name].eq("95").sum()) if special_counts_apply else "",
            "observed_96_rows": int(raw[name].eq("96").sum()) if special_counts_apply else "",
            "observed_99_rows": int(raw[name].eq("99").sum()) if special_counts_apply else "",
            "type_evidence": row.kanit,
            "type_source": row.kaynak,
            "code_meaning_reference": "; ".join(codebook_refs),
            "review_state": "unchanged" if action in {"target_only", "exclude_metadata"} else "accepted_by_user",
        })

    manifest = pd.DataFrame(rows)
    if manifest["proposed_action"].value_counts().to_dict() != {
        "include_candidate": 131,
        "exclude_exact_duplicate": 18,
        "exclude_metadata": 4,
        "target_only": 1,
        "exclude_sparse_asd": 1,
    }:
        raise AssertionError("Unexpected proposed action counts")
    if not_applicable_zero != set(manifest.loc[manifest.zero_code_rule.eq("review_NA_not_applicable"), "column"]):
        raise AssertionError("Zero code meanings not fully represented")
    return manifest


if __name__ == "__main__":
    manifest = build()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(OUTPUT, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(manifest)} columns to {OUTPUT.relative_to(ROOT)}")
    print("Actions:", manifest.proposed_action.value_counts().to_dict())
    print("Zero code rules:", manifest.zero_code_rule.value_counts().to_dict())
