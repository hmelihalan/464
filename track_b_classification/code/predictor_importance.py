"""Permutation importance of the raw features and feature blocks for LogReg (B5, Fig. 7).

Run python -m track_b_classification.code.predictor_importance after run_all.
In every fold LogReg is fitted on the training folds. The importance is the drop in
held-out AUC when the values of one raw feature, or of all features of one block
together, are shuffled between children. LogReg adds one term per raw feature, so
shuffling that term equals shuffling the raw column and predicting again. In S3 the
filled values move with the column.

feature_blocks.csv comes from research/v2/out/05_feature_blocks.csv on
feature/preprocess-research-goktug (64dbdaf). The five old names are replaced as in
contract/DECISIONS.md section 7, the block of ASDDrType_23 is left out because it is
not a feature, and the block names were added here. answer_labels.csv has the answer
texts of the features in results/answer_rates.csv, from the public NSCH 2023 variable
lists and codebook.
"""
import re
import textwrap
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits

from flourish import CONTRACT, STRATEGIES
from flourish.data import FEATURES, load_folds, load_xy
from flourish.plotstyle import STRATEGY_COLORS, save_fig
from flourish.strategies import encoded_feature_source, make_preprocessor
from track_b_classification.code.classifiers import build_classifiers
from track_b_classification.code.main_results import REPORT, TEXT_WIDTH
from track_b_classification.code.run_all import RESULTS

REPEATS = 10
MAIN = "S1"
PLOT_LABELS = {  # shorter wording for Fig. 7; predictor_importance.md has the survey's own labels
    "SCREENTIME": "Time with TV, cellphone or computer", "MEMORYCOND": "Difficulty concentrating or remembering",
    "ShareIdeas_23": "Shares ideas with parents, 3 levels", "K8Q21": "Shares ideas with parents, 4 levels",
    "RiskCombo_23": "Combination of health risk domains", "MotherHSt_23": "Mother's physical and mental health",
}
FOLDS = [f"fold{fold}" for fold in range(5)]


def load_blocks():
    blocks = pd.read_csv(Path(__file__).with_name("feature_blocks.csv"))
    if sorted(blocks["column"]) != sorted(FEATURES):
        raise ValueError("feature_blocks.csv must hold each of the 131 features once")
    return blocks


def auc(y, score):
    positive = y.sum()
    return (rankdata(score)[y].sum() - positive * (positive + 1) / 2) / (positive * (len(y) - positive))


def run_fold(strategy, fold):
    """Return the AUC drops of the features and blocks in one held-out fold."""
    with threadpool_limits(limits=1):
        X, y, _ = load_xy()
        test = load_folds().eq(fold).to_numpy()
        preprocessor = make_preprocessor(strategy)
        model = build_classifiers()["LogReg"].fit(preprocessor.fit_transform(X[~test]), y[~test])
        encoded = preprocessor.transform(X[test])
        source = np.array(encoded_feature_source(preprocessor))
        terms = np.column_stack([encoded[:, source == name] @ model.coef_[0][source == name] for name in FEATURES])
        truth = y[test].to_numpy().astype(bool)
        total = terms.sum(axis=1)
        base = auc(truth, total)
        blocks = load_blocks()
        groups = [("feature", name, [i]) for i, name in enumerate(FEATURES)]
        groups += [("block", name, [FEATURES.index(c) for c in part["column"]])
                   for name, part in blocks.groupby("block_name", sort=False)]
        rng = np.random.default_rng(464 + fold)
        shuffles = [rng.permutation(len(truth)) for _ in range(REPEATS)]
        rows = []
        for level, name, columns in groups:
            part = terms[:, columns].sum(axis=1)
            drops = [base - auc(truth, total - part + part[order]) for order in shuffles]
            rows.append((strategy, level, name, fold, np.mean(drops)))
        return rows, (strategy, fold, base)


