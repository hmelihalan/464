"""Run the B2 grid from the repository root with python -m track_b_classification.code.run_all.

--resume keeps the finished pairs in results/grid_progress.csv after an interrupted run.
Use it only if the classifiers and the contract did not change in between.
--skip-grid keeps the finished grid and makes only the tables and figures.
"""
import argparse
import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import perf_counter

import pandas as pd
from threadpoolctl import threadpool_limits

from flourish import STRATEGIES
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from flourish.run_info import write_run_info
from track_b_classification.code.classifiers import build_classifiers

RESULTS = Path(__file__).resolve().parents[1] / "results"
PARTS = RESULTS / "oof_parts"  # predictions per pair, not in Git
COLUMNS = "strategy algorithm fold tn fp fn tp ca f1 precision recall gps auc fit_seconds".split()
OOF_COLUMNS = ["strategy", "child_id", "fold", "y_true", "y_score", "y_pred"]
SLOWEST_FIRST = ("SVM-RBF", "MLP", "AdaBoost", "ExtraTrees", "Bagging")


def part_path(strategy, name):
    return PARTS / f"{strategy}_{name}.csv.gz"


def run_pair(strategy, name):
    start = perf_counter()
    with threadpool_limits(limits=1):
        oof = oof_predict(strategy, build_classifiers()[name], seed=464)
    rows = []
    for fold, part in oof.groupby("fold"):
        rows.append(dict(strategy=strategy, algorithm=name, fold=fold,
                         **fold_metrics(part.y_true, part.y_pred, part.y_score),
                         fit_seconds=oof.attrs["fit_seconds"][fold]))
    if len(rows) != 5 or len(oof) != 32934 or not oof.child_id.is_unique:
        raise ValueError("Incomplete folds or duplicate predictions")
    oof.assign(strategy=strategy)[OOF_COLUMNS].to_csv(part_path(strategy, name), index=False)
    return rows, perf_counter() - start


def finished_rows(progress):
    """Return the rows of the pairs that need no new run."""
    frame = pd.read_csv(progress)
    return [row for (s, name), part in frame.groupby(["strategy", "algorithm"])
            if sorted(part.fold) == list(range(5)) and (name != "LogReg" or part_path(s, name).is_file())
            for row in part.to_dict("records")]


def make_outputs():
    """Make the tables and figures from the finished grid."""
    from track_b_classification.code import (
        confidence, main_results, predictor_importance, strategy_comparison, subgroup_reliability, table_02)
    for step in (table_02, main_results, strategy_comparison, predictor_importance, subgroup_reliability,
                 confidence):
        step.main()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resume", action="store_true", help="run only the missing pairs")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--skip-grid", action="store_true", help="only make the tables and figures")
    options = parser.parse_args()
    if options.skip_grid:
        make_outputs()
        return
    start = perf_counter()
    PARTS.mkdir(parents=True, exist_ok=True)
    progress = RESULTS / "grid_progress.csv"
    rows = finished_rows(progress) if options.resume else []
    done = {(row["strategy"], row["algorithm"]) for row in rows}
    names = sorted(build_classifiers(), key=lambda n: SLOWEST_FIRST.index(n) if n in SLOWEST_FIRST else 99)
    todo = [(s, name) for name in names for s in STRATEGIES if (s, name) not in done]
    logging.basicConfig(filename=RESULTS / "grid.log", filemode="a" if options.resume else "w", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    logging.info("Start: %d pairs kept, %d to run, %d workers", len(done), len(todo), options.workers)
    failures = set()
    with ProcessPoolExecutor(max_workers=options.workers) as pool:
        futures = {pool.submit(run_pair, s, name): (s, name) for s, name in todo}
        for future in as_completed(futures):
            s, name = futures[future]
            try:
                metrics, elapsed = future.result()
            except Exception:
                logging.exception("Failed %s %s", s, name)
                print(f"FAILED {s} {name}, see grid.log", flush=True)
                failures.add(name)
                continue
            rows.extend(metrics)
            pd.DataFrame(rows, columns=COLUMNS).to_csv(progress, index=False)
            print(f"{s} {name}: {elapsed:.1f}s", flush=True)
            logging.info("%s %s %.2fs", s, name, elapsed)
    if failures - {"SVM-RBF"}:
        raise RuntimeError(f"Required models failed: {failures}")
    frame = pd.DataFrame(rows, columns=COLUMNS)
    frame = frame[~frame.algorithm.isin(failures)].sort_values(COLUMNS[:3])
    if len(frame) != (220 if failures else 240) or frame.duplicated(COLUMNS[:3]).any():
        raise ValueError("Incomplete grid")
    pred = pd.concat([pd.read_csv(part_path(s, "LogReg")) for s in STRATEGIES])
    if len(pred) != 131736 or pred.duplicated(["strategy", "child_id"]).any():
        raise ValueError("Incomplete LogReg predictions")
    frame.to_csv(RESULTS / "fold_metrics.csv", index=False)
    pred.sort_values(["strategy", "child_id"]).to_csv(RESULTS / "oof_logreg.csv.gz", index=False)
    write_run_info(RESULTS, seed=464)
    progress.unlink()
    print(f"{len(frame)} folds, {len(pred)} predictions, {perf_counter()-start:.1f}s, failures={failures}")
    make_outputs()


if __name__ == "__main__":
    main()
