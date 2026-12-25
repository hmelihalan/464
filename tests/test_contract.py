"""Checks for the frozen contract in contract/ and the shared code in flourish/.

The strict CSV is not tracked by Git, so tests that read it are skipped when
the file is absent. See README.md for its expected location.
"""

import csv
import json
import os
import shutil
import statistics
import subprocess
import sys
import time

import matplotlib
import numpy as np
import pandas as pd
import pytest
import scipy
import sklearn
from matplotlib.figure import Figure
from PIL import Image
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression, RidgeClassifier
from sklearn.utils.estimator_checks import check_estimator

import map_strict_values
from build_strict_feature_manifest import DATA
from flourish import CONTRACT, ROOT, build_contract, oof, plotstyle, run_info, validate
from flourish.data import COUNT_FEATURES, FEATURES, load_folds, load_xy
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from flourish.run_info import write_run_info
from flourish.strategies import STRATEGIES, RandomSampleImputer, encoded_feature_source, make_preprocessor


NEVER_FEATURES = {
    "flourishing_all4", "child_id", "FWC", "STRATUM", "FIPSST",
    "K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R",
}
needs_strict = pytest.mark.skipif(not DATA.exists(), reason=f"{DATA.name} is not available locally")


@pytest.fixture(scope="module")
def strict_xy():
    return load_xy()


@pytest.fixture
def small_features():
    """Codes 1-4 in every feature with about 20% missing cells; needs no data file."""
    rng = np.random.default_rng(0)
    codes = pd.DataFrame(rng.integers(1, 5, size=(400, len(FEATURES))).astype(float), columns=FEATURES)
    return codes.mask(rng.random(codes.shape) < 0.2)


def raw_column(name):
    with DATA.open(newline="", encoding="utf-8") as handle:
        return [int(row[name]) for row in csv.DictReader(handle)]


def test_feature_set_has_131_columns_and_11_counts():
    assert len(FEATURES) == len(set(FEATURES)) == 131
    assert len(COUNT_FEATURES) == 11
    assert set(COUNT_FEATURES) <= set(FEATURES)
    assert "qualnum4_23" not in COUNT_FEATURES  # code 4 means "4 or 5"


def test_target_identifier_design_and_target_items_are_not_features():
    assert not NEVER_FEATURES & set(FEATURES)


def test_every_column_has_an_english_label():
    manifest = pd.read_csv(CONTRACT / "feature_manifest.csv")
    labels = pd.read_csv(CONTRACT / "feature_labels.csv", keep_default_na=False)
    assert list(labels.columns) == ["column", "label_en"]
    assert labels["column"].tolist() == manifest["column"].tolist()
    assert len(labels) == 155
    assert labels["label_en"].str.strip().ne("").all()


def test_fold_file_covers_every_child_once():
    folds = pd.read_csv(CONTRACT / "folds_seed464.csv")
    assert list(folds.columns) == ["child_id", "fold"]
    assert folds["child_id"].tolist() == list(range(32_934))
    assert load_folds().tolist() == folds["fold"].tolist()


@needs_strict
def test_target_is_identical_to_the_raw_file(strict_xy):
    X, y, child_id = strict_xy
    assert y.tolist() == raw_column("flourishing_all4")
    assert child_id.tolist() == raw_column("child_id")
    assert y.dtype.kind == "i"
    assert list(X.columns) == FEATURES
    assert (X.dtypes == float).all()


@needs_strict
def test_missing_and_not_applicable_codes_become_nan(strict_xy):
    X = strict_xy[0]
    assert int(X.isna().sum().sum()) == 249_155
    assert not X.isin([95, 96, 99]).any().any()
    # 0 means "not applicable" in SpEdAge_23 but is a valid level in CSHCNtype_23.
    assert X["SpEdAge_23"].isna().sum() == 26_552 + 182  # codes 0 and 99
    assert X["CSHCNtype_23"].eq(0).sum() == 22_729


