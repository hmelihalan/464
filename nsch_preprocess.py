"""Draft preprocessing for the CENG 464 NSCH project.

Current agreed output is only the exact-column deduplication in
`deduplicate_columns.py`. The feature and missing-value decisions here await
joint review. The source CSV is never changed. `prepare_dataset` makes a fixed feature set and
records every exclusion. `make_preprocessor` is fitted inside each CV training
fold; never fit it on the full data before cross-validation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.model_selection import StratifiedKFold
from scipy import sparse
from special_code_policy import normalise_series


TARGET = "flourishing_all4"
EXPLICIT_EXCLUSIONS = {
    "K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R",
    "FWC", "STRATUM", "FIPSST",
}
# The brief also requires excluding clearly target-proximal flourishing-derived
# fields. These names are frozen here so an experiment cannot silently change
# its feature set. Review the list with the team before final reporting.
TARGET_PROXIMAL = {
    "flrsh0to5ct", "flrish0to5_23", "flrsh6to17ct",
    "flrish6to17_23", "curious6to17_23", "finishes_23",
    "resil6to17_23", "flourish6mto17_23", "SchlEngage_23",
    "cares_23", "homework_23", "nomFlrish6mto5_23",
    "nomFlrish6to17_23", "nomFlrish6to17CSHCN_23",
}
# ASDDrType_23 is anomalous in this supplied extract: codes 3, 4, 5 and 99
# occur only with target 0. Its apparent target association is inconsistent
# with the intended meaning, so quarantine it pending source verification.
QUARANTINE = {"ASDDrType_23"}
CONTINUOUS = {
    "HEIGHT", "WEIGHT", "A1_AGE", "A2_AGE", "BIRTHWT_OZ_S",
    "BREASTFEDEND_MO_S", "FPL_I1", "FPL_I2", "FPL_I3",
    "FPL_I4", "FPL_I5", "FPL_I6", "SC_AGE_YEARS", "BIRTH_YR",
}
STRATEGIES = ("median_mode", "mean_constant", "knn_mode")


@dataclass(frozen=True)
class ColumnDecision:
    column: str
    role: str
    status: str
    reason: str
    duplicate_of: str
    raw_blank: int
    code_90: int
    code_95: int
    code_96: int
    code_99: int
    recoded_missing: int


class MissingFlagTransformer(BaseEstimator, TransformerMixin):
    """One stable missingness flag per input feature, fitted inside a CV fold."""

    def fit(self, X, y=None):
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        if X.shape[1] != self.n_features_in_:
            raise ValueError("Feature count changed between fit and transform")
        return sparse.csr_matrix(pd.isna(X).astype(np.float64))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _normalise_column(series: pd.Series, is_continuous: bool) -> tuple[pd.Series, int]:
    """Apply the agreed column-aware special-code policy before CV imputation."""
    result, counts = normalise_series(series, continuous=is_continuous)
    return result, counts["total_na"]


def prepare_dataset(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame]:
    if TARGET not in raw or "child_id" not in raw:
        raise ValueError("Required target or child_id column is missing")
    if raw.columns.duplicated().any():
        raise ValueError("The CSV contains duplicate column names")
    if raw["child_id"].isna().any() or raw["child_id"].duplicated().any():
        raise ValueError("child_id must be present and unique")
    if raw[TARGET].isna().any() or not set(raw[TARGET].unique()).issubset({0, 1}):
        raise ValueError("flourishing_all4 must be a complete binary target")

    y = raw[TARGET].astype("int8").copy()
    # Exact equal-value groups are discovered without looking at y. The first
    # eligible name is retained, so policy is deterministic for this release.
    signatures: dict[tuple[str, ...], str] = {}
    prepared: dict[str, pd.Series] = {}
    decisions: list[ColumnDecision] = []
    for name in raw.columns:
        series = raw[name]
        role = "continuous" if name in CONTINUOUS else "categorical"
        blank = int(series.astype("string").str.strip().eq("").fillna(False).sum())
        values = pd.to_numeric(series, errors="coerce")
        counts = {code: int(values.eq(code).sum()) for code in (90, 95, 96, 99)}
        duplicate_of = ""
        if name == TARGET:
            status, reason = "target", "Outcome; never a predictor"
        elif name in EXPLICIT_EXCLUSIONS:
            status, reason = "excluded", "Explicit exclusion in project brief"
        elif name == "child_id":
            status, reason = "excluded", "Identifier"
        elif series.nunique(dropna=False) <= 1:
            status, reason = "excluded", "Constant in supplied extract"
        elif name in TARGET_PROXIMAL:
            status, reason = "excluded", "Target-proximal flourishing measure"
        elif name in QUARANTINE:
            status, reason = "excluded", "Anomalous target association; source review needed"
        else:
            signature = tuple(series.astype("string").fillna("<NA>").tolist())
            if signature in signatures:
                duplicate_of = signatures[signature]
                status, reason = "excluded", "Exact value duplicate in supplied extract"
            else:
                signatures[signature] = name
                status, reason = "included", "Fixed valid feature candidate"
        if status == "included":
            prepared[name], missing_count = _normalise_column(series, role == "continuous")
        else:
            missing_count = 0
        decisions.append(ColumnDecision(name, role, status, reason, duplicate_of,
                                        blank, counts[90], counts[95], counts[96],
                                        counts[99], missing_count))

    X = pd.DataFrame(prepared, index=raw.index)
    if X.empty or TARGET in X or any(c in X for c in EXPLICIT_EXCLUSIONS | TARGET_PROXIMAL | QUARANTINE):
        raise AssertionError("Feature set contains a forbidden column")
    return X, y, pd.DataFrame(asdict(item) for item in decisions)


def make_preprocessor(X: pd.DataFrame, strategy: str, missing_indicators: bool = False) -> ColumnTransformer:
    """Return an unfitted transformer for use inside a classifier pipeline."""
    if strategy not in STRATEGIES:
        raise ValueError(f"strategy must be one of {STRATEGIES}")
    numeric = [c for c in X if c in CONTINUOUS]
    categorical = [c for c in X if c not in CONTINUOUS]
    if strategy == "knn_mode":
        numeric_imputer = KNNImputer(n_neighbors=5, keep_empty_features=True)
        category_imputer = SimpleImputer(strategy="most_frequent", keep_empty_features=True)
    elif strategy == "mean_constant":
        numeric_imputer = SimpleImputer(strategy="mean", keep_empty_features=True)
        category_imputer = SimpleImputer(strategy="constant", fill_value="MISSING", keep_empty_features=True)
    else:
        numeric_imputer = SimpleImputer(strategy="median", keep_empty_features=True)
        category_imputer = SimpleImputer(strategy="most_frequent", keep_empty_features=True)
    branches = []
    if numeric:
        branches.append(("numeric", Pipeline([
            ("impute", numeric_imputer),
            ("scale", StandardScaler(with_mean=False)),
        ]), numeric))
    if categorical:
        branches.append(("categorical", Pipeline([
            ("impute", category_imputer),
            ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=True)),
        ]), categorical))
    if missing_indicators:
        # All columns get a stable indicator position. Zero-only flags are fine;
        # this avoids feature-count differences when a validation fold contains
        # a missing value absent from the corresponding training fold.
        branches.append(("missing_flags", MissingFlagTransformer(), list(X.columns)))
    transformer = ColumnTransformer(branches, remainder="drop", sparse_threshold=1.0)
    return transformer


def write_audit(raw_path: Path, outdir: Path) -> dict:
    raw = pd.read_csv(raw_path, low_memory=False)
    X, y, decisions = prepare_dataset(raw)
    outdir.mkdir(parents=True, exist_ok=True)
    decisions.to_csv(outdir / "column_decisions.csv", index=False, encoding="utf-8-sig")
    # Prepared frame is an inspection artifact. Fit and transform imputation
    # only within CV folds; this CSV intentionally retains NA markers.
    X.assign(**{TARGET: y}).to_csv(outdir / "prepared_with_missing.csv", index=False)
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=464)
    fold = np.empty(len(raw), dtype=np.int8)
    for number, (_, held_out) in enumerate(splitter.split(X, y)):
        fold[held_out] = number
    pd.DataFrame({"child_id": raw["child_id"], "fold": fold}).to_csv(
        outdir / "folds.csv", index=False
    )
    summary = {
        "source": str(raw_path), "source_sha256": sha256(raw_path),
        "rows": len(raw), "source_columns": len(raw.columns),
        "feature_columns": len(X.columns),
        "target_counts": {str(k): int(v) for k, v in y.value_counts().items()},
        "included_missing_cells": int(X.isna().sum().sum()),
        "included_missing_columns": int(X.isna().any().sum()),
        "fold_class_counts": {
            str(i): {str(k): int(v) for k, v in y[fold == i].value_counts().items()}
            for i in range(5)
        },
        "exclusion_reasons": decisions.loc[decisions.status == "excluded", "reason"].value_counts().to_dict(),
        "strategy_names": list(STRATEGIES),
        "extension": "E3 selected: shared held-out classification errors across three preprocessing strategies, followed by error-case clustering; not implemented in this draft audit",
        "structural_codes": "90, 95 and 96 retained as categorical levels; listed continuous-field exceptions become missing",
    }
    (outdir / "audit.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw/nsch_2023_ml_ready_full.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    print(json.dumps(write_audit(args.input, args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
