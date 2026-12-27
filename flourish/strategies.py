"""The four preprocessing strategies S0-S3.

The 11 count features get the same treatment everywhere: median, then scaling.
The other 120 features differ in one decision between neighbouring strategies:

    S0  most frequent code, kept as a number and scaled
    S1  most frequent code, one-hot                         (S0 to S1: encoding)
    S2  separate MISSING level, one-hot                     (S1 to S2: representation)
    S3  random draw from the training values, one-hot       (S1 to S3: fill method)
"""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, OneToOneFeatureMixin, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.validation import check_is_fitted, validate_data

from flourish import STRATEGIES
from flourish.data import COUNT_FEATURES, FEATURES


MISSING = -1.0  # the MISSING level of S2; survey codes are never negative
CATEGORY_FEATURES = [name for name in FEATURES if name not in COUNT_FEATURES]


class RandomSampleImputer(OneToOneFeatureMixin, TransformerMixin, BaseEstimator):
    """Fill each missing cell with a random draw from the column's training values.

    The generator restarts at every transform, so equal input gives equal output.
    """

    def __init__(self, seed: int = 464):
        self.seed = seed

    def __sklearn_tags__(self):
        tags = super().__sklearn_tags__()
        tags.input_tags.allow_nan = True
        return tags

    def fit(self, X, y=None):
        X = validate_data(self, X, dtype=float, ensure_all_finite="allow-nan")
        self.observed_ = [column[~np.isnan(column)] for column in X.T]
        return self

    def transform(self, X):
        check_is_fitted(self)
        X = validate_data(self, X, dtype=float, ensure_all_finite="allow-nan", reset=False, copy=True)
        rng = np.random.default_rng(self.seed)
        for column, observed in zip(X.T, self.observed_):
            missing = np.isnan(column)
            column[missing] = rng.choice(observed, size=missing.sum())
        return X


def make_preprocessor(strategy: str, seed: int = 464) -> ColumnTransformer:
    """Return an unfitted transformer with dense output. The seed affects S3 only."""
    if strategy not in STRATEGIES:
        raise ValueError(f"strategy must be one of {STRATEGIES}, got {strategy!r}")
    if strategy == "S2":
        fill = SimpleImputer(strategy="constant", fill_value=MISSING)
    elif strategy == "S3":
        fill = RandomSampleImputer(seed=seed)
    else:
        fill = SimpleImputer(strategy="most_frequent")
    if strategy == "S0":
        encode = StandardScaler()
    else:
        encode = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    return ColumnTransformer([
        ("count", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), COUNT_FEATURES),
        ("category", make_pipeline(fill, encode), CATEGORY_FEATURES),
    ])


def encoded_feature_source(preprocessor: ColumnTransformer) -> list[str]:
    """Return the raw feature behind each output column of a fitted preprocessor."""
    encoder = preprocessor.named_transformers_["category"][-1]
    if not isinstance(encoder, OneHotEncoder):
        return COUNT_FEATURES + CATEGORY_FEATURES
    levels = [len(categories) for categories in encoder.categories_]
    return COUNT_FEATURES + np.repeat(CATEGORY_FEATURES, levels).tolist()