@needs_strict
def test_folds_are_stratified(strict_xy):
    counts = pd.crosstab(load_folds(), strict_xy[1])
    assert counts[0].tolist() == [2789, 2789, 2789, 2789, 2788]
    assert counts[1].tolist() == [3798] * 5


@needs_strict
def test_build_contract_reproduces_the_committed_tables(tmp_path, monkeypatch):
    map_strict_values.main(DATA, tmp_path / "mapping")
    monkeypatch.setattr(build_contract, "DESCRIPTIONS", tmp_path / "mapping/column_summary.csv")
    monkeypatch.setattr(build_contract, "CONTRACT", tmp_path / "contract")
    build_contract.main()
    for name in ("feature_manifest.csv", "folds_seed464.csv", "feature_labels.csv"):
        rebuilt = tmp_path / "contract" / name
        assert rebuilt.read_text(encoding="utf-8") == (CONTRACT / name).read_text(encoding="utf-8")
        # Git checks out this line ending, so a rebuild does not show up in git status.
        assert rebuilt.read_bytes().endswith(os.linesep.encode())


@needs_strict
@pytest.mark.parametrize("strategy, width", [("S0", 131), ("S1", 392), ("S2", 497), ("S3", 392)])
def test_every_fold_has_the_same_width_and_no_nan(strict_xy, strategy, width):
    X, folds = strict_xy[0], load_folds()
    for fold in range(5):
        encoded = make_preprocessor(strategy).fit(X[folds != fold]).transform(X)
        assert isinstance(encoded, np.ndarray)
        assert encoded.shape == (32_934, width)
        assert np.isfinite(encoded).all()


@pytest.mark.parametrize("strategy, expected", [
    ("S0", [-1.7321, 0.5774, 0.5774, 0.5774]),        # code 2, the most frequent one, as a number
    ("S1", [[1, 0], [0, 1], [0, 1], [0, 1]]),         # levels 1, 2
    ("S2", [[0, 1, 0], [0, 0, 1], [0, 0, 1], [1, 0, 0]]),  # levels MISSING, 1, 2
])
def test_missing_category_is_filled_as_the_strategy_says(strategy, expected):
    X = pd.DataFrame(1.0, index=range(4), columns=FEATURES)
    X["K8Q31"] = [1, 2, 2, np.nan]
    preprocessor = make_preprocessor(strategy).fit(X)
    source = np.array(encoded_feature_source(preprocessor))
    encoded = preprocessor.transform(X)[:, source == "K8Q31"].squeeze()
    assert encoded == pytest.approx(np.array(expected, dtype=float), abs=1e-4)


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_missing_count_is_filled_with_the_median_and_scaled(strategy):
    X = pd.DataFrame(1.0, index=range(4), columns=FEATURES)
    X["ACEct_23"] = [0, 2, 10, np.nan]  # median 2, so mean 3.5 and standard deviation 3.8406
    preprocessor = make_preprocessor(strategy).fit(X)
    source = np.array(encoded_feature_source(preprocessor))
    encoded = preprocessor.transform(X)[:, source == "ACEct_23"].squeeze()
    assert encoded == pytest.approx([-0.9113, -0.3906, 1.6925, -0.3906], abs=1e-4)


@pytest.mark.parametrize("strategy", ["S1", "S2", "S3"])
def test_code_not_seen_in_training_is_encoded_as_zeros(small_features, strategy):
    preprocessor = make_preprocessor(strategy).fit(small_features)
    source = np.array(encoded_feature_source(preprocessor))
    unseen = small_features.assign(K8Q31=7.0)
    assert not preprocessor.transform(unseen)[:, source == "K8Q31"].any()


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_encoded_feature_source_names_the_column_that_changed(small_features, strategy):
    preprocessor = make_preprocessor(strategy).fit(small_features)
    source = np.array(encoded_feature_source(preprocessor))
    before = preprocessor.transform(small_features)
    assert len(source) == before.shape[1]
    for name in (COUNT_FEATURES[-1], "K8Q31", FEATURES[-1]):
        after = preprocessor.transform(small_features.assign(**{name: 5 - small_features[name]}))
        assert set(source[(before != after).any(axis=0)]) == {name}


