"""A4: how much does each single preprocessing decision change the results?

    python -m track_a_data.code.effects            finished runs are reused
    python -m track_a_data.code.effects --fresh    repeats all 60 runs

Two neighbouring strategies differ in one decision (contract/DECISIONS.md,
section 2). Both are scored on the same folds, so their difference is not
blurred by the variation between folds. Five seeds change the folds and the
fill values of S3 and show how much a difference moves by chance.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import platform
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from threadpoolctl import threadpool_limits

from build_strict_feature_manifest import DATA
from flourish import CONTRACT, ROOT, STRATEGIES
from flourish.data import load_folds
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from flourish.run_info import LIBRARIES
from track_a_data.code import common


# Shared by A4, B2 and C5 (contract/DECISIONS.md, section 1).
CLASSIFIERS = {
    "LogReg": LogisticRegression(C=0.05, max_iter=2000),
    "HistGB": HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, random_state=464),
    "kNN": KNeighborsClassifier(n_neighbors=25),
}
SEEDS = range(464, 469)
CONTRASTS = ("S0_to_S1", "S1_to_S2", "S1_to_S3")
# The solver of LogReg depends slightly on the number of threads. A fixed number
# gives the same result for any number of parallel runs.
THREADS = 4
# contract/DECISIONS.md, section 2: AUC and CA may differ by this much between computers.
TOLERANCE = 0.001
CACHE = common.CACHE / "effects"

Cell = tuple[str, str, int]


def evaluate(strategy: str, classifier: str, seed: int) -> list[dict]:
    """Return the metrics of the five folds of one cross-validation run."""
    with threadpool_limits(THREADS):
        oof = oof_predict(strategy, CLASSIFIERS[classifier], seed)
    return [
        {"fold": int(fold)} | fold_metrics(part["y_true"], part["y_pred"], part["y_score"])
        for fold, part in oof.groupby("fold")
    ]


def fingerprint() -> str:
    """Identify everything that a run depends on: data, contract, shared code, models and versions."""
    digest = hashlib.sha256(DATA.read_bytes())
    sources = [*sorted(CONTRACT.glob("*.csv")), *sorted((ROOT / "flourish").glob("*.py")),
               ROOT / "build_strict_feature_manifest.py", ROOT / "special_code_policy.py"]
    for path in sources:
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    digest.update(repr((CLASSIFIERS, THREADS, platform.python_version())).encode())
    digest.update(repr([version(name) for name in LIBRARIES]).encode())
    return digest.hexdigest()


def _cache_path(cell: Cell) -> Path:
    return CACHE / ("_".join(map(str, cell)) + ".json")


def load(cell: Cell, inputs: str) -> list[dict] | None:
    """Return a finished run from the cache, or None if it is absent or its inputs changed."""
    path = _cache_path(cell)
    if not path.exists():
        return None
    stored = json.loads(path.read_text(encoding="utf-8"))
    return stored["folds"] if stored["inputs"] == inputs else None


def load_or_run(cell: Cell, inputs: str) -> list[dict]:
    """Return a finished run, or run it and store it."""
    folds = load(cell, inputs)
    if folds is not None:
        return folds
    folds = evaluate(*cell)
    path = _cache_path(cell)
    path.parent.mkdir(parents=True, exist_ok=True)
    unfinished = path.with_suffix(".tmp")
    unfinished.write_text(json.dumps({"inputs": inputs, "folds": folds}), encoding="utf-8")
    unfinished.replace(path)
    return folds


def run_all_cells(fresh: bool = False) -> pd.DataFrame:
    """Return 300 rows: 4 strategies x 3 classifiers x 5 seeds x 5 folds."""
    cells = list(itertools.product(STRATEGIES, CLASSIFIERS, SEEDS))
    if fresh:
        for path in CACHE.glob("*.json"):
            path.unlink()
    inputs = fingerprint()
    unfinished = [cell for cell in cells if load(cell, inputs) is None]
    print(f"{len(cells) - len(unfinished)} of {len(cells)} runs are already finished", flush=True)
    if unfinished:
        with ProcessPoolExecutor(max(1, (os.cpu_count() or 1) // THREADS)) as pool:
            results = pool.map(load_or_run, unfinished, itertools.repeat(inputs))
            for number, ((strategy, classifier, seed), folds) in enumerate(zip(unfinished, results), start=1):
                auc = sum(fold["auc"] for fold in folds) / len(folds)
                print(f"{number:2d}/{len(unfinished)}  {strategy}  {classifier:<6}  seed {seed}  mean AUC {auc:.4f}",
                      flush=True)
    return pd.DataFrame([
        {"strategy": strategy, "classifier": classifier, "seed": seed} | fold
        for strategy, classifier, seed in cells for fold in load((strategy, classifier, seed), inputs)
    ])


def contrast_table(metrics: pd.DataFrame) -> pd.DataFrame:
    """Return the mean paired difference per contrast, classifier and seed (45 rows).

    delta is the second strategy minus the first, averaged over the same five folds.
    """
    values = metrics.set_index(["strategy", "classifier", "seed", "fold"])[["auc", "ca"]]
    rows = []
    for contrast in CONTRASTS:
        first, second = contrast.split("_to_")
        delta = (values.loc[second] - values.loc[first]).groupby(["classifier", "seed"]).mean()
        for classifier, seed in itertools.product(CLASSIFIERS, SEEDS):
            row = delta.loc[(classifier, seed)]
            rows.append({"contrast": contrast, "classifier": classifier, "seed": seed,
                         "delta_auc": round(row["auc"], 8), "delta_ca": round(row["ca"], 8)})
    return pd.DataFrame(rows)


def _spread(values: pd.Series) -> tuple[float, float, int]:
    """Return the mean, the SD and the number of seeds that agree on the sign."""
    same_sign = int(max(values.gt(0).sum(), values.lt(0).sum()))
    return round(values.mean(), 8), round(values.std(ddof=1), 8), same_sign


def _verdict(mean: float, sd: float, same_sign: int) -> str:
    """Classify a difference.

    The first rule was fixed before the runs: the mean must exceed its SD over
    the five seeds, and all seeds must agree on the sign. The paired SDs turned
    out so small that differences of 0.0003 passed it. The size limit was added
    after that and only makes the verdict stricter.
    """
    if abs(mean) <= sd or same_sign < len(SEEDS):
        return "no measurable effect"
    return "effect" if abs(mean) >= TOLERANCE else "negligible"


def summarise(effects: pd.DataFrame) -> pd.DataFrame:
    """Return the mean difference, its SD over the seeds and the verdict (Table 5, 9 rows)."""
    children = len(load_folds())
    rows = []
    for (contrast, classifier), part in effects.groupby(["contrast", "classifier"], sort=False):
        row = {"contrast": contrast, "classifier": classifier}
        for metric in ("auc", "ca"):
            mean, sd, same_sign = _spread(part[f"delta_{metric}"])
            row |= {f"mean_delta_{metric}": mean, f"sd_delta_{metric}": sd,
                    f"seeds_with_same_sign_{metric}": same_sign,
                    f"verdict_{metric}": _verdict(mean, sd, same_sign)}
        rows.append(row | {"mean_delta_children": round(row["mean_delta_ca"] * children)})
    return pd.DataFrame(rows)


def classifier_gap(metrics: pd.DataFrame) -> pd.DataFrame:
    """Return LogReg minus HistGB per strategy: does the better of the two depend on the strategy?"""
    values = metrics.set_index(["classifier", "strategy", "seed", "fold"])[["auc", "ca"]]
    gaps = (values.loc["LogReg"] - values.loc["HistGB"]).groupby(["strategy", "seed"]).mean()
    rows = []
    for strategy, part in gaps.groupby("strategy"):
        row = {"strategy": strategy}
        for metric in ("auc", "ca"):
            row |= dict(zip((f"mean_gap_{metric}", f"sd_gap_{metric}", f"seeds_with_same_sign_{metric}"),
                            _spread(part[metric])))
        rows.append(row)
    return pd.DataFrame(rows)


def context(metrics: pd.DataFrame, summary: pd.DataFrame) -> dict:
    """Return the figures that the report needs to put Table 5 into perspective.

    The missing-value contrasts are S1_to_S2 and S1_to_S3. fold_sd_auc is the SD
    of AUC over the five folds, averaged over strategies and seeds.
    """
    na = summary[summary["contrast"].ne("S0_to_S1")]
    fold_sd = metrics.groupby(["classifier", "strategy", "seed"])["auc"].std(ddof=1).groupby("classifier").mean()
    return {
        "na_contrasts": len(na),
        "largest_na_delta_auc": float(na["mean_delta_auc"].abs().max()),
        "largest_na_delta_ca": float(na["mean_delta_ca"].abs().max()),
        "na_contrasts_with_effect": {
            metric: int(na[f"verdict_{metric}"].eq("effect").sum()) for metric in ("auc", "ca")},
        "na_contrasts_with_consistent_sign_auc": int(na["verdict_auc"].ne("no measurable effect").sum()),
        "fold_sd_auc": {classifier: round(float(fold_sd[classifier]), 6) for classifier in CLASSIFIERS},
    }


def main(fresh: bool = False) -> None:
    metrics = run_all_cells(fresh)
    common.write_table(metrics, "strategy_fold_metrics.csv")
    effects = contrast_table(metrics)
    common.write_table(effects, "strategy_effects.csv")
    summary = summarise(effects)
    common.write_table(summary, "strategy_effects_summary.csv")
    gap = classifier_gap(metrics)
    common.write_table(gap, "classifier_gap.csv")
    path = common.RESULTS / "strategy_effects_context.json"
    path.write_text(json.dumps(context(metrics, summary), indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {path.relative_to(ROOT).as_posix()}")
    for metric in ("auc", "ca"):
        print(f"\nChange in {metric.upper()}, second strategy minus first, {len(SEEDS)} seeds")
        short = {f"mean_delta_{metric}": "mean", f"sd_delta_{metric}": "SD",
                 f"seeds_with_same_sign_{metric}": "same sign", f"verdict_{metric}": "verdict"}
        print(summary[["contrast", "classifier", *short]].rename(columns=short).to_string(
            index=False, formatters={"mean": "{:+.4f}".format, "SD": "{:.4f}".format}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compare neighbouring strategies on the same folds.")
    parser.add_argument("--fresh", action="store_true", help="repeat all 60 cross-validation runs")
    main(parser.parse_args().fresh)
