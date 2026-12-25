"""Acceptance checks for the analysis of single preprocessing decisions (A4)."""

import itertools

import pandas as pd
import pytest

from flourish import STRATEGIES
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from track_a_data.code import common, effects


CONTRASTS = ("S0_to_S1", "S1_to_S2", "S1_to_S3")
SEEDS = range(464, 469)


def made_up_metrics(auc):
    """Return a fold table in which only the AUC of S1 differs: auc[seed] on every fold."""
    rows = [
        {"strategy": strategy, "classifier": classifier, "seed": seed, "fold": fold,
         "auc": auc[seed - 464] if strategy == "S1" else 0.8, "ca": 0.7}
        for strategy, classifier, seed, fold in itertools.product(STRATEGIES, effects.CLASSIFIERS, SEEDS, range(5))
    ]
    return pd.DataFrame(rows)


def verdict_of(auc):
    summary = effects.summarise(effects.contrast_table(made_up_metrics(auc)))
    return summary.set_index(["contrast", "classifier"]).loc[("S0_to_S1", "LogReg")]


@pytest.fixture(scope="module")
def stored_metrics():
    return pd.read_csv(common.RESULTS / "strategy_fold_metrics.csv")


def test_classifiers_are_the_shared_ones():
    assert {name: str(model) for name, model in effects.CLASSIFIERS.items()} == {
        "LogReg": "LogisticRegression(C=0.05, max_iter=2000)",
        "HistGB": "HistGradientBoostingClassifier(learning_rate=0.08, max_iter=150,\n"
                  "                               random_state=464)",
        "kNN": "KNeighborsClassifier(n_neighbors=25)",
    }


def test_contrast_is_the_second_strategy_minus_the_first():
    table = effects.contrast_table(made_up_metrics([0.81] * 5))
    assert len(table) == 45
    delta = table[table["classifier"].eq("kNN") & table["seed"].eq(466)].set_index("contrast")["delta_auc"]
    assert delta.round(6).to_dict() == {"S0_to_S1": 0.01, "S1_to_S2": -0.01, "S1_to_S3": -0.01}


def test_effect_needs_a_mean_above_the_seed_sd_one_sign_and_a_size_above_the_tolerance():
    clear = verdict_of([0.810, 0.811, 0.809, 0.810, 0.810])
    assert clear["verdict_auc"] == "effect"
    assert clear["mean_delta_auc"] == pytest.approx(0.010)
    assert clear["sd_delta_auc"] == pytest.approx(0.000707, abs=1e-6)
    assert clear["seeds_with_same_sign_auc"] == 5

    mixed_sign = verdict_of([0.804, 0.804, 0.804, 0.804, 0.799])
    assert mixed_sign["mean_delta_auc"] > mixed_sign["sd_delta_auc"]
    assert mixed_sign["verdict_auc"] == "no measurable effect"

    below_sd = verdict_of([0.8001, 0.8001, 0.8001, 0.8001, 0.8030])
    assert below_sd["seeds_with_same_sign_auc"] == 5
    assert below_sd["mean_delta_auc"] < below_sd["sd_delta_auc"]
    assert below_sd["verdict_auc"] == "no measurable effect"
    assert below_sd["verdict_ca"] == "no measurable effect"

    tiny = verdict_of([0.8005, 0.8006, 0.8005, 0.8004, 0.8005])
    assert tiny["mean_delta_auc"] > tiny["sd_delta_auc"]
    assert tiny["seeds_with_same_sign_auc"] == 5
    assert tiny["verdict_auc"] == "negligible"


def test_classifier_gap_shows_whether_the_leading_model_changes():
    metrics = made_up_metrics([0.81] * 5)
    metrics.loc[metrics["classifier"].eq("LogReg"), "auc"] -= 0.004
    gap = effects.classifier_gap(metrics).set_index("strategy")
    assert gap.index.tolist() == list(STRATEGIES)
    assert gap["mean_gap_auc"].round(6).eq(-0.004).all()
    assert gap["seeds_with_same_sign_auc"].eq(5).all()
    assert gap["mean_gap_ca"].eq(0).all()