def test_random_sample_fill_follows_the_training_distribution():
    imputer = RandomSampleImputer(seed=464).fit([[1.0], [1.0], [1.0], [3.0], [np.nan]])
    filled = imputer.transform(np.full((4000, 1), np.nan))
    assert set(filled.ravel()) == {1.0, 3.0}
    assert (filled == 1.0).mean() == pytest.approx(0.75, abs=0.03)


def test_random_sample_fill_is_fixed_by_the_seed(small_features):
    def encode(seed):
        return make_preprocessor("S3", seed=seed).fit(small_features).transform(small_features)

    assert np.array_equal(encode(464), encode(464))
    assert not np.array_equal(encode(464), encode(465))
    fitted = make_preprocessor("S3").fit(small_features)
    assert np.array_equal(fitted.transform(small_features), fitted.transform(small_features))


def test_random_sample_imputer_follows_the_scikit_learn_api():
    check_estimator(RandomSampleImputer(), on_skip=None)


def test_unknown_strategy_is_rejected():
    with pytest.raises(ValueError, match="S4"):
        make_preprocessor("S4")


def labels_with_counts(tn, fp, fn, tp):
    counts = [tn, fp, fn, tp]
    return np.repeat([0, 0, 1, 1], counts), np.repeat([0, 1, 0, 1], counts)


def test_metrics_match_a_hand_checked_example():
    y_true, y_pred = labels_with_counts(tn=40, fp=20, fn=10, tp=30)
    result = fold_metrics(y_true, y_pred, y_score=y_pred)
    assert list(result) == ["tn", "fp", "fn", "tp", "ca", "f1", "precision", "recall", "gps", "auc"]
    assert result == pytest.approx({
        "tn": 40, "fp": 20, "fn": 10, "tp": 30, "ca": 0.7, "f1": 2 / 3,
        "precision": 0.6, "recall": 0.75, "gps": 48 / 69, "auc": 17 / 24,
    })


@pytest.mark.parametrize("tn, fp, fn, tp", [(40, 20, 10, 30), (9500, 4444, 2801, 16189), (1, 7, 3, 2)])
def test_gps_is_the_harmonic_mean_of_four_rates(tn, fp, fn, tp):
    y_true, y_pred = labels_with_counts(tn, fp, fn, tp)
    rates = [tp / (tp + fp), tp / (tp + fn), tn / (tn + fp), tn / (tn + fn)]
    assert fold_metrics(y_true, y_pred, y_pred)["gps"] == pytest.approx(statistics.harmonic_mean(rates))


@pytest.mark.parametrize("tn, fp, fn, tp", [(0, 5, 5, 0), (5, 0, 5, 0), (0, 5, 0, 5)])
def test_gps_is_zero_when_a_class_is_never_predicted_correctly(tn, fp, fn, tp):
    y_true, y_pred = labels_with_counts(tn, fp, fn, tp)
    assert fold_metrics(y_true, y_pred, y_pred)["gps"] == 0


class MatrixRecorder(ClassifierMixin, BaseEstimator):
    """Keep every training matrix. The list is on the class, so clones share it."""

    matrices = []

    def fit(self, X, y):
        self.matrices.append(X.copy())
        self.classes_ = np.array([0, 1])
        return self

    def predict(self, X):
        return np.zeros(len(X), dtype=int)

    def decision_function(self, X):
        return X[:, 0]


@pytest.fixture
def small_oof(monkeypatch, small_features):
    """Make oof_predict read the small data set; return its features, target and folds."""
    y = pd.Series(np.random.default_rng(1).integers(0, 2, len(small_features)))
    folds = pd.Series(np.arange(len(y)) % 5)
    monkeypatch.setattr(oof, "load_xy", lambda: (small_features, y, pd.Series(range(len(y)))))
    monkeypatch.setattr(oof, "load_folds", lambda: folds)
    return small_features, y, folds


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_held_out_rows_do_not_influence_the_preprocessing(small_oof, strategy):
    X, _, folds = small_oof

    def training_matrices():
        MatrixRecorder.matrices.clear()
        oof_predict(strategy, MatrixRecorder())
        return list(MatrixRecorder.matrices)

    before = training_matrices()
    X.loc[folds == 0] = 77.0  # an extreme count and an unseen code in every feature
    after = training_matrices()
    assert len(before) == len(after) == 5
    assert np.array_equal(before[0], after[0])
    assert not any(np.array_equal(before[fold], after[fold]) for fold in range(1, 5))


