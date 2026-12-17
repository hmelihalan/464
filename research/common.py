"""Shared loaders for the preprocessing research branch.

Every script in research/ reads the raw CSV, reuses the team's draft feature
policy (nsch_preprocess.prepare_dataset) and the team's column-aware code
masks (special_code_policy.code_masks). Nothing here writes to data/raw or
changes the shared policy modules.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nsch_preprocess import (  # noqa: E402
    CONTINUOUS, EXPLICIT_EXCLUSIONS, QUARANTINE, TARGET, TARGET_PROXIMAL, prepare_dataset,
)
from special_code_policy import code_masks  # noqa: E402

RAW_PATH = ROOT / "data" / "raw" / "nsch_2023_ml_ready_full.csv"
OUT = ROOT / "research" / "out"
SEED = 464
FORM_NAMES = {1: "T1 (0-5)", 2: "T2 (6-11)", 3: "T3 (12-17)"}


def load_raw() -> pd.DataFrame:
    return pd.read_csv(RAW_PATH, low_memory=False)


def team_feature_set(raw: pd.DataFrame) -> tuple[list[str], pd.Series, pd.DataFrame]:
    """Team draft feature list (619), target, and the per-column decision table."""
    X, y, decisions = prepare_dataset(raw)
    return list(X.columns), y, decisions


def status_frames(raw: pd.DataFrame, columns: list[str]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return (values, structural, missing) frames aligned on `columns`.

    values     : float; every special code and blank is NaN
    structural : bool; cell held 90/95/995/9990 (question not applicable)
    missing    : bool; cell held 96/99/999/9999 or blank text (nonresponse)
    """
    values, structural, missing = {}, {}, {}
    for name in columns:
        series = raw[name]
        s_mask, m_mask, blank = code_masks(series)
        numeric = pd.to_numeric(series.astype("string").str.strip(), errors="coerce")
        s_mask = s_mask.fillna(False).astype(bool)
        m_mask = (m_mask.fillna(False) | blank.fillna(False)).astype(bool)
        values[name] = numeric.mask(s_mask | m_mask).astype(float)
        structural[name] = s_mask
        missing[name] = m_mask
    return (pd.DataFrame(values, index=raw.index),
            pd.DataFrame(structural, index=raw.index),
            pd.DataFrame(missing, index=raw.index))


def fold_vector(y: pd.Series, seed: int = SEED) -> np.ndarray:
    """Same split the team script writes to data/processed/folds.csv."""
    from sklearn.model_selection import StratifiedKFold
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    fold = np.empty(len(y), dtype=np.int8)
    for number, (_, held_out) in enumerate(splitter.split(np.zeros(len(y)), y)):
        fold[held_out] = number
    return fold