def summarize(rows):
    table = pd.DataFrame(rows, columns=["strategy", "level", "name", "fold", "drop"]).pivot(
        index=["strategy", "level", "name"], columns="fold", values="drop")
    table.columns = FOLDS
    table = table.assign(importance_mean=table[FOLDS].mean(axis=1), importance_std=table[FOLDS].std(axis=1)).reset_index()
    table["rank"] = table.groupby(["strategy", "level"])["importance_mean"].rank(ascending=False).astype(int)
    labels = pd.read_csv(CONTRACT / "feature_labels.csv").set_index("column")["label_en"].str.strip()
    blocks = load_blocks()
    table["label"] = table["name"].map(labels).fillna(table["name"])
    table["block"] = table["name"].map(blocks.set_index("column")["block_name"]).fillna(table["name"])
    table["n_features"] = np.where(table.level.eq("block"), table["name"].map(blocks.block_name.value_counts()), 1).astype(int)
    order = ["strategy", "level", "rank", "name", "label", "block", "n_features", "importance_mean", "importance_std", *FOLDS]
    return table[order].sort_values(["strategy", "level", "rank"], ascending=[True, False, True])


def top_rows(table, strategy, level, size=10):
    return table[table.strategy.eq(strategy) & table.level.eq(level) & table["rank"].le(size)]


def answer_rates(table):
    """Return the share of flourishing children per answer, for each feature that is in the top 10 of S1 or first in S0."""
    X, y, _ = load_xy()
    answers = pd.read_csv(Path(__file__).with_name("answer_labels.csv")).set_index(["name", "code"])["answer"]
    main, first = top_rows(table, MAIN, "feature"), top_rows(table, "S0", "feature", 1)
    rows = []
    for name in dict.fromkeys([*main["name"], *first["name"]]):
        groups = y.groupby(X[name]).agg(["size", "mean"])  # missing answers are left out
        rows += [{"name": name, "code": int(code), "answer": answers[name, code], "n": int(r["size"]),
                  "share_flourishing": r["mean"]} for code, r in groups.iterrows()]
    return pd.DataFrame(rows)


def overlaps(table):
    """Return the shared top 10 features and top 5 blocks per strategy pair."""
    rows = []
    for a, b in combinations(STRATEGIES, 2):
        row = {"strategy_a": a, "strategy_b": b}
        for level, size in (("feature", 10), ("block", 5)):
            top = [set(top_rows(table, s, level, size)["name"]) for s in (a, b)]
            row[f"shared_top{size}_{level}s"] = len(top[0] & top[1])
        rows.append(row)
    return pd.DataFrame(rows)


def short_label(name, label):
    label = PLOT_LABELS.get(name) or re.sub(r"^Indicator [\w.]+: |, age \S+ years$| - 4 components, age.*$", "", label)
    return textwrap.shorten(label, 42, placeholder=" ...")


def draw(table):
    fig, axes = plt.subplots(2, 1, figsize=(TEXT_WIDTH, 6.6), height_ratios=[1.4, 1])
    for ax, level, title in ((axes[0], "feature", "Ten features with the largest drop"),
                             (axes[1], "block", "Ten blocks with the largest drop (number of features)")):
        top = top_rows(table, MAIN, level).iloc[::-1]
        if level == "feature":
            names = [f"{short_label(r.name_, r.label)}\n({r.name_})"
                     for r in top.rename(columns={"name": "name_"}).itertuples()]
        else:
            names = [f"{n} ({k})" for n, k in zip(top["name"], top.n_features)]
        ax.barh(names, top.importance_mean, xerr=top.importance_std, height=0.62, color=STRATEGY_COLORS[MAIN],
                error_kw={"elinewidth": 1, "ecolor": "#444444", "capsize": 2})
        ax.set_title(title, loc="right", fontsize=8.5)
        ax.set_xlabel("Drop in held-out AUC after shuffling")
        ax.set_xlim(left=0)
        ax.grid(axis="x")
        ax.tick_params(axis="y", length=0, labelsize=7.5)
    fig.suptitle(f"Permutation importance for LogReg with {MAIN} (mean ± SD over five folds)", fontsize=9)
    fig.tight_layout()
    save_fig(fig, "b", "fig07_predictor_importance")
    plt.close(fig)


