"""Features, target and folds of the strict extract, as fixed by the contract."""

from __future__ import annotations

import hashlib

import pandas as pd

from build_strict_feature_manifest import DATA, EXPECTED_SHA256, TARGET
from flourish import CONTRACT
from special_code_policy import code_masks


_manifest = pd.read_csv(CONTRACT / "feature_manifest.csv", dtype="string", keep_default_na=False)
_features = _manifest[_manifest["proposed_action"].eq("include_candidate")]
_zero_means_not_applicable = set(
    _features.loc[_features["zero_code_rule"].eq("review_NA_not_applicable"), "column"]
)

FEATURES: list[str] = _features["column"].tolist()
COUNT_FEATURES: list[str] = _features.loc[
    _features["semantic_type"].eq("documented_count"), "column"
].tolist()


def load_xy() -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Return the features, the 0/1 target and child_id, in file order.

    Skip, nonresponse and "not applicable" codes are NaN in the features.
    """
    digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"Unexpected SHA-256 for {DATA.name}: {digest}")
    raw = pd.read_csv(DATA, usecols=["child_id", TARGET, *FEATURES], dtype="string", keep_default_na=False)
    columns = {}
    for name in FEATURES:
        structural, missing, blank = code_masks(raw[name])
        remove = structural | missing | blank
        if name in _zero_means_not_applicable:
            remove |= raw[name].eq("0")
        columns[name] = raw[name].mask(remove).astype(float)
    return pd.DataFrame(columns), raw[TARGET].astype(int), raw["child_id"].astype(int)


def load_folds() -> pd.Series:
    """Return the held-out fold (0-4) of every child, in child_id order."""
    folds = pd.read_csv(CONTRACT / "folds_seed464.csv")
    return folds.sort_values("child_id", ignore_index=True)["fold"]
