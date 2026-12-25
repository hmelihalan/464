"""Check the contract and the outputs of the tracks.

    python -m flourish.validate --contract
    python -m flourish.validate --track a
    python -m flourish.validate --all

Every problem is listed, and the exit code is 1 if there is at least one.
The tables follow section 4.4 of docs/EKIP_CALISMA_PLANI.md and the checks
across tracks follow section 9.1. contract/DECISIONS.md lists the names that
the tables and figure files must use.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from itertools import product
from pathlib import Path
from typing import NamedTuple

import pandas as pd

from build_strict_feature_manifest import DATA, EXPECTED_SHA256
from flourish import CONTRACT_VERSION, ROOT, STRATEGIES, TRACK_DIRS


class Table(NamedTuple):
    rows: int
    columns: str
    key: dict = {}  # allowed values per key column; every combination occurs once
    binary: str = ""  # columns that hold only 0 and 1


CHILDREN = range(32_934)
FOLD_SIZES = {0: 6587, 1: 6587, 2: 6587, 3: 6587, 4: 6586}
TARGET_ITEMS = {"K6Q71_R", "K7Q84_R", "K7Q85_R", "K7Q82_R", "K7Q83_R"}
NEVER_FEATURES = TARGET_ITEMS | {"flourishing_all4", "child_id", "FWC", "STRATUM", "FIPSST"}
LIBRARY_VERSIONS = {"numpy": "2.4.6", "pandas": "3.1.2", "scikit-learn": "1.9.1", "scipy": "1.17.1"}
ALGORITHMS = (
    "LogReg", "LDA", "GaussianNB", "kNN", "DecisionTree", "RandomForest",
    "ExtraTrees", "Bagging", "AdaBoost", "HistGB", "MLP", "SVM-RBF",
)
CLUSTERERS = ("kmeans", "ward", "gmm")
CLUSTER_LABELS = " ".join(f"{s}_{name}_k{k}" for s, name, k in product(STRATEGIES, CLUSTERERS, (2, 3, 4)))

CONTRACT_TABLES = {
    "feature_manifest.csv": Table(
        155,
        "position column description_tr semantic_type proposed_action representative reason zero_code_rule "
        "observed_zero_rows observed_95_rows observed_96_rows observed_99_rows type_evidence type_source "
        "code_meaning_reference review_state",
    ),
    "folds_seed464.csv": Table(32_934, "child_id fold", {"child_id": CHILDREN}),
    "feature_labels.csv": Table(155, "column label_en"),
}
TRACK_TABLES = {
    "a": {
        "data_dictionary.csv": Table(
            155, "column label_en role semantic_type valid_codes special_codes na_share source source_page"),
        "exclusions.csv": Table(29, "column in_file reason representative"),
        "strategy_effects.csv": Table(
            45, "contrast classifier seed delta_auc delta_ca",
            {"contrast": ("S0-S1", "S1-S2", "S1-S3"), "classifier": ("LogReg", "HistGB", "kNN"),
             "seed": range(464, 469)}),
    },
    "b": {
        "fold_metrics.csv": Table(
            240, "strategy algorithm fold tn fp fn tp ca f1 precision recall gps auc fit_seconds",
            {"strategy": STRATEGIES, "algorithm": ALGORITHMS, "fold": range(5)}),
        "oof_logreg.csv.gz": Table(
            131_736, "strategy child_id fold y_true y_score y_pred",
            {"strategy": STRATEGIES, "child_id": CHILDREN}, "y_true y_pred"),
    },
    "c": {
        "cluster_metrics.csv": Table(
            60, "strategy algorithm k sizes silhouette davies_bouldin calinski_harabasz",
            {"strategy": STRATEGIES, "algorithm": CLUSTERERS, "k": range(2, 7)}),
        "cluster_labels.csv.gz": Table(32_934, f"child_id {CLUSTER_LABELS}", {"child_id": CHILDREN}),
        "e3_membership.csv": Table(
            32_934, "child_id y_true err_S0 err_S1 err_S2 err_S3 always_wrong error_type e3_cluster",
            {"child_id": CHILDREN}, "y_true err_S0 err_S1 err_S2 err_S3 always_wrong"),
    },
}
FIGURE_FILES = {
    "a": "fig01 fig02a fig02b fig03 table01 table03 table04 table05",
    "b": "fig04 fig05 fig06 fig07 table02 table06 table07",
    "c": "fig08 fig09 fig10 fig11 fig12 table08 table09 table10",
}
PERSONAL_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/(?:home|Users)/\w")


def read_table(root: Path, path: str, table: Table, errors: list[str]) -> pd.DataFrame | None:
    """Return the table at root/path, or None after adding its problems to errors."""
    try:
        frame = pd.read_csv(root / path)
    except FileNotFoundError:
        errors.append(f"{path}: file is missing")
        return None
    except (OSError, EOFError, ValueError) as error:
        errors.append(f"{path}: cannot be read: {error}")
        return None
    columns = table.columns.split()
    absent = [name for name in columns if name not in frame]
    unknown = [name for name in frame if name not in columns]
    if absent or unknown:
        errors.append(f"{path}: missing columns {absent}, unexpected columns {unknown}")
        return None

    problems = []
    if len(frame) != table.rows:
        problems.append(f"expected {table.rows} rows, found {len(frame)}")
    if table.key:
        expected = set(product(*table.key.values()))
        found = list(frame[list(table.key)].itertuples(index=False, name=None))
        absent = sorted(expected.difference(found))
        unknown = [row for row in found if row not in expected]
        if absent:
            problems.append(f"{len(absent)} expected {'row is' if len(absent) == 1 else 'rows are'} missing, "
                            f"for example {absent[0]}")
        if unknown:
            problems.append(f"{len(unknown)} rows have an unexpected {' / '.join(table.key)}, for example {unknown[0]}")
    for name in table.binary.split():
        if not frame[name].isin([0, 1]).all():
            problems.append(f"{name} has values other than 0 and 1")
    errors.extend(f"{path}: {problem}" for problem in problems)
    return None if problems else frame


def check_data_file(root: Path, errors: list[str]) -> None:
    path = DATA.relative_to(ROOT).as_posix()
    if not (root / path).is_file():
        errors.append(f"{path}: file is missing")
        return
    digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        errors.append(f"{path}: SHA-256 is {digest}, the contract says {EXPECTED_SHA256}")


def check_contract(root: Path, errors: list[str]) -> dict[str, pd.DataFrame]:
    """Check the tables in contract/ and return the usable ones.

    They are compared by content. A hash of the file would change with the
    line endings that Git writes on Windows.
    """
    tables = {name: read_table(root, f"contract/{name}", table, errors) for name, table in CONTRACT_TABLES.items()}
    manifest = tables["feature_manifest.csv"]
    folds = tables["folds_seed464.csv"]
    labels = tables["feature_labels.csv"]
    if manifest is not None:
        features = manifest[manifest["proposed_action"].eq("include_candidate")]
        counts = int(features["semantic_type"].eq("documented_count").sum())
        banned = sorted(NEVER_FEATURES & set(features["column"]))
        if len(features) != 131:
            errors.append(f"contract/feature_manifest.csv: expected 131 features, found {len(features)}")
        if counts != 11:
            errors.append(f"contract/feature_manifest.csv: expected 11 count features, found {counts}")
        if banned:
            errors.append(f"contract/feature_manifest.csv: not allowed as features: {banned}")
    if folds is not None:
        sizes = folds["fold"].value_counts().sort_index().to_dict()
        if sizes != FOLD_SIZES:
            errors.append(f"contract/folds_seed464.csv: fold sizes are {sizes}, expected {FOLD_SIZES}")
    if labels is not None:
        unlabelled = labels.loc[labels["label_en"].isna(), "column"].tolist()
        if unlabelled:
            errors.append(f"contract/feature_labels.csv: no label for {unlabelled}")
        if manifest is not None and labels["column"].tolist() != manifest["column"].tolist():
            errors.append("contract/feature_labels.csv: columns differ from feature_manifest.csv")
    return {name: table for name, table in tables.items() if table is not None}


def check_track(root: Path, track: str, manifest: pd.DataFrame | None, errors: list[str]) -> dict[str, pd.DataFrame]:
    """Check run_info.json and the tables of one track and return the usable tables."""
    folder = f"{TRACK_DIRS[track]}/results"
    try:
        info = json.loads((root / folder / "run_info.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"{folder}/run_info.json: file is missing")
    except ValueError as error:
        errors.append(f"{folder}/run_info.json: cannot be read: {error}")
    else:
        found = info | info.get("versions", {})
        expected = {"data_sha256": EXPECTED_SHA256, "contract_version": CONTRACT_VERSION} | LIBRARY_VERSIONS
        for field, value in expected.items():
            if found.get(field) != value:
                errors.append(f"{folder}/run_info.json: {field} is {found.get(field)}, the contract says {value}")

    expected_tables = dict(TRACK_TABLES[track])
    if track == "a" and manifest is not None:
        # The dictionary covers every column. The exclusions are the columns that
        # are not features, plus the target items that the file does not contain.
        not_features = manifest.loc[manifest["proposed_action"].ne("include_candidate"), "column"]
        for name, columns in {"data_dictionary.csv": manifest["column"],
                              "exclusions.csv": TARGET_ITEMS | set(not_features)}.items():
            expected_tables[name] = expected_tables[name]._replace(key={"column": columns})
    tables = {name: read_table(root, f"{folder}/{name}", table, errors) for name, table in expected_tables.items()}
    return {name: table for name, table in tables.items() if table is not None}


def compare_predictions(oof: pd.DataFrame, e3: pd.DataFrame, folds: pd.DataFrame, errors: list[str]) -> None:
    """Tracks b and c must use the same target and folds and make the same LogReg errors."""
    rows = oof.merge(e3, on="child_id", suffixes=("", "_e3")).merge(folds, on="child_id", suffixes=("", "_contract"))
    if rows["y_true"].ne(rows["y_true_e3"]).any():
        errors.append("y_true differs between oof_logreg.csv.gz and e3_membership.csv")
    if rows["fold"].ne(rows["fold_contract"]).any():
        errors.append("oof_logreg.csv.gz does not use the contract folds")
    rows["wrong"] = rows["y_pred"].ne(rows["y_true"])
    for strategy, part in rows.groupby("strategy"):
        different = int(part["wrong"].ne(part[f"err_{strategy}"].astype(bool)).sum())
        if different > 33:
            errors.append(f"{strategy}: tracks b and c disagree on {different} children, at most 33 are allowed")
    from_b = int(rows.groupby("child_id")["wrong"].all().sum())
    from_c = int(e3["always_wrong"].sum())
    if abs(from_b - from_c) > 0.01 * from_b:
        errors.append(f"children wrong under all four strategies: {from_b} in track b, {from_c} in track c")


def compare_auc(metrics: pd.DataFrame, effects: pd.DataFrame, errors: list[str]) -> None:
    """The seed 464 differences of track a must follow from the AUC values of track b."""
    auc = metrics.groupby(["strategy", "algorithm"])["auc"].mean()
    for row in effects[effects["seed"].eq(464)].itertuples():
        first, second = row.contrast.split("-")
        expected = auc[second, row.classifier] - auc[first, row.classifier]
        if not abs(row.delta_auc - expected) <= 0.001:  # also true for NaN
            errors.append(f"{row.contrast} with {row.classifier}: the AUC difference is {row.delta_auc:.4f} "
                          f"in track a and {expected:.4f} in track b")


def compare_tracks(root: Path, tables: dict[str, pd.DataFrame], errors: list[str]) -> None:
    """Run the remaining checks of section 9.1.

    The data hash, contract version and library versions are compared with the
    contract in check_track. The 131 features without the target are checked in
    check_contract; no output table shows which features a track really used.
    """
    for compare, names in [
        (compare_predictions, ("oof_logreg.csv.gz", "e3_membership.csv", "folds_seed464.csv")),
        (compare_auc, ("fold_metrics.csv", "strategy_effects.csv")),
    ]:
        if all(name in tables for name in names):
            compare(*(tables[name] for name in names), errors)
        else:
            errors.append(f"not compared because of the errors above: {' and '.join(names)}")
    for track, names in FIGURE_FILES.items():
        folder = f"{TRACK_DIRS[track]}/figures"
        present = [path.name for path in (root / folder).glob("*")]
        for name in names.split():
            if not any(re.match(rf"{name}[._]", file) for file in present):
                errors.append(f"{folder}: no file starts with {name}_")
    for folder in ("flourish", *TRACK_DIRS.values()):
        for path in sorted((root / folder).rglob("*")):
            if path.suffix not in {".py", ".ipynb"}:
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
                if PERSONAL_PATH.search(line):
                    errors.append(f"{path.relative_to(root).as_posix()}:{number}: path of a personal computer")


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m flourish.validate", description="Check the contract and the outputs of the tracks.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--contract", action="store_true", help="check the data file and contract/")
    mode.add_argument("--track", choices=TRACK_DIRS, help="check the outputs of one track")
    mode.add_argument("--all", action="store_true", help="check everything and compare the tracks")
    options = parser.parse_args(argv)

    errors: list[str] = []
    if not options.track:
        check_data_file(root, errors)
    tables = check_contract(root, errors)
    manifest = tables.get("feature_manifest.csv")
    for track in TRACK_DIRS if options.all else filter(None, [options.track]):
        tables |= check_track(root, track, manifest, errors)
    if options.all:
        compare_tracks(root, tables, errors)

    for error in errors:
        print(f"ERROR {error}")
    print(f"{len(errors)} problem(s) found" if errors else "OK")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
