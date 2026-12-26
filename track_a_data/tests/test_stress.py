"""Acceptance checks for the test with 20% of the answers deleted (A5)."""

import itertools

import pandas as pd
import pytest

from flourish import STRATEGIES
from track_a_data.code import common, effects, runs, stress


@pytest.fixture(scope="module")
def stored_metrics():
    return pd.read_csv(common.RESULTS / "stress_fold_metrics.csv")


@pytest.fixture(scope="module")
def original_metrics():
    return pd.read_csv(common.RESULTS / "strategy_fold_metrics.csv")


def made_up_metrics(auc):
    cells = itertools.product(STRATEGIES, runs.CLASSIFIERS, runs.SEEDS, range(5))
    return pd.DataFrame([
        {"strategy": strategy, "classifier": classifier, "seed": seed, "fold": fold,
         "auc": auc + 0.001 * (seed - 466), "ca": 0.7}
        for strategy, classifier, seed, fold in cells
    ])


def test_change_is_the_score_after_the_deletion_minus_the_score_before():
    table = stress.change_table(made_up_metrics(0.85), made_up_metrics(0.83))
    assert len(table) == len(table[["strategy", "classifier"]].drop_duplicates()) == 12
    row = table.iloc[0]
    assert (row["auc_before"], row["auc_after"]) == pytest.approx((0.85, 0.83))
    assert (row["mean_delta_auc"], row["sd_delta_auc"]) == pytest.approx((-0.02, 0))
    assert row["mean_delta_ca"] == 0


def test_stored_metrics_cover_every_run(stored_metrics):
    expected = set(itertools.product(STRATEGIES, runs.CLASSIFIERS, runs.SEEDS, range(5)))
    found = list(stored_metrics[["strategy", "classifier", "seed", "fold"]].itertuples(index=False, name=None))
    assert len(found) == len(expected) == 300
    assert set(found) == expected


def test_stored_tables_follow_from_the_stored_metrics(stored_metrics, original_metrics):
    for file, table in (
        ("stress_mcar20.csv", stress.change_table(original_metrics, stored_metrics)),
        ("stress_effects_summary.csv", effects.summarise(effects.contrast_table(stored_metrics))),
    ):
        stored = pd.read_csv(common.RESULTS / file)
        pd.testing.assert_frame_equal(stored, table, check_exact=False, atol=1e-8, rtol=0)
    assert len(pd.read_csv(common.RESULTS / "stress_mcar20.csv")) == 12


def test_a_stored_run_can_be_repeated(stored_metrics):
    again = pd.DataFrame(runs.evaluate(runs.Run("S0", "LogReg", 464, stress.DELETED)))
    stored = stored_metrics.query("strategy == 'S0' and classifier == 'LogReg' and seed == 464")
    assert stored["auc"].tolist() == pytest.approx(again["auc"].tolist(), abs=1e-4)
    assert stored["ca"].tolist() == pytest.approx(again["ca"].tolist(), abs=1e-3)