def write_report(table, shared, rates):
    lines = [f"## Predictor importance for LogReg with {MAIN}", ""]
    for level, title in (("feature", "Feature"), ("block", "Block (features)")):
        lines += [f"| Rank | {title} | " + ("Block | " if level == "feature" else "") + "AUC drop |",
                  "| ---: | --- | " + ("--- | " if level == "feature" else "") + "---: |"]
        for r in top_rows(table, MAIN, level).itertuples():
            what = f"{r.label} (`{r.name}`) | {r.block}" if level == "feature" else f"{r.name} ({r.n_features})"
            lines.append(f"| {r.rank} | {what} | {r.importance_mean:.4f} ± {r.importance_std:.4f} |")
        lines.append("")
    labels = table.drop_duplicates("name").set_index("name").label
    lines += ["| Feature | Highest share of flourishing children | Lowest share |", "| --- | --- | --- |"]
    for name, part in rates.groupby("name", sort=False):
        ends = [part.loc[part.share_flourishing.idxmax()], part.loc[part.share_flourishing.idxmin()]]
        lines.append(f"| {labels[name]} (`{name}`) | "
                     + " | ".join(f"{r.answer}: {r.share_flourishing:.1%} (n = {r.n:,})" for r in ends) + " |")
    lines += ["", "The shares are counted in all 32,934 children without a model and leave out missing answers. "
              "`results/answer_rates.csv` has every answer. The last row is the feature that ranks first under S0.", ""]
    top = [set(top_rows(table, s, "feature")["name"]) for s in STRATEGIES]
    common = sorted(set.intersection(*top))
    lines += ["| Strategies | Shared in top 10 features | Shared in top 5 blocks |", "| --- | ---: | ---: |"]
    lines += [f"| {r.strategy_a}, {r.strategy_b} | {r.shared_top10_features} | {r.shared_top5_blocks} |"
              for r in shared.itertuples()]
    lines += ["", f"{len(common)} features are in the top 10 of all four strategies: "
              + ", ".join(f"`{name}`" for name in common) + ".", "",
              f"The importance is the mean drop in held-out AUC over {REPEATS} shuffles, given as mean ± standard "
              "deviation over the five folds. Columns that carry nearly the same information share importance: when one is "
              "shuffled, the model still reads the others. A low value for a single feature therefore does not mean that "
              "its topic is unimportant. The block values shuffle all features of a block together. Blocks differ in size, "
              "and their values do not add up. The importance describes what this model uses for prediction. It does not "
              "show that a feature causes flourishing."]
    (REPORT / "predictor_importance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    with ProcessPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(run_fold, *zip(*product(STRATEGIES, range(5)))))
    saved = pd.read_csv(RESULTS / "fold_metrics.csv").query("algorithm == 'LogReg'").set_index(["strategy", "fold"]).auc
    gap = max(abs(saved[strategy, fold] - base) for _, (strategy, fold, base) in results)
    if gap > 1e-4:
        raise ValueError(f"LogReg AUC differs from fold_metrics.csv by {gap}")
    print(f"LogReg AUC before shuffling: largest gap to fold_metrics.csv {gap:.1e}")
    table = summarize([row for rows, _ in results for row in rows])
    shared = overlaps(table)
    table.to_csv(RESULTS / "predictor_importance.csv", index=False)
    shared.to_csv(RESULTS / "importance_overlap.csv", index=False)
    rates = answer_rates(table)
    rates.to_csv(RESULTS / "answer_rates.csv", index=False)
    draw(table)
    write_report(table, shared, rates)


if __name__ == "__main__":
    main()
