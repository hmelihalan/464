"""RQ2 for the classifiers: rank stability (Fig. 4), fold differences and child-level LogReg tests.

Run python -m track_b_classification.code.strategy_comparison after run_all.
Every difference is the second strategy minus the first.
"""
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy.stats import binomtest, kendalltau, spearmanr

from flourish import STRATEGIES
from flourish.plotstyle import save_fig
from track_b_classification.code.main_results import REPORT
from track_b_classification.code.run_all import RESULTS

PAIRS = list(combinations(STRATEGIES, 2))
RESAMPLES = 10_000


def rank_stability(folds):
    ca = folds.pivot_table(index="algorithm", columns="strategy", values="ca")
    auc = folds.pivot_table(index="algorithm", columns="strategy", values="auc")
    rows = []
    for a, b in PAIRS:
        rows.append({
            "strategy_a": a, "strategy_b": b,
            "spearman_ca": spearmanr(ca[a], ca[b]).statistic, "kendall_ca": kendalltau(ca[a], ca[b]).statistic,
            "spearman_auc": spearmanr(auc[a], auc[b]).statistic, "best_a": ca[a].idxmax(), "best_b": ca[b].idxmax(),
            "same_best": ca[a].idxmax() == ca[b].idxmax(),
            "top5_shared": len(set(ca[a].nlargest(5).index) & set(ca[b].nlargest(5).index))})
    return ca, pd.DataFrame(rows)


def fold_differences(folds):
    """Paired CA difference per classifier, strategy pair and fold. Descriptive only."""
    ca = folds.pivot(index=["algorithm", "fold"], columns="strategy", values="ca")
    wide = pd.concat({(a, b): (ca[b] - ca[a]).unstack("fold") for a, b in PAIRS}, names=["strategy_a", "strategy_b"])
    values = wide.to_numpy()
    wide.columns = [f"fold{fold}" for fold in wide.columns]
    return wide.assign(mean=values.mean(axis=1), min=values.min(axis=1), max=values.max(axis=1),
                       folds_above_zero=(values > 0).sum(axis=1)).reset_index()


def holm(p):
    """Return Holm-adjusted p-values."""
    p = np.asarray(p)
    order = np.argsort(p)
    adjusted = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1)).clip(max=1)
    result = np.empty(len(p))
    result[order] = adjusted
    return result


def logreg_tests(oof):
    """Compare the strategies on the same children with LogReg.

    A child changes the CA difference by -1, 0 or +1, so a bootstrap sample of
    children is one multinomial draw of the three counts.
    """
    right = oof.assign(right=oof.y_pred.eq(oof.y_true)).pivot(index="child_id", columns="strategy", values="right")
    rng = np.random.default_rng(464)
    n, rows = len(right), []
    for a, b in PAIRS:
        only_a, only_b = int((right[a] & ~right[b]).sum()), int((right[b] & ~right[a]).sum())
        draws = rng.multinomial(n, np.array([only_a, only_b, n - only_a - only_b]) / n, size=RESAMPLES)
        low, high = np.quantile((draws[:, 1] - draws[:, 0]) / n, [0.025, 0.975])
        rows.append({"strategy_a": a, "strategy_b": b, "n": n, "ca_a": right[a].mean(), "ca_b": right[b].mean(),
                     "delta_ca": (only_b - only_a) / n, "ci_low": low, "ci_high": high,
                     "right_only_a": only_a, "right_only_b": only_b,
                     "p_mcnemar": binomtest(only_b, only_a + only_b, 0.5).pvalue})
    table = pd.DataFrame(rows)
    return table.assign(p_holm=holm(table.p_mcnemar))


