import numpy as np
import pandas as pd

from nsch_preprocess import (
    CONTINUOUS,
    EXPLICIT_EXCLUSIONS,
    QUARANTINE,
    TARGET,
    TARGET_PROXIMAL,
    _normalise_column,
    make_preprocessor,
    prepare_dataset,
)


def test_supplied_data_feature_policy():
    raw = pd.read_csv("data/raw/nsch_2023_ml_ready_full.csv", low_memory=False)
    X, y, decisions = prepare_dataset(raw)
    assert X.shape == (1978, 619)
    assert y.value_counts().to_dict() == {0: 1064, 1: 914}
    assert not (set(X) & (EXPLICIT_EXCLUSIONS | TARGET_PROXIMAL | QUARANTINE | {TARGET, "child_id", "YEAR"}))
    assert decisions.status.value_counts().to_dict()["included"] == 619


def test_nonresponse_and_valid_99_are_distinguished():
    birthweight = pd.Series([90, 95, 96, 99, 9999, 112], name="BIRTHWT_OZ_S")
    values, missing = _normalise_column(birthweight, True)
    assert values.iloc[:4].tolist() == [90, 95, 96, 99]
    assert np.isnan(values.iloc[4]) and missing == 1
    poverty = pd.Series([90, 95, 96, 99, 400], name="FPL_I1")
    values, missing = _normalise_column(poverty, True)
    assert values.tolist() == [90, 95, 96, 99, 400] and missing == 0
    category = pd.Series([1, 90, 95, 96, 99, " "], name="sample")
    values, missing = _normalise_column(category, False)
    assert values.iloc[0] == "1" and values.iloc[1:].isna().all() and missing == 5
    age = pd.Series([45, 995, 999], name="A2_AGE")
    values, missing = _normalise_column(age, True)
    assert values[0] == 45 and values.iloc[1:].isna().all() and missing == 2
    height = pd.Series([96, 99, 9990, 9999], name="HEIGHT")
    values, missing = _normalise_column(height, True)
    assert values.iloc[:2].tolist() == [96, 99]
    assert values.iloc[2:].isna().all() and missing == 2


def test_three_strategies_transform_without_nan():
    X = pd.DataFrame({"HEIGHT": [100.0, np.nan, 120.0, 130.0],
                      "example_category": ["1", "2", np.nan, "1"]})
    for strategy in ("median_mode", "mean_constant", "knn_mode"):
        transformed = make_preprocessor(X, strategy, False).fit_transform(X.iloc[:3])
        assert np.isfinite(transformed.data if hasattr(transformed, "data") else transformed).all()


def test_imputation_uses_training_fold_only():
    X = pd.DataFrame({"HEIGHT": [100.0, np.nan, 300.0]})
    transformer = make_preprocessor(X, "median_mode")
    transformer.fit(X.iloc[:2])
    transformed = transformer.transform(X.iloc[[1]])
    # The median in the training rows is 100; the held-out value 300 cannot
    # influence the imputation statistic.
    assert transformer.named_transformers_["numeric"].named_steps["impute"].statistics_[0] == 100
    assert transformed.shape == (1, 1)
