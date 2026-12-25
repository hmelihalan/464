"""The figures that the report and the slides quote, read from results/.

    python -m track_a_data.code.numbers

The texts contain names such as {children} and never a typed result.
results/report_numbers.csv lists every name with its printed form, file and
field, so that a reader can look each figure up.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import lru_cache
from typing import NamedTuple

import pandas as pd

from track_a_data.code.common import RESULTS, write_table


class Source(NamedTuple):
    file: str
    field: str  # JSON: keys joined by dots. CSV: column=value filters, then the column.
    form: Callable[[object], str]


WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")


def whole(value) -> str:
    """Return a count: small ones as a word, large ones with a comma."""
    return WORDS[int(value)] if value < len(WORDS) else f"{value:,.0f}"


def percent(value) -> str:
    return f"{value:.1%}"


def size(value) -> str:
    """Return the size of a difference. The sentence says in which direction it goes."""
    return f"{abs(value):.4f}"


def three(value) -> str:
    return f"{value:.3f}"


def text(value) -> str:
    return str(value)


def minor_version(value) -> str:
    """Return 3.11 for 3.11.0. The tracks used different patch releases of Python."""
    return ".".join(value.split(".")[:2])


def _quality(field: str, form=whole) -> Source:
    return Source("data_quality.json", field, form)


def _effect(contrast: str, classifier: str, column: str, form=size) -> Source:
    return Source("strategy_effects_summary.csv", f"contrast={contrast} classifier={classifier} {column}", form)


def _stress_effect(contrast: str, classifier: str, column: str) -> Source:
    return Source("stress_effects_summary.csv", f"contrast={contrast} classifier={classifier} {column}", size)


def _stress_loss(strategy: str, classifier: str) -> Source:
    return Source("stress_mcar20.csv", f"strategy={strategy} classifier={classifier} mean_delta_auc", size)


def _gap(strategy: str) -> Source:
    return Source("classifier_gap.csv", f"strategy={strategy} mean_gap_auc", size)


SOURCES = {
    # The file and its origin
    "sha256_start": _quality("file.sha256", lambda value: value[:12]),
    "children": _quality("file.rows"),
    "columns": _quality("file.columns"),
    "features": _quality("file.features"),
    "excluded": _quality("file.other_columns"),
    "survey_records": _quality("published_sample_flow.raw_nsch_2023_records"),
    "aged_6_to_17": _quality("published_sample_flow.aged_6_to_17"),
    "without_valid_target": _quality("published_sample_flow.removed_without_valid_answers"),
    "candidates": _quality("published_selection.candidate_predictors"),
    "selection_children": _quality("published_selection.children_used"),
    "python": Source("run_info.json", "versions.python", minor_version),
    "scikit_learn": Source("run_info.json", "versions.scikit-learn", text),
    "pandas": Source("run_info.json", "versions.pandas", text),
    "numpy": Source("run_info.json", "versions.numpy", text),
    # Target
    "flourishing": _quality("target.flourishing"),
    "not_flourishing": _quality("target.not_flourishing"),
    "flourishing_share": _quality("target.flourishing_share", percent),
    "flourishing_share_weighted": _quality("target.flourishing_share_weighted", percent),
    "majority_accuracy": _quality("target.flourishing_share", three),
    "largest_fold": _quality("target.per_fold.0.children"),
    "smallest_fold": _quality("target.per_fold.4.children"),
    "flourishing_per_fold": _quality("target.per_fold.0.flourishing"),
    # Data quality
    "same_answers": _quality("duplicate_rows.same_answers_to_all_features"),
    "duplicate_columns": _quality("duplicate_columns"),
    "observed_codes": _quality("codes.distinct_column_value_pairs"),
    "na_cells": _quality("missing.cells"),
    "na_share": _quality("missing.share_of_cells", percent),
    "na_children": _quality("missing.share_of_children_with_any", percent),
    "na_median": _quality("missing.median_cells_per_child"),
    "complete_children": _quality("missing.children_without_any"),
    "not_applicable": _quality("missing.by_cause.not_applicable"),
    "legitimate_skip": _quality("missing.by_cause.legitimate_skip"),
    "nonresponse": _quality("missing.by_cause.nonresponse"),
    "not_nonresponse": _quality("missing.share_not_nonresponse", percent),
    "never_special_education": _quality("missing.never_received_special_education"),
    "highest_na_share": _quality("missing.highest_feature.na_share", percent),
    # Features
    "nominal": _quality("features.types.nominal"),
    "ordinal": _quality("features.types.ordinal"),
    "binary": _quality("features.types.binary"),
    "counts": _quality("features.types.count"),
    "mixed": _quality("features.types.mixed"),
    "zero_features": _quality("features.where_zero_means_not_applicable"),
    "structural_features": _quality("features.with_structural_na"),
    "other_features": _quality("features.without_structural_na"),
    "other_features_na_share": _quality("features.mean_na_share_without_structural_na", percent),
    "revealed_features": _quality("features.revealed_by_another_question"),
    "blocks": _quality("features.blocks"),
    "largest_block": _quality("features.largest_block"),
    # Leakage
    "removed_by_authors": _quality("leakage.target_variables_removed_by_the_authors"),
    "sparse_feature_na_share": Source("data_dictionary.csv", "column=ASDDrType_23 na_share", percent),
    "best_single_auc": _quality("leakage.best_single_feature.auc", three),
    "smallest_group": _quality("leakage.smallest_group_of_children"),
    "lowest_rate": _quality("leakage.lowest_target_rate_of_an_answer", percent),
    "highest_rate": _quality("leakage.highest_target_rate_of_an_answer", percent),
    # Strategies
    "fold_sd_low": Source("strategy_effects_context.json", "fold_sd_auc.LogReg", three),
    "fold_sd_high": Source("strategy_effects_context.json", "fold_sd_auc.kNN", three),
    "LogReg_S0_S1_auc": _effect("S0_to_S1", "LogReg", "mean_delta_auc"),
    "LogReg_S0_S1_ca": _effect("S0_to_S1", "LogReg", "mean_delta_ca"),
    "LogReg_S0_S1_ca_464": Source(
        "strategy_effects.csv", "contrast=S0_to_S1 classifier=LogReg seed=464 delta_ca", three),
    "LogReg_S0_S1_children": _effect("S0_to_S1", "LogReg", "mean_delta_children", lambda value: whole(abs(value))),
    "kNN_S0_S1_auc": _effect("S0_to_S1", "kNN", "mean_delta_auc"),
    "kNN_S0_S1_ca": _effect("S0_to_S1", "kNN", "mean_delta_ca"),
    "kNN_S0_S1_children": _effect("S0_to_S1", "kNN", "mean_delta_children", lambda value: whole(abs(value))),
    "smallest_steady_auc": _effect("S1_to_S3", "HistGB", "mean_delta_auc"),
    "na_contrasts": Source("strategy_effects_context.json", "na_contrasts", whole),
    "na_steady_contrasts": Source("strategy_effects_context.json", "na_contrasts_with_consistent_sign_auc", whole),
    "largest_na_auc": Source("strategy_effects_context.json", "largest_na_delta_auc", size),
    "largest_na_ca": Source("strategy_effects_context.json", "largest_na_delta_ca", size),
    "gap_S0": _gap("S0"),
    "gap_S1": _gap("S1"),
    "gap_S2": _gap("S2"),
    # After 20% of the answers were deleted
    "stress_loss_low": _stress_loss("S0", "LogReg"),
    "stress_loss_high": _stress_loss("S1", "kNN"),
    "stress_LogReg_S3_auc": _stress_effect("S1_to_S3", "LogReg", "mean_delta_auc"),
    "stress_HistGB_S3_auc": _stress_effect("S1_to_S3", "HistGB", "mean_delta_auc"),
    "stress_kNN_S3_ca": _stress_effect("S1_to_S3", "kNN", "mean_delta_ca"),
    "stress_kNN_S2_ca": _stress_effect("S1_to_S2", "kNN", "mean_delta_ca"),
}


@lru_cache(maxsize=None)
def _read(file: str):
    path = RESULTS / file
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    return pd.read_csv(path, keep_default_na=False)


def look_up(source: Source):
    """Return the raw value behind a number."""
    content = _read(source.file)
    if isinstance(content, dict):
        for key in source.field.split("."):
            content = content[int(key)] if isinstance(content, list) else content[key]
        return content
    *filters, column = source.field.split(" ")
    for name, _, value in (part.partition("=") for part in filters):
        content = content[content[name].astype(str).eq(value)]
    if len(content) != 1:
        raise LookupError(f"{source.file}: {source.field} matches {len(content)} rows")
    return content[column].iloc[0]


@lru_cache(maxsize=1)
def printed() -> dict[str, str]:
    """Return the printed form of every number."""
    return {name: source.form(look_up(source)) for name, source in SOURCES.items()}


def fill(template: str) -> str:
    """Replace every {name} in a text."""
    return template.format_map(printed())


def table() -> pd.DataFrame:
    return pd.DataFrame([
        {"name": name, "printed": printed()[name], "file": source.file, "field": source.field}
        for name, source in SOURCES.items()
    ])


def main() -> None:
    write_table(table(), "report_numbers.csv")


if __name__ == "__main__":
    main()
