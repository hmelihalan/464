"""Acceptance checks for the cross-validation runs behind A4 and A5."""

import pandas as pd
import pytest

from flourish import ROOT
from flourish.oof import oof_predict
from track_a_data.code import common, runs
from track_a_data.code.runs import Run


def test_classifiers_are_the_shared_ones():
    assert {name: str(model) for name, model in runs.CLASSIFIERS.items()} == {
        "LogReg": "LogisticRegression(C=0.05, max_iter=2000)",
        "HistGB": "HistGradientBoostingClassifier(learning_rate=0.08, max_iter=150,\n"
                  "                               random_state=464)",
        "kNN": "KNeighborsClassifier(n_neighbors=25)",
    }


def test_finished_runs_are_kept_until_an_input_changes(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(runs, "CACHE", tmp_path)
    monkeypatch.setattr(runs, "evaluate", lambda run: calls.append(run) or [{"fold": 0, "auc": 0.5}])
    run = Run("S1", "kNN", 464, 0)
    assert runs.load_or_run(run, "first") == runs.load_or_run(run, "first") == [{"fold": 0, "auc": 0.5}]
    assert calls == [run]
    runs.load_or_run(run, "second")
    assert calls == [run, run]
    with_deletions = run._replace(deleted=0.2)
    runs.load_or_run(with_deletions, "second")
    assert calls[-1] == with_deletions


@pytest.mark.parametrize("changed", [
    "contract/folds_seed464.csv", "contract/feature_manifest.csv", "flourish/strategies.py", "special_code_policy.py"])
def test_a_change_in_the_contract_or_the_shared_code_changes_the_fingerprint(changed, tmp_path, monkeypatch):
    before = runs.fingerprint()
    for folder, pattern in (("contract", "*.csv"), ("flourish", "*.py"), ("", "*.py")):
        (tmp_path / folder).mkdir(exist_ok=True)
        for source in (ROOT / folder).glob(pattern):
            (tmp_path / folder / source.name).write_bytes(source.read_bytes())
    monkeypatch.setattr(runs, "ROOT", tmp_path)
    monkeypatch.setattr(runs, "CONTRACT", tmp_path / "contract")
    path = tmp_path / changed
    content = path.read_bytes().replace(b"\r\n", b"\n")
    path.write_bytes(content.replace(b"\n", b"\r\n"))
    assert runs.fingerprint() == before  # neither the folder nor the line ends matter
    path.write_bytes(content + b"\n")
    assert runs.fingerprint() != before


def test_a_fifth_of_the_answers_is_deleted_and_nothing_else_changes():
    X, _, _ = common.read_xy()
    result = runs.delete_answers(X, 0.2, 464)
    answered, kept = X.notna(), result.notna()
    assert not (kept & ~answered).any(axis=None)
    pd.testing.assert_frame_equal(result, X.where(kept))
    share = 1 - kept.sum() / answered.sum()
    assert share.mean() == pytest.approx(0.2, abs=0.002)
    assert share.between(0.18, 0.22).all()


def test_deletions_depend_on_the_seed_and_on_nothing_else():
    X = common.read_xy()[0].head(500)
    first = runs.delete_answers(X, 0.2, 464)
    pd.testing.assert_frame_equal(first, runs.delete_answers(X, 0.2, 464))
    assert not first.equals(runs.delete_answers(X, 0.2, 465))


@pytest.mark.parametrize("strategy, classifier, seed", [
    ("S3", "LogReg", 465), ("S0", "HistGB", 464), ("S0", "kNN", 464)])
def test_runs_with_deletions_follow_the_shared_procedure(strategy, classifier, seed):
    """With nothing to delete, the result is the one of flourish.oof.oof_predict."""
    expected = oof_predict(strategy, runs.CLASSIFIERS[classifier], seed)
    result = runs.predict_after_deletion(Run(strategy, classifier, seed, 0))
    for column in ("fold", "y_true", "y_pred"):
        assert result[column].tolist() == expected[column].tolist()
    assert result["y_score"].tolist() == pytest.approx(expected["y_score"].tolist(), abs=1e-9)
