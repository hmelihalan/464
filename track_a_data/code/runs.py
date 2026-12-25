"""The cross-validation runs of A4 and A5, kept on disk so that an interrupted analysis can continue.

A run is one strategy, one classifier and one seed, with or without deleted
answers. This file, flourish/ and the contract decide its result. If one of
them changes, the stored runs are not used again.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import platform
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import PredefinedSplit, cross_val_predict
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from threadpoolctl import threadpool_limits

from build_strict_feature_manifest import DATA
from flourish import CONTRACT, ROOT, STRATEGIES
from flourish.build_contract import make_folds
from flourish.data import load_folds, load_xy
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from flourish.run_info import LIBRARIES
from flourish.strategies import make_preprocessor
from track_a_data.code import common


# Shared by A4, B2 and C5 (contract/DECISIONS.md, section 1).
CLASSIFIERS = {
    "LogReg": LogisticRegression(C=0.05, max_iter=2000),
    "HistGB": HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, random_state=464),
    "kNN": KNeighborsClassifier(n_neighbors=25),
}
SEEDS = range(464, 469)
# The solver of LogReg depends slightly on the number of threads. A fixed number
# gives the same result for any number of parallel runs.
THREADS = 4
CACHE = common.CACHE / "runs"


class Run(NamedTuple):
    strategy: str
    classifier: str
    seed: int
    deleted: float  # probability that an answer is deleted before the run; 0 in A4


def delete_answers(X: pd.DataFrame, share: float, seed: int) -> pd.DataFrame:
    """Return X after deleting each answer with the given probability.

    Strategy and classifier play no part, so all of them get the same gaps. The
    pair of numbers gives the deletions a random stream of their own; S3 starts
    its stream from the seed alone.
    """
    return X.mask(np.random.default_rng((seed, 5)).random(X.shape) < share)


def predict_after_deletion(run: Run) -> pd.DataFrame:
    """Do what flourish.oof.oof_predict does, on data with deleted answers."""
    X, y, _ = load_xy()
    folds = load_folds() if run.seed == 464 else make_folds(y, run.seed)
    model = make_pipeline(make_preprocessor(run.strategy, run.seed), CLASSIFIERS[run.classifier])
    y_score = cross_val_predict(model, delete_answers(X, run.deleted, run.seed), y,
                                cv=PredefinedSplit(folds), method="predict_proba")[:, 1]
    return pd.DataFrame({"fold": folds, "y_true": y, "y_score": y_score, "y_pred": (y_score > 0.5).astype(int)})


def evaluate(run: Run) -> list[dict]:
    """Return the metrics of the five folds."""
    with threadpool_limits(THREADS):
        if run.deleted:
            oof = predict_after_deletion(run)
        else:
            oof = oof_predict(run.strategy, CLASSIFIERS[run.classifier], run.seed)
    return [
        {"fold": int(fold)} | fold_metrics(part["y_true"], part["y_pred"], part["y_score"])
        for fold, part in oof.groupby("fold")
    ]


def fingerprint() -> str:
    """Identify everything that a run depends on: data, contract, code and versions."""
    digest = hashlib.sha256(DATA.read_bytes())
    sources = [*sorted(CONTRACT.glob("*.csv")), *sorted((ROOT / "flourish").glob("*.py")),
               ROOT / "build_strict_feature_manifest.py", ROOT / "special_code_policy.py", Path(__file__)]
    for path in sources:
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    digest.update(repr([platform.python_version(), *map(version, LIBRARIES)]).encode())
    return digest.hexdigest()


def _path(run: Run) -> Path:
    return CACHE / ("_".join(map(str, run)) + ".json")


def load(run: Run, inputs: str) -> list[dict] | None:
    """Return a finished run, or None if it is absent or its inputs changed."""
    path = _path(run)
    if not path.exists():
        return None
    stored = json.loads(path.read_text(encoding="utf-8"))
    return stored["folds"] if stored["inputs"] == inputs else None


def load_or_run(run: Run, inputs: str) -> list[dict]:
    """Return a finished run, or do the run and store it."""
    folds = load(run, inputs)
    if folds is not None:
        return folds
    folds = evaluate(run)
    path = _path(run)
    path.parent.mkdir(parents=True, exist_ok=True)
    unfinished = path.with_suffix(".tmp")
    unfinished.write_text(json.dumps({"inputs": inputs, "folds": folds}), encoding="utf-8")
    unfinished.replace(path)
    return folds


def run_all(deleted: float, fresh: bool) -> pd.DataFrame:
    """Return 300 rows: 4 strategies x 3 classifiers x 5 seeds x 5 folds."""
    everything = [Run(*cell, deleted) for cell in itertools.product(STRATEGIES, CLASSIFIERS, SEEDS)]
    if fresh:
        for run in everything:
            _path(run).unlink(missing_ok=True)
    inputs = fingerprint()
    unfinished = [run for run in everything if load(run, inputs) is None]
    print(f"{len(everything) - len(unfinished)} of {len(everything)} runs are already finished", flush=True)
    if unfinished:
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 1) // THREADS)) as pool:
            results = pool.map(load_or_run, unfinished, itertools.repeat(inputs))
            for number, (run, folds) in enumerate(zip(unfinished, results), start=1):
                auc = sum(fold["auc"] for fold in folds) / len(folds)
                print(f"{number:2d}/{len(unfinished)}  {run.strategy}  {run.classifier:<6}  seed {run.seed}  "
                      f"mean AUC {auc:.4f}", flush=True)
    return pd.DataFrame([
        {"strategy": run.strategy, "classifier": run.classifier, "seed": run.seed} | fold
        for run in everything for fold in load(run, inputs)
    ])
