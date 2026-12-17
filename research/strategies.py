"""Configurable preprocessing used by the research probes (not shared policy).

A strategy is described by four independent factors so that one factor can be
changed while the others stay fixed:

  structural : "merge"  - 90/95 codes and nonresponse are the same NaN
               "level"  - in one-hot encoded columns a structural code is its
                          own NA_SKIP level and is never imputed
  imputer    : "simple" (median for numbers, mode for categories), "mean_const"
               (mean / explicit MISSING level), "knn", "iterative"
  encoding   : "typed"  - continuous, count and ordinal as numbers; binary and
                          nominal one-hot
               "onehot" - only true measurements numeric; everything else one-hot
               "numeric"- every column as its numeric code (no one-hot)
  scaler     : "standard", "robust", "minmax"

All statistics are fitted on the training rows passed to `fit_transform`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer, KNNImputer
from sklearn.linear_model import BayesianRidge
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, RobustScaler, StandardScaler

SKIP, MISSING = -1.0, -2.0
SCALERS = {"standard": StandardScaler, "robust": RobustScaler, "minmax": MinMaxScaler}


@dataclass(frozen=True)
class Strategy:
    name: str
    structural: str = "merge"
    imputer: str = "simple"
    encoding: str = "typed"
    scaler: str = "standard"

    def __post_init__(self) -> None:
        allowed = {"structural": ("merge", "level"),
                   "imputer": ("simple", "mean_const", "knn", "iterative"),
                   "encoding": ("typed", "onehot", "numeric"), "scaler": tuple(SCALERS)}
        for factor, options in allowed.items():
            if getattr(self, factor) not in options:
                raise ValueError(f"{factor} must be one of {options}, got {getattr(self, factor)!r}")


def split_columns(types: pd.Series, encoding: str) -> tuple[list[str], list[str]]:
    """Return (numeric columns, one-hot columns) for an encoding choice."""
    if encoding == "numeric":
        return list(types.index), []
    numeric_types = {"continuous"} if encoding == "onehot" else {"continuous", "count", "ordinal"}
    numeric = [c for c in types.index if types[c] in numeric_types]
    return numeric, [c for c in types.index if types[c] not in numeric_types]


def _mode(frame: np.ndarray) -> np.ndarray:
    out = np.zeros(frame.shape[1])
    for j in range(frame.shape[1]):
        col = frame[:, j]
        col = col[~np.isnan(col)]
        if col.size:
            vals, counts = np.unique(col, return_counts=True)
            out[j] = vals[counts.argmax()]
    return out


def _snap(values: np.ndarray, train_valid: np.ndarray) -> np.ndarray:
    """Round imputed category codes to the nearest level seen in training."""
    out = values.copy()
    for j in range(values.shape[1]):
        levels = np.unique(train_valid[:, j][~np.isnan(train_valid[:, j])])
        if levels.size:
            idx = np.abs(values[:, j][:, None] - levels[None, :]).argmin(axis=1)
            out[:, j] = levels[idx]
    return out


def fit_transform(strategy: Strategy, values: pd.DataFrame, structural: pd.DataFrame,
                  types: pd.Series, train: np.ndarray, test: np.ndarray,
                  max_donors: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Fit every statistic on `train` and transform both parts.

    max_donors caps the training rows the KNN imputer keeps as donors (a seeded
    random subset of `train`), which keeps it tractable on large samples.
    """
    if not structural.columns.equals(values.columns):
        raise ValueError("values and structural must have the same columns in the same order")
    numeric_cols, onehot_cols = split_columns(types, strategy.encoding)
    V = values.to_numpy(float)
    S = structural.to_numpy(bool)
    col_index = {c: i for i, c in enumerate(values.columns)}
    num_idx = [col_index[c] for c in numeric_cols]
    cat_idx = [col_index[c] for c in onehot_cols]
    level = strategy.structural == "level"

    filled = V.copy()
    if strategy.imputer in ("knn", "iterative"):
        # Multivariate imputers see every column on a common 0-1 scale.
        lo = np.nanmin(V[train], axis=0); hi = np.nanmax(V[train], axis=0)
        lo = np.where(np.isnan(lo), 0.0, lo); span = np.where((hi - lo) > 0, hi - lo, 1.0)
        span = np.where(np.isnan(span), 1.0, span)
        unit = (V - lo) / span
        if strategy.imputer == "knn":
            model = KNNImputer(n_neighbors=5, keep_empty_features=True)
        else:
            model = IterativeImputer(estimator=BayesianRidge(), max_iter=3, n_nearest_features=20,
                                     sample_posterior=False, random_state=464, keep_empty_features=True)
        donors = train
        if strategy.imputer == "knn" and max_donors is not None and len(train) > max_donors:
            donors = np.random.default_rng(464).choice(train, size=max_donors, replace=False)
        model.fit(unit[donors])
        dense = np.vstack([model.transform(unit[train]), model.transform(unit[test])])
        rows = np.concatenate([train, test])
        filled[rows] = dense * span + lo
        discrete = [col_index[c] for c in values.columns if types[c] != "continuous"]
        snapped = _snap(filled[:, discrete], V[train][:, discrete])
        filled[:, discrete] = np.where(np.isnan(V[:, discrete]), snapped, V[:, discrete])
    else:
        centre = np.nanmean if strategy.imputer == "mean_const" else np.nanmedian
        if num_idx:
            with np.errstate(all="ignore"):
                stat = centre(V[train][:, num_idx], axis=0)
            stat = np.where(np.isnan(stat), 0.0, stat)
            block = V[:, num_idx]
            filled[:, num_idx] = np.where(np.isnan(block), stat, block)
        if cat_idx:
            block = V[:, cat_idx]
            if strategy.imputer == "mean_const":
                filled[:, cat_idx] = np.where(np.isnan(block), MISSING, block)
            else:
                filled[:, cat_idx] = np.where(np.isnan(block), _mode(V[train][:, cat_idx]), block)
    if level and cat_idx:
        block = filled[:, cat_idx]
        filled[:, cat_idx] = np.where(S[:, cat_idx], SKIP, block)

    parts_train, parts_test = [], []
    if num_idx:
        scaler = SCALERS[strategy.scaler]().fit(filled[train][:, num_idx])
        parts_train.append(scaler.transform(filled[train][:, num_idx]))
        parts_test.append(scaler.transform(filled[test][:, num_idx]))
    if cat_idx:
        encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False).fit(filled[train][:, cat_idx])
        parts_train.append(encoder.transform(filled[train][:, cat_idx]))
        parts_test.append(encoder.transform(filled[test][:, cat_idx]))
    return np.hstack(parts_train), np.hstack(parts_test)


# Meeting table (docs/toplanti) read literally, plus one-factor variants around a typed baseline.
STRATEGIES = [
    Strategy("M_S1_naive", "merge", "simple", "numeric", "standard"),
    Strategy("M_S2_structural", "level", "simple", "onehot", "robust"),
    Strategy("M_S3_knn", "merge", "knn", "onehot", "minmax"),
    Strategy("B0_typed_baseline", "merge", "simple", "typed", "standard"),
    Strategy("B1_skip_level", "level", "simple", "typed", "standard"),
    Strategy("B2_knn", "merge", "knn", "typed", "standard"),
    Strategy("B3_iterative", "merge", "iterative", "typed", "standard"),
    Strategy("B4_mean_const", "merge", "mean_const", "typed", "standard"),
    Strategy("B5_all_onehot", "merge", "simple", "onehot", "standard"),
    Strategy("B6_robust", "merge", "simple", "typed", "robust"),
    Strategy("B7_minmax", "merge", "simple", "typed", "minmax"),
    Strategy("B8_skip_knn", "level", "knn", "typed", "standard"),
]
