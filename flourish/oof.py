"""Out-of-fold predictions for one strategy and one classifier."""

from __future__ import annotations

from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.base import clone

from flourish.build_contract import make_folds
from flourish.data import load_folds, load_xy
from flourish.strategies import make_preprocessor


def oof_predict(strategy: str, estimator, seed: int = 464) -> pd.DataFrame:
    """Return child_id, fold, y_true, y_score and y_pred, one row per child.

    Seed 464 uses the contract folds. Another seed makes new folds with the same
    rule and also reseeds the fill values of S3. y_score is the probability of
    class 1, or the decision value if the model has no predict_proba. Use it
    for ranking only. attrs["fit_seconds"] lists the time that the classifier
    needed to fit in folds 0-4, without the preprocessing.
    """
    X, y, child_id = load_xy()
    folds = load_folds() if seed == 464 else make_folds(y, seed)
    y_score = np.empty(len(y))
    y_pred = np.empty(len(y), dtype=int)
    fit_seconds = []
    for fold in range(5):
        held_out = folds.eq(fold).to_numpy()
        preprocessor = make_preprocessor(strategy, seed)
        X_train = preprocessor.fit_transform(X[~held_out])
        X_test = preprocessor.transform(X[held_out])
        start = perf_counter()
        model = clone(estimator).fit(X_train, y[~held_out])
        fit_seconds.append(perf_counter() - start)
        y_pred[held_out] = model.predict(X_test)
        if hasattr(model, "predict_proba"):
            y_score[held_out] = model.predict_proba(X_test)[:, 1]
        else:
            y_score[held_out] = model.decision_function(X_test)
    result = pd.DataFrame({"child_id": child_id, "fold": folds, "y_true": y, "y_score": y_score, "y_pred": y_pred})
    result.attrs["fit_seconds"] = fit_seconds
    return result