def test_oof_predict_returns_one_prediction_per_child(small_oof):
    _, y, folds = small_oof
    estimator = LogisticRegression(max_iter=500)
    result = oof_predict("S1", estimator)
    assert list(result.columns) == ["child_id", "fold", "y_true", "y_score", "y_pred"]
    assert result["child_id"].tolist() == list(range(400))
    assert result["fold"].tolist() == folds.tolist()
    assert result["y_true"].tolist() == y.tolist()
    assert ((result["y_score"] > 0.5) == (result["y_pred"] == 1)).all()  # probability of class 1
    assert not hasattr(estimator, "coef_")  # only clones are fitted


class SlowPredictor(MatrixRecorder):
    def fit(self, X, y):
        time.sleep(0.05)
        return super().fit(X, y)

    def predict(self, X):
        time.sleep(0.3)
        return super().predict(X)


def test_fit_seconds_measures_only_the_fit_of_the_classifier(small_oof):
    seconds = oof_predict("S0", SlowPredictor()).attrs["fit_seconds"]
    assert len(seconds) == 5
    assert all(0.04 < value < 0.3 for value in seconds)


def test_model_without_predict_proba_is_scored_by_decision_function(small_oof):
    result = oof_predict("S0", RidgeClassifier())
    assert result["y_score"].min() < 0 < result["y_score"].max()
    assert ((result["y_score"] > 0) == (result["y_pred"] == 1)).all()


def test_another_seed_makes_new_stratified_folds(small_oof):
    _, y, folds = small_oof
    result = oof_predict("S3", RidgeClassifier(), seed=465)
    assert result["fold"].tolist() != folds.tolist()
    sizes = pd.crosstab(result["fold"], result["y_true"])
    assert sizes.shape == (5, 2)
    assert (sizes.max() - sizes.min() <= 1).all()


@needs_strict
def test_run_info_records_what_produced_the_results(tmp_path):
    path = write_run_info(tmp_path / "results", seed=464)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout
    info = json.loads(path.read_text(encoding="utf-8"))
    assert path == tmp_path / "results" / "run_info.json"
    assert info["data_sha256"] == "36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab"
    assert info["contract_version"] == "1"
    assert info["commit"] == (head.strip() or None)
    assert info["seed"] == 464
    assert info["versions"]["numpy"] == np.__version__
    assert info["versions"]["pandas"] == pd.__version__
    assert info["versions"]["scikit-learn"] == sklearn.__version__
    assert info["versions"]["scipy"] == scipy.__version__


