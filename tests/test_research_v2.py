"""Checks for the revised-dataset research helpers (research/v2)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
sys.path.insert(0, str(ROOT / "research" / "v2"))

import data as v2  # noqa: E402
from strategies import Strategy, fit_transform  # noqa: E402

needs_data = pytest.mark.skipif(not v2.RAW_PATH.exists(), reason="revised dataset file is not in the repository")


@pytest.fixture(scope="module")
def raw() -> pd.DataFrame:
    return v2.load_raw()


@needs_data
def test_feature_columns_exclude_id_target_and_design(raw):
    features = v2.feature_columns(raw)
    assert len(features) == 150
    assert not {v2.IDENTIFIER, v2.TARGET, *v2.DESIGN} & set(features)


@needs_data
def test_status_frames_blank_exactly_the_code_cells(raw):
    features = v2.feature_columns(raw)
    values, structural, missing = v2.status_frames(raw, features)
    block = raw[features]
    assert int(structural.to_numpy().sum()) == int(block.isin([95, 96]).to_numpy().sum())
    assert int(missing.to_numpy().sum()) == int((block == 99).to_numpy().sum())
    assert int(values.isna().to_numpy().sum()) == int((structural | missing).to_numpy().sum())
    assert not (structural & missing).to_numpy().any()
    assert float(np.nanmax(values.to_numpy())) < 90  # no code survives as a value


@needs_data
def test_type_map_has_no_constant_and_covers_every_feature(raw):
    features = v2.feature_columns(raw)
    kinds = v2.type_map(v2.status_frames(raw, features)[0])
    assert list(kinds.index) == features
    assert set(kinds) <= {"binary", "count", "nominal", "ordinal"}
    assert (v2.COUNT | v2.NOMINAL) <= set(features)


@needs_data
def test_redundancy_finds_identical_copies(raw):
    features = v2.feature_columns(raw)
    duplicate_of, coarsening_of = v2.redundancy(raw, features)
    assert len(duplicate_of) == 18
    for copy, kept in duplicate_of.items():
        assert (raw[copy] == raw[kept]).all()
        assert kept not in duplicate_of
    assert "K8Q31" in coarsening_of["DiffCare_23"]


def test_knn_donor_cap_keeps_output_finite_and_train_only():
    rng = np.random.default_rng(0)
    values = pd.DataFrame(rng.integers(1, 5, size=(400, 6)).astype(float), columns=list("abcdef"))
    values = values.mask(rng.random(values.shape) < 0.2)
    structural = pd.DataFrame(False, index=values.index, columns=values.columns)
    types = pd.Series("ordinal", index=values.columns)
    train, test = np.arange(300), np.arange(300, 400)
    strategy = Strategy("knn_capped", "merge", "knn", "typed", "standard")
    capped_train, capped_test = fit_transform(strategy, values, structural, types, train, test, max_donors=50)
    assert capped_train.shape == (300, 6) and capped_test.shape == (100, 6)
    assert np.isfinite(capped_train).all() and np.isfinite(capped_test).all()
    changed = values.copy()
    changed.iloc[300:] = changed.iloc[300:].to_numpy()[::-1]
    again_train, _ = fit_transform(strategy, changed, structural, types, train, test, max_donors=50)
    assert np.allclose(capped_train, again_train)  # held-out rows never influence training output


def test_skip_level_exists_only_in_one_hot_columns():
    """Documents the limit behind probe 08: an ordinal column gets no NA_SKIP level."""
    values = pd.DataFrame({"a": [1.0, 2.0, 3.0, np.nan] * 10, "b": [1.0, 2.0, 2.0, np.nan] * 10})
    structural = values.isna()
    train, test = np.arange(30), np.arange(30, 40)
    level = Strategy("skip_level", "level", "simple", "typed", "standard")
    as_ordinal, _ = fit_transform(level, values, structural, pd.Series("ordinal", index=values.columns), train, test)
    as_nominal, _ = fit_transform(level, values, structural, pd.Series("nominal", index=values.columns), train, test)
    assert as_ordinal.shape[1] == 2            # skip cells were imputed, no extra level
    assert as_nominal.shape[1] == 3 + 1 + 2 + 1  # valid levels plus one NA_SKIP level per column


@needs_data
def test_not_applicable_columns_resolve_to_kept_features(raw):
    features = v2.feature_columns(raw)
    duplicate_of, _ = v2.redundancy(raw, features)
    assert duplicate_of["CareCoorR_23"] == "CareCoor_23"
    assert duplicate_of["npmCareCoorR_23"] == "CareCoor_23"
    assert (raw["CareCoor_23"] == 0).sum() == (raw["CareCoorR_23"] == 0).sum() > 0
