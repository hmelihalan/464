"""Loaders for the revised dataset (data/nsch_2023_ml_ready_strict.csv, 32,934 x 155).

The revised extract is a column subset of the first extract with a different
population (all children aged 6-17 with a complete flourishing score) and a
different target. It carries no 90 (form) codes, so the team's column-aware
code masks in special_code_policy are not needed here:

  95 : legitimate skip (parent / provider items that do not apply)
  96 : legitimate skip, ASDDrType_23 only (child has no autism diagnosis)
  99 : nonresponse

Value 0 in derived indicators is a real level ("no condition", "did not need
the service"), not a missing code.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"
for entry in (str(ROOT), str(RESEARCH)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

RAW_PATH = ROOT / "data" / "nsch_2023_ml_ready_strict.csv"
RAW_SHA256 = "36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab"
OUT = RESEARCH / "v2" / "out"
SEED = 464
TARGET = "flourishing_all4"
IDENTIFIER = "child_id"
DESIGN = ("FWC", "STRATUM", "FIPSST")          # excluded by the assignment brief
STRUCTURAL_CODES = (95, 96)
NONRESPONSE_CODES = (99,)

COUNT = {"MedRiskct_23", "CondCnt_23", "qualnum4_23", "WCRIdomains_23", "cntdiff", "TOTCSHCN",
         "TOTNONSHCN", "RelHlthRiskct_23", "ACEct_23", "CtFamRes_23", "SocRiskct_23", "ACE6ctHH_23"}
# Three or more levels without a single order, or with an off-scale level
# ("school does not give grades", "did not need", "does not have the condition").
NOMINAL = {"RiskCombo_23", "CSHCNtype_23", "CSHCNComplexExp_23", "CSHCNComplex_23", "mhneeds_23",
           "ASDDrType_23", "ADHDBehTreat_23", "ADHDMed_23", "ASDBehTreat_23", "ASDMed_23",
           "K4Q22_R", "MentHCare_23", "GRADES", "ARRANGEHC", "ATHOMEHC", "K7Q02R_R", "SchlMiss_23",
           "SpEdAge_23", "SpSerAge_23", "CareCoor_23", "CareCoorR_23", "npmCareCoorR_23",
           "RaiseConc_23", "BestChoice_23", "DiscussOpt_23", "DrCommR_23"}


def load_raw() -> pd.DataFrame:
    return pd.read_csv(RAW_PATH, low_memory=False)


def feature_columns(raw: pd.DataFrame) -> list[str]:
    """All 150 candidate predictors: everything except id, target and design variables."""
    return [c for c in raw.columns if c not in (IDENTIFIER, TARGET, *DESIGN)]


def status_frames(raw: pd.DataFrame, columns: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return (values, structural, missing): values float with NaN at every code."""
    block = raw[columns]
    structural = block.isin(STRUCTURAL_CODES)
    missing = block.isin(NONRESPONSE_CODES)
    values = block.astype(float).mask(structural | missing)
    return values, structural, missing


def type_map(values: pd.DataFrame) -> pd.Series:
    """Draft measurement type per feature (binary / count / nominal / ordinal)."""
    kinds = {}
    for name in values.columns:
        levels = values[name].nunique()
        if levels <= 1:
            kinds[name] = "constant"
        elif name in COUNT:
            kinds[name] = "count"
        elif levels == 2:
            kinds[name] = "binary"
        elif name in NOMINAL:
            kinds[name] = "nominal"
        else:
            kinds[name] = "ordinal"
    return pd.Series(kinds)


def redundancy(raw: pd.DataFrame, columns: list[str]) -> tuple[dict[str, str], dict[str, list[str]]]:
    """Return (copy -> first column it is a one-to-one relabelling of, column -> finer columns that determine it).

    In the revised file every detected copy is literally identical (checked in the tests).
    """
    codes = {c: pd.factorize(raw[c])[0].astype(np.int64) for c in columns}
    n_levels = {c: int(codes[c].max()) + 1 for c in columns}
    duplicate_of: dict[str, str] = {}
    coarsening_of: dict[str, list[str]] = {c: [] for c in columns}
    for i, a in enumerate(columns):
        for b in columns:
            if a == b or n_levels[b] > n_levels[a]:
                continue
            if len(np.unique(codes[a] * 1000 + codes[b])) != n_levels[a]:
                continue
            if n_levels[a] == n_levels[b]:
                if columns.index(b) > i and b not in duplicate_of:
                    duplicate_of[b] = duplicate_of.get(a, a)
            else:
                coarsening_of[b].append(a)
    return duplicate_of, {c: v for c, v in coarsening_of.items() if v}


def fold_vector(y: pd.Series | np.ndarray, seed: int = SEED) -> np.ndarray:
    from sklearn.model_selection import StratifiedKFold
    y = np.asarray(y)
    fold = np.empty(len(y), dtype=np.int8)
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    for number, (_, held_out) in enumerate(splitter.split(np.zeros(len(y)), y)):
        fold[held_out] = number
    return fold