@needs_strict
def test_run_info_works_outside_a_git_checkout(tmp_path, monkeypatch):
    monkeypatch.setattr(run_info, "ROOT", tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert json.loads(write_run_info(tmp_path, seed=464).read_text(encoding="utf-8"))["commit"] is None


STRICT_SHA256 = "36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab"
A, B, C = "track_a_data", "track_b_classification", "track_c_clustering"


def write_complete_outputs(root):
    """Write small, consistent outputs of all three tracks next to a contract copy."""
    shutil.copytree(CONTRACT, root / "contract")
    manifest = pd.read_csv(CONTRACT / "feature_manifest.csv")
    folds = pd.read_csv(CONTRACT / "folds_seed464.csv")
    rng = np.random.default_rng(0)
    versions = {"python": "3.11.0", "numpy": "2.4.6", "pandas": "3.1.2", "scikit-learn": "1.9.1", "scipy": "1.17.1"}
    for track in (A, B, C):
        for folder in ("code", "results", "figures"):
            (root / track / folder).mkdir(parents=True)
        (root / track / "code/run_all.py").write_text("print('done')\n", encoding="utf-8")
        (root / track / "results/run_info.json").write_text(json.dumps({
            "data_sha256": STRICT_SHA256, "contract_version": "1", "commit": None, "seed": 464, "versions": versions,
        }), encoding="utf-8")
    for track, names in {
        A: "fig01 fig02a fig02b fig03 table01 table03 table04 table05",
        B: "fig04 fig05 fig06 fig07 table02 table06 table07",
        C: "fig08 fig09 fig10 fig11 fig12 table08 table09 table10",
    }.items():
        for name in names.split():
            (root / track / "figures" / f"{name}_example.png").touch()

    def save(rows, columns, path):
        pd.DataFrame(rows, columns=columns.split()).to_csv(root / path, index=False)

    save([(name, "x", "x", "x", "x", "x", 0.1, "x", 1) for name in manifest["column"]],
         "column label_en role semantic_type valid_codes special_codes na_share source source_page",
         f"{A}/results/data_dictionary.csv")
    not_features = manifest.loc[manifest["proposed_action"].ne("include_candidate"), "column"].tolist()
    absent_items = ["K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R"]
    save([(name, name in not_features, "x", "") for name in not_features + absent_items],
         "column in_file reason representative", f"{A}/results/exclusions.csv")
    save([(contrast, classifier, seed, delta, 0.0)
          for contrast, delta in {"S0_to_S1": 0.01, "S1_to_S2": 0.01, "S1_to_S3": 0.02}.items()
          for classifier in ("LogReg", "HistGB", "kNN") for seed in (464, 465, 466, 467, 468)],
         "contrast classifier seed delta_auc delta_ca", f"{A}/results/strategy_effects.csv")

    algorithms = ("LogReg LDA GaussianNB kNN DecisionTree RandomForest ExtraTrees Bagging "
                  "AdaBoost HistGB MLP SVM-RBF").split()
    save([(f"S{s}", algorithm, fold, 1, 1, 1, 1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.80 + 0.01 * s, 0.1)
          for s in range(4) for algorithm in algorithms for fold in range(5)],
         "strategy algorithm fold tn fp fn tp ca f1 precision recall gps auc fit_seconds",
         f"{B}/results/fold_metrics.csv")

    y_true = rng.integers(0, 2, len(folds))
    often_wrong = rng.random(len(folds)) < 0.2
    e3 = {"child_id": folds["child_id"], "y_true": y_true}
    predictions = []
    for strategy in ("S0", "S1", "S2", "S3"):
        wrong = (often_wrong ^ (rng.random(len(folds)) < 0.01)).astype(int)
        e3[f"err_{strategy}"] = wrong
        predictions.append(pd.DataFrame({
            "strategy": strategy, "child_id": folds["child_id"], "fold": folds["fold"],
            "y_true": y_true, "y_score": 0.5, "y_pred": y_true ^ wrong,
        }))
    pd.concat(predictions).to_csv(root / B / "results/oof_logreg.csv.gz", index=False)
    e3 = pd.DataFrame(e3)
    e3["always_wrong"] = e3.filter(like="err_").all(axis=1).astype(int)
    e3["error_type"] = ""
    e3["e3_cluster"] = ""
    e3.to_csv(root / C / "results/e3_membership.csv", index=False)
    save([(strategy, algorithm, k, "x", 0.1, 1.0, 100.0)
          for strategy in ("S0", "S1", "S2", "S3") for algorithm in ("kmeans", "ward", "gmm") for k in (2, 3, 4, 5, 6)],
         "strategy algorithm k sizes silhouette davies_bouldin calinski_harabasz",
         f"{C}/results/cluster_metrics.csv")
    labels = {f"{strategy}_{algorithm}_k{k}": 0 for strategy in ("S0", "S1", "S2", "S3")
              for algorithm in ("kmeans", "ward", "gmm") for k in (2, 3, 4)}
    pd.DataFrame({"child_id": folds["child_id"], **labels}).to_csv(root / C / "results/cluster_labels.csv.gz", index=False)


@pytest.fixture(scope="module")
def complete_outputs(tmp_path_factory):
    root = tmp_path_factory.mktemp("outputs") / "project"
    write_complete_outputs(root)
    return root


@pytest.fixture
def project(complete_outputs, tmp_path, capsys):
    """Return a private copy of the complete outputs and a function that validates it."""
    root = tmp_path / "project"
    shutil.copytree(complete_outputs, root)

    def run(*arguments):
        code = validate.main(list(arguments), root=root)
        return code, capsys.readouterr().out

    return root, run


def edit_table(path, change):
    change(pd.read_csv(path)).to_csv(path, index=False)


@pytest.mark.parametrize("track", ["a", "b", "c"])
def test_validate_accepts_complete_track_outputs(project, track):
    code, output = project[1]("--track", track)
    assert code == 0, output


@needs_strict
@pytest.mark.parametrize("line_ending", [b"\n", b"\r\n"])
def test_validate_all_accepts_consistent_outputs_with_any_line_ending(project, line_ending):
    root, run = project
    (root / "data/raw").mkdir(parents=True)
    shutil.copy(DATA, root / "data/raw")
    for path in (root / "contract").iterdir():
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", line_ending))
    for option in ("--contract", "--all"):
        code, output = run(option)
        assert code == 0, output


@pytest.mark.parametrize("track, path, rows", [
    ("a", f"{A}/results/data_dictionary.csv", 155),
    ("a", f"{A}/results/exclusions.csv", 29),
    ("a", f"{A}/results/strategy_effects.csv", 45),
    ("b", f"{B}/results/fold_metrics.csv", 240),
    ("b", f"{B}/results/oof_logreg.csv.gz", 131_736),
    ("c", f"{C}/results/cluster_metrics.csv", 60),
    ("c", f"{C}/results/cluster_labels.csv.gz", 32_934),
    ("c", f"{C}/results/e3_membership.csv", 32_934),
])
def test_validate_reports_bad_tables(project, track, path, rows):
    root, run = project
    original = (root / path).read_bytes()
    column = pd.read_csv(root / path, nrows=0).columns[-1]

    edit_table(root / path, lambda table: table.iloc[:-1])
    code, output = run("--track", track)
    assert code == 1 and f"{path}: expected {rows} rows, found {rows - 1}" in output

    (root / path).write_bytes(original)
    edit_table(root / path, lambda table: table.rename(columns={column: "typo"}))
    code, output = run("--track", track)
    assert code == 1 and path in output and column in output and "typo" in output

    (root / path).write_bytes(original)
    edit_table(root / path, lambda table: pd.concat([table.iloc[:-1], table.iloc[:1]]))
    code, output = run("--track", track)
    assert code == 1 and f"{path}: 1 expected row is missing" in output

    (root / path).unlink()
    code, output = run("--track", track)
    assert code == 1 and f"{path}: file is missing" in output


def test_validate_accepts_eleven_algorithms_without_svm(project):
    root, run = project
    path = root / B / "results/fold_metrics.csv"
    complete = pd.read_csv(path)
    svm = complete["algorithm"].eq("SVM-RBF")

    complete[~svm].to_csv(path, index=False)
    code, output = run("--track", "b")
    assert code == 0, output

    complete[~svm | complete["fold"].ne(4)].to_csv(path, index=False)
    code, output = run("--track", "b")
    assert code == 1 and "fold_metrics.csv: 4 expected rows are missing" in output

    complete[complete["algorithm"].ne("MLP")].to_csv(path, index=False)
    code, output = run("--track", "b")
    assert code == 1 and "fold_metrics.csv: 20 expected rows are missing" in output


@pytest.mark.parametrize("track, path, column, value, message", [
    ("a", f"{A}/results/data_dictionary.csv", "label_en", None, "label_en has 1 empty cell"),
    ("a", f"{A}/results/strategy_effects.csv", "delta_auc", None, "delta_auc has 1 empty cell"),
    ("a", f"{A}/results/strategy_effects.csv", "delta_ca", "0,01", "delta_ca has values that are not numbers"),
    ("b", f"{B}/results/fold_metrics.csv", "auc", "nan", "auc has values that are not numbers"),
    ("b", f"{B}/results/oof_logreg.csv.gz", "y_score", None, "y_score has 1 empty cell"),
    ("c", f"{C}/results/cluster_metrics.csv", "silhouette", "x", "silhouette has values that are not numbers"),
    ("c", f"{C}/results/cluster_labels.csv.gz", "S2_ward_k3", None, "S2_ward_k3 has 1 empty cell"),
    ("c", f"{C}/results/e3_membership.csv", "always_wrong", 2, "always_wrong has values other than 0 and 1"),
])
def test_validate_reports_cells_without_a_usable_value(project, track, path, column, value, message):
    root, run = project
    edit_table(root / path, lambda table: table.assign(
        **{column: table[column].astype(object).where(table.index > 0, value)}))
    code, output = run("--track", track)
    assert code == 1 and f"{path}: {message}" in output


def test_validate_does_not_take_the_text_na_for_an_empty_cell(project):
    root, run = project
    edit_table(root / A / "results/data_dictionary.csv", lambda table: table.assign(valid_codes="NA"))
    code, output = run("--track", "a")
    assert code == 0, output


def test_validate_reports_always_wrong_that_does_not_follow_from_the_errors(project):
    root, run = project
    edit_table(root / C / "results/e3_membership.csv", lambda table: table.assign(
        always_wrong=table["always_wrong"].mask(table.index == 0, 1 - table["always_wrong"])))
    code, output = run("--track", "c")
    assert code == 1 and "always_wrong differs from the four err_ columns for 1 child" in output


@pytest.mark.parametrize("text", ["", "[]", "{}", '{"versions": null}'])
def test_validate_reports_a_broken_run_info(project, text):
    root, run = project
    (root / B / "results/run_info.json").write_text(text, encoding="utf-8")
    code, output = run("--track", "b")
    assert code == 1 and "run_info.json: cannot be read" in output


@pytest.mark.parametrize("field, value", [
    ("data_sha256", "0" * 64), ("contract_version", "2"), ("scikit-learn", "1.8.0"),
])
def test_validate_reports_a_run_that_does_not_match_the_contract(project, field, value):
    root, run = project
    path = root / B / "results/run_info.json"
    info = json.loads(path.read_text(encoding="utf-8"))
    (info if field in info else info["versions"])[field] = value
    path.write_text(json.dumps(info), encoding="utf-8")
    code, output = run("--track", "b")
    assert code == 1 and field in output and value in output


def test_validate_lists_every_problem_when_nothing_exists(tmp_path, capsys):
    assert validate.main(["--all"], root=tmp_path) == 1
    output = capsys.readouterr().out
    for name in ("nsch_2023_ml_ready_strict.csv", "feature_manifest.csv", "folds_seed464.csv", "feature_labels.csv",
                 "data_dictionary.csv", "oof_logreg.csv.gz", "e3_membership.csv", "run_info.json", "fig02b", "table10"):
        assert name in output


def test_validate_reports_another_data_file(project):
    root, run = project
    (root / "data/raw").mkdir(parents=True)
    (root / "data/raw/nsch_2023_ml_ready_strict.csv").write_text("child_id\n0\n", encoding="utf-8")
    code, output = run("--contract")
    assert code == 1 and "nsch_2023_ml_ready_strict.csv: SHA-256" in output


@pytest.mark.parametrize("name, change", [
    ("folds_seed464.csv", lambda folds: folds.iloc[:1978]),  # size of the first extract
    ("folds_seed464.csv", lambda folds: folds.assign(fold=folds["fold"].sample(frac=1, random_state=0).to_numpy())),
    ("feature_manifest.csv", lambda manifest: manifest.assign(zero_code_rule="none")),
    ("feature_labels.csv", lambda labels: labels.assign(label_en="Same label")),
])
def test_validate_reports_a_changed_contract(project, name, change):
    root, run = project
    edit_table(root / "contract" / name, change)
    code, output = run("--track", "b")
    assert code == 1 and f"contract/{name}: SHA-256" in output


def disagree(count):
    def change(e3):
        e3.loc[:count - 1, "err_S2"] = 1 - e3.loc[:count - 1, "err_S2"]
        return e3
    return change


def test_validate_allows_33_different_predictions_but_not_34(project):
    root, run = project
    path = root / C / "results/e3_membership.csv"
    original = path.read_bytes()
    edit_table(path, disagree(33))
    assert "S2" not in run("--all")[1]
    path.write_bytes(original)
    edit_table(path, disagree(34))
    assert "S2: tracks b and c disagree on 34 children, at most 33 are allowed" in run("--all")[1]


@pytest.mark.parametrize("path, change, message", [
    (f"{A}/results/strategy_effects.csv",
     lambda table: table.assign(delta_auc=table["delta_auc"].mask(table.index == 0, 0.012)),
     "S0_to_S1 with LogReg"),
    (f"{C}/results/e3_membership.csv",
     lambda table: table.assign(always_wrong=table["always_wrong"].where(table.index > 3000, 0)),
     "wrong under all four strategies"),
    (f"{C}/results/e3_membership.csv",
     lambda table: table.assign(y_true=table["y_true"].mask(table.index == 5, 1 - table["y_true"])),
     "y_true"),
    (f"{B}/results/oof_logreg.csv.gz",
     lambda table: table.assign(fold=(table["fold"] + 1) % 5),
     "contract folds"),
])
def test_validate_all_compares_the_tracks(project, path, change, message):
    root, run = project
    assert message not in run("--all")[1]
    edit_table(root / path, change)
    code, output = run("--all")
    assert code == 1 and message in output


def test_validate_all_reports_missing_figures_and_personal_paths(project):
    root, run = project
    (root / A / "figures/fig02b_example.png").unlink()
    (root / C / "figures/table09_example.png").unlink()
    personal = "\\".join(["C:", "Users", "someone", "data.csv"])
    (root / B / "code/run_all.py").write_text(f"x = 1\npath = r'{personal}'\n", encoding="utf-8")
    code, output = run("--all")
    assert code == 1
    assert "no file starts with fig02b" in output and "no file starts with table09" in output
    assert "fig02a" not in output
    assert f"{B}/code/run_all.py:2" in output


def test_validate_lists_every_problem_on_a_console_with_few_characters(project):
    root = project[0]
    shutil.copytree(ROOT / "flourish", root / "flourish", ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("build_strict_feature_manifest.py", "special_code_policy.py"):
        shutil.copy(ROOT / name, root)
    edit_table(root / A / "results/strategy_effects.csv", lambda table: table.assign(
        contrast=table["contrast"].replace("S0_to_S1", "S0\u2192S1")))
    done = subprocess.run([sys.executable, "-m", "flourish.validate", "--track", "a"], cwd=root,
                          capture_output=True, env=os.environ | {"PYTHONIOENCODING": "cp1254"})
    assert done.returncode == 1
    assert b"S0\\u2192S1" in done.stdout
    assert done.stdout.decode("cp1254").splitlines()[-1].endswith("problem(s) found"), done.stderr


def test_save_fig_writes_a_300_dpi_png_for_the_track(tmp_path, monkeypatch):
    monkeypatch.setattr(plotstyle, "ROOT", tmp_path)
    figure = Figure(figsize=(2, 1))
    figure.subplots().plot([0, 1], color=plotstyle.STRATEGY_COLORS["S0"])
    path = plotstyle.save_fig(figure, "b", "fig05_roc")
    assert path == tmp_path / "track_b_classification/figures/fig05_roc.png"
    with Image.open(path) as image:
        assert image.format == "PNG"
        assert image.info["dpi"] == pytest.approx((300, 300), abs=0.1)


def test_plots_need_no_display_and_give_each_strategy_its_own_colour():
    assert matplotlib.get_backend().lower() == "agg"
    assert set(plotstyle.STRATEGY_COLORS) == {"S0", "S1", "S2", "S3"}
    assert len(set(plotstyle.STRATEGY_COLORS.values())) == 4
