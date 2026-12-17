"""R1. Target-association scan of every column, to find leakage candidates.

Each column is treated as a categorical variable whose levels are the raw
values (special codes stay as their own levels), so a "not asked" pattern
that predicts the target is also caught. Out-of-fold target encoding gives a
single-feature AUC that does not reward high-cardinality columns.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from sklearn.metrics import roc_auc_score

from common import (EXPLICIT_EXCLUSIONS, OUT, QUARANTINE, TARGET, TARGET_PROXIMAL, code_masks,
                    fold_vector, load_raw, team_feature_set)


def cramers_v(x: pd.Series, y: pd.Series) -> float:
    table = pd.crosstab(x, y)
    if table.shape[0] < 2 or table.shape[1] < 2:
        return 0.0
    chi2 = chi2_contingency(table, correction=False)[0]
    n = table.to_numpy().sum()
    phi2 = chi2 / n
    r, k = table.shape
    phi2c = max(0.0, phi2 - (k - 1) * (r - 1) / (n - 1))
    rc, kc = r - (r - 1) ** 2 / (n - 1), k - (k - 1) ** 2 / (n - 1)
    denom = min(kc - 1, rc - 1)
    return float(np.sqrt(phi2c / denom)) if denom > 0 else 0.0


def oof_auc(x: pd.Series, y: pd.Series, fold: np.ndarray, prior_weight: float = 10.0,
            per_fold: bool = False) -> float:
    """Out-of-fold target-encoding AUC.

    per_fold=True averages the AUC of each held-out fold. It is used inside a
    questionnaire form, where the folds are not stratified: pooling there lets
    the fold-to-fold shift of the training base rate push an uninformative
    column well below 0.5. Averaged per fold, such a column scores exactly 0.5.
    """
    score = np.empty(len(y))
    parts = []
    for k in np.unique(fold):
        train, test = fold != k, fold == k
        base = y[train].mean()
        stats = y[train].groupby(x[train]).agg(["sum", "count"])
        smooth = (stats["sum"] + prior_weight * base) / (stats["count"] + prior_weight)
        score[test] = x[test].map(smooth).fillna(base).to_numpy()
        if per_fold and y[test].nunique() == 2:
            parts.append(roc_auc_score(y[test], score[test]))
    return float(np.mean(parts)) if per_fold else float(roc_auc_score(y, score))


def main() -> None:
    raw = load_raw()
    features, y, decisions = team_feature_set(raw)
    fold = fold_vector(y)
    form = raw["FORMTYPE"]
    status = decisions.set_index("column")["status"]
    reason = decisions.set_index("column")["reason"]
    rows = []
    for name in raw.columns:
        if name in (TARGET, "child_id", "FWC"):
            continue
        x = raw[name].astype("string").str.strip()
        if x.nunique() > 60:  # continuous measurement: decile bins of valid values, codes stay as levels
            s_mask, m_mask, blank = code_masks(raw[name])
            coded = (s_mask | m_mask | blank).fillna(False).astype(bool)
            numeric = pd.to_numeric(x, errors="coerce")
            binned = pd.qcut(numeric[~coded], 10, duplicates="drop").astype("string")
            x = x.where(coded, binned.reindex(x.index))
        row = {"column": name, "status": status[name], "reason": reason[name],
               "levels": int(x.nunique()), "cramers_v": cramers_v(x, y),
               "oof_auc": oof_auc(x, y, fold)}
        for code, label in ((1, "T1"), (2, "T2"), (3, "T3")):
            part = form == code
            row[f"v_{label}"] = cramers_v(x[part], y[part])
            row[f"auc_{label}"] = oof_auc(x[part].reset_index(drop=True), y[part].reset_index(drop=True),
                                          fold[part.to_numpy()], per_fold=True)
        # Levels that fix the target: at least 20 children, at most 2% minority.
        table = pd.crosstab(x, y)
        total = table.sum(axis=1)
        rate = table.get(1, 0) / total
        pure = table[(total >= 20) & ((rate <= 0.02) | (rate >= 0.98))]
        row["pure_levels"] = "; ".join(f"{idx}:n={int(total[idx])},p1={rate[idx]:.2f}" for idx in pure.index)
        row["pure_rows"] = int(total[pure.index].sum())
        rows.append(row)
    result = pd.DataFrame(rows)
    result["max_form_auc"] = result[["auc_T1", "auc_T2", "auc_T3"]].max(axis=1)
    result = result.sort_values("max_form_auc", ascending=False)
    OUT.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUT / "01_leakage_scan.csv", index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 70)
    cols = ["column", "status", "levels", "cramers_v", "oof_auc", "auc_T1", "auc_T2", "auc_T3", "pure_rows"]
    print("== Top 45 by best within-form AUC (all raw columns)")
    print(result[cols].head(45).round(3).to_string(index=False))
    print("\n== Included features with target-fixing levels")
    print(result[(result.status == "included") & (result.pure_rows > 0)][["column", "pure_levels"]].to_string(index=False))
    print("\n== Reference: brief exclusions and draft exclusions")
    ref = result[result.column.isin(EXPLICIT_EXCLUSIONS | TARGET_PROXIMAL | QUARANTINE)]
    print(ref[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