def test_finished_runs_are_kept_until_an_input_changes(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(effects, "CACHE", tmp_path)
    monkeypatch.setattr(effects, "evaluate", lambda *cell: calls.append(cell) or [{"fold": 0, "auc": 0.5}])
    cell = ("S1", "kNN", 464)
    assert effects.load_or_run(cell, "first") == effects.load_or_run(cell, "first") == [{"fold": 0, "auc": 0.5}]
    assert calls == [cell]
    effects.load_or_run(cell, "second")
    assert calls == [cell, cell]


def test_context_summarises_the_missing_value_contrasts_and_the_fold_variation():
    metrics = made_up_metrics([0.81] * 5)
    metrics.loc[metrics["fold"].eq(0), "auc"] += 0.05
    summary = effects.summarise(effects.contrast_table(metrics))
    context = effects.context(metrics, summary)
    assert context["na_contrasts"] == 6
    assert context["largest_na_delta_auc"] == pytest.approx(0.01)
    assert context["largest_na_delta_ca"] == 0
    assert context["na_contrasts_with_effect"] == {"auc": 6, "ca": 0}
    assert context["na_contrasts_with_consistent_sign_auc"] == 6
    assert context["fold_sd_auc"]["LogReg"] == pytest.approx(0.05 / 5 ** 0.5, abs=1e-6)


def test_stored_metrics_cover_every_run(stored_metrics):
    expected = set(itertools.product(STRATEGIES, effects.CLASSIFIERS, SEEDS, range(5)))
    found = list(stored_metrics[["strategy", "classifier", "seed", "fold"]].itertuples(index=False, name=None))
    assert len(found) == len(expected) == 300
    assert set(found) == expected
    confusion = stored_metrics[["tn", "fp", "fn", "tp"]].sum(axis=1)
    assert confusion.isin([6_586, 6_587]).all()


def test_stored_effects_follow_from_the_stored_metrics(stored_metrics):
    table = effects.contrast_table(stored_metrics)
    stored = pd.read_csv(common.RESULTS / "strategy_effects.csv")
    pd.testing.assert_frame_equal(stored, table, check_exact=False, atol=1e-9, rtol=0)
    summary = pd.read_csv(common.RESULTS / "strategy_effects_summary.csv")
    pd.testing.assert_frame_equal(summary, effects.summarise(table), check_exact=False, atol=1e-9, rtol=0)
    assert len(summary) == 9
    assert set(summary["contrast"]) == set(CONTRASTS)
    gap = pd.read_csv(common.RESULTS / "classifier_gap.csv")
    pd.testing.assert_frame_equal(gap, effects.classifier_gap(stored_metrics), check_exact=False, atol=1e-9, rtol=0)


def test_seed_464_agrees_with_the_values_measured_for_the_contract(stored_metrics):
    logreg = stored_metrics.query("classifier == 'LogReg' and seed == 464").groupby("strategy")
    assert logreg["auc"].mean().to_dict() == pytest.approx(
        {"S0": 0.8479, "S1": 0.8539, "S2": 0.8541, "S3": 0.8533}, abs=0.001)
    assert logreg["ca"].mean().to_dict() == pytest.approx(
        {"S0": 0.7738, "S1": 0.7805, "S2": 0.7804, "S3": 0.7801}, abs=0.001)


@pytest.mark.parametrize("strategy, classifier", [("S0", "LogReg")])
def test_a_stored_run_can_be_repeated(stored_metrics, strategy, classifier):
    oof = oof_predict(strategy, effects.CLASSIFIERS[classifier])
    again = [fold_metrics(part["y_true"], part["y_pred"], part["y_score"]) for _, part in oof.groupby("fold")]
    stored = stored_metrics.query("strategy == @strategy and classifier == @classifier and seed == 464")
    assert stored["auc"].tolist() == pytest.approx([row["auc"] for row in again], abs=1e-4)
    assert stored["ca"].tolist() == pytest.approx([row["ca"] for row in again], abs=1e-3)
