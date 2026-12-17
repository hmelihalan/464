import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))

from strategies import SKIP, STRATEGIES, Strategy, fit_transform, split_columns  # noqa: E402


@pytest.fixture
def toy():
    values = pd.DataFrame({
        "height": [100.0, np.nan, 120.0, 130.0, 500.0, 110.0],
        "scale": [1.0, 2.0, np.nan, 4.0, 4.0, 2.0],
        "flag": [1.0, 2.0, 1.0, np.nan, np.nan, 1.0],
        "group": [1.0, 3.0, 2.0, np.nan, 3.0, 3.0],
    })
    structural = pd.DataFrame(False, index=values.index, columns=values.columns)
    structural.loc[[3, 4], "flag"] = True          # not asked, as opposed to not answered
    types = pd.Series({"height": "continuous", "scale": "ordinal", "flag": "binary", "group": "nominal"})
    return values, structural, types, np.array([0, 1, 2, 3]), np.array([4, 5])


def test_every_strategy_returns_finite_matrices(toy):
    values, structural, types, train, test = toy
    for strategy in STRATEGIES:
        A, B = fit_transform(strategy, values, structural, types, train, test)
        assert A.shape[0] == 4 and B.shape[0] == 2 and A.shape[1] == B.shape[1]
        assert np.isfinite(A).all() and np.isfinite(B).all()


def test_statistics_come_from_training_rows_only(toy):
    values, structural, types, train, test = toy
    strategy = Strategy("probe", "merge", "simple", "typed", "standard")
    A1, B1 = fit_transform(strategy, values, structural, types, train, test)
    changed = values.copy()
    changed.loc[4, "height"] = 9000.0               # held-out row only
    A2, B2 = fit_transform(strategy, changed, structural, types, train, test)
    assert np.allclose(A1, A2)
    assert np.allclose(B1[1], B2[1])


def test_structural_level_is_kept_apart_from_imputed_nonresponse(toy):
    values, structural, types, train, test = toy
    everyone = np.arange(len(values))
    merged, _ = fit_transform(Strategy("m", "merge", "simple", "typed", "standard"), values, structural, types, everyone, everyone)
    levelled, _ = fit_transform(Strategy("l", "level", "simple", "typed", "standard"), values, structural, types, everyone, everyone)
    assert levelled.shape[1] == merged.shape[1] + 1  # one extra NA_SKIP column for `flag`
    assert SKIP < 0


def test_encoding_choice_moves_ordinals_between_blocks(toy):
    _, _, types, _, _ = toy
    assert split_columns(types, "typed") == (["height", "scale"], ["flag", "group"])
    assert split_columns(types, "onehot") == (["height"], ["scale", "flag", "group"])
    assert split_columns(types, "numeric") == (["height", "scale", "flag", "group"], [])


@pytest.mark.parametrize("imputer", ["knn", "iterative"])
def test_multivariate_imputers_ignore_held_out_rows_on_shuffled_indices(toy, imputer):
    values, structural, types, _, _ = toy
    train, test = np.array([5, 0, 3, 2]), np.array([4, 1])   # shuffled, not contiguous
    strategy = Strategy("probe", "merge", imputer, "typed", "standard")
    A1, _ = fit_transform(strategy, values, structural, types, train, test)
    changed = values.copy()
    changed.loc[4, "height"] = 9000.0
    changed.loc[1, "scale"] = 1.0
    A2, _ = fit_transform(strategy, changed, structural, types, train, test)
    assert np.allclose(A1, A2)


def test_knn_snaps_discrete_columns_to_training_levels(toy):
    values, structural, types, train, test = toy
    strategy = Strategy("probe", "merge", "knn", "numeric", "minmax")
    A, B = fit_transform(strategy, values, structural, types, train, test)
    group = np.concatenate([A[:, 3], B[:, 3]])               # nominal column, training levels 1, 2, 3
    assert set(np.round(group * 2 + 1, 6)) <= {1.0, 2.0, 3.0}


def test_level_leaves_numeric_columns_imputed(toy):
    values, structural, types, _, _ = toy
    structural = structural.copy()
    structural.loc[2, "scale"] = True                         # ordinal column: numeric block under typed
    everyone = np.arange(len(values))
    merged, _ = fit_transform(Strategy("m", "merge", "simple", "typed", "standard"), values, structural, types, everyone, everyone)
    levelled, _ = fit_transform(Strategy("l", "level", "simple", "typed", "standard"), values, structural, types, everyone, everyone)
    assert np.allclose(merged[:, :2], levelled[:, :2])


def test_unknown_factor_is_rejected():
    with pytest.raises(ValueError):
        Strategy("typo", structural="levels")