def draw_heatmap(ca):
    ca = ca.loc[ca.mean(axis=1).sort_values(ascending=False).index, list(STRATEGIES)]
    values = ca.to_numpy()
    fig, ax = plt.subplots(figsize=(5.2, 5.4))
    image = ax.imshow(values, cmap=LinearSegmentedColormap.from_list("blue", ["#f3f8fc", "#0072B2"]), aspect="auto")
    middle = (values.min() + values.max()) / 2
    for i, j in np.ndindex(values.shape):
        best = values[i, j] == values[:, j].max()
        dark = values[i, j] > middle + 0.25 * np.ptp(values)
        ax.text(j, i, f"{values[i, j]:.4f}" + (" *" if best else ""), ha="center", va="center",
                fontweight="bold" if best else "normal", color="white" if dark else "#222222")
    ax.set_xticks(range(4), STRATEGIES)
    ax.set_yticks(range(len(ca)), ca.index)
    ax.set_xticks(np.arange(0.5, 3), minor=True)
    ax.set_yticks(np.arange(0.5, len(ca) - 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="both", length=0)
    ax.spines[:].set_visible(False)
    ax.set_title("Mean CA over five folds (* highest CA in the strategy)", loc="left", fontsize=9.5)
    fig.colorbar(image, ax=ax, shrink=0.6, label="CA").outline.set_visible(False)
    save_fig(fig, "b", "fig04_ca_heatmap")
    plt.close(fig)


def p_text(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def write_report(ranks, tests):
    lines = ["## Effect of the preprocessing strategy on classification", "",
             "Rank correlation of the 12 classifiers by mean CA:", "",
             "| Strategies | Spearman | Kendall | Best classifier | Shared in top five |", "| --- | ---: | ---: | --- | ---: |"]
    lines += [f"| {r.strategy_a}, {r.strategy_b} | {r.spearman_ca:.3f} | {r.kendall_ca:.3f} | {r.best_a}, {r.best_b} "
              f"| {r.top5_shared} |" for r in ranks.itertuples()]
    lines += ["", "LogReg on the same children, second strategy minus first:", "",
              "| Strategies | CA difference | 95% interval | Right only under first / second | McNemar p (Holm) |",
              "| --- | ---: | --- | ---: | ---: |"]
    lines += [f"| {r.strategy_a} to {r.strategy_b} | {r.delta_ca:+.4f} | {r.ci_low:+.4f} to {r.ci_high:+.4f} "
              f"| {r.right_only_a} / {r.right_only_b} | {p_text(r.p_holm)} |" for r in tests.itertuples()]
    lines += ["", f"The intervals come from {RESAMPLES:,} paired bootstrap samples of children (seed 464). The p-values "
              "come from the exact McNemar test with Holm correction for six comparisons. Both cover LogReg only and take "
              "the fitted models, the folds and the S3 fill values as given. They do not use the survey weights. "
              "Differences between folds are in `results/fold_differences.csv` and are descriptive, because five folds "
              "with shared training data do not support a significance claim.", "",
              "The CA difference from S0 to S1 is +0.0068 here because this table uses the contract folds of seed 464. "
              "Section 5.1 reports +0.0052 for LogReg, the mean over five fold seeds (464 to 468). Seed 464 gives the "
              "largest of the five differences. Both values are correct and point in the same direction.", "",
              "From S1 to S2 the sign depends on the folds: the difference is -0.0002 here and +0.0010 in the mean over the "
              "five seeds. The bootstrap interval describes one set of folds. Three of the five seeds give a difference "
              "outside it, so it is too narrow for the variation between fold splits."]
    (REPORT / "strategy_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    folds = pd.read_csv(RESULTS / "fold_metrics.csv")
    ca, ranks = rank_stability(folds)
    tests = logreg_tests(pd.read_csv(RESULTS / "oof_logreg.csv.gz"))
    ranks.to_csv(RESULTS / "rank_stability.csv", index=False)
    fold_differences(folds).to_csv(RESULTS / "fold_differences.csv", index=False)
    tests.to_csv(RESULTS / "strategy_tests_logreg.csv", index=False)
    draw_heatmap(ca)
    write_report(ranks, tests)


if __name__ == "__main__":
    main()
