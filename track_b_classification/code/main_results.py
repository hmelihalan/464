"""Make Table 6, the Appendix table, Fig. 5 and Fig. 6 from the B2 results.

Run python -m track_b_classification.code.main_results after run_all. The best pair
has the highest mean CA over the five folds (decision D8). Strategies within TIE of
it count as equal, and the first of them (S0 to S3) is used. The top five are the
classifiers with the highest mean CA under that strategy.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from sklearn.metrics import roc_curve

from flourish.metrics import fold_metrics
from flourish.plotstyle import save_fig
from track_b_classification.code.run_all import PARTS, RESULTS, part_path, run_pair

REPORT = Path(__file__).resolve().parents[1] / "report"
METRICS = ["ca", "f1", "precision", "recall", "gps", "auc"]
HEADINGS = ["CA", "F1", "Precision", "Recall", "GPS", "AUC"]
TIE = 0.001  # contract tolerance; a smaller CA gap can change between computers
TEXT_WIDTH = 4.8  # inches, the text width of the LNCS page
LINES = {  # one fixed style per classifier
    "LogReg": ("#2a78d6", "-"), "LDA": ("#1baf7a", "--"), "MLP": ("#eda100", "-."),
    "HistGB": ("#008300", ":"), "AdaBoost": ("#4a3aa7", (0, (5, 1, 1, 1, 1, 1))),
}
NOTE = ("The positive class is "
        "`flourishing_all4 = 1`. GPS is the harmonic mean of precision, recall, specificity and negative predictive "
        "value (De Diego et al. 2022). This definition is a working assumption until the instructor confirms it.")


def summarize(folds):
    """Return mean and sample SD per strategy and algorithm, highest CA first."""
    table = folds.groupby(["strategy", "algorithm"])[METRICS].agg(["mean", "std"])
    table.columns = [f"{metric}_{stat}" for metric, stat in table.columns]
    return table.sort_values("ca_mean", ascending=False).reset_index()


def load_part(strategy, name, folds):
    """Return the per-child scores of one pair and check them against fold_metrics.csv."""
    if not part_path(strategy, name).is_file():
        PARTS.mkdir(parents=True, exist_ok=True)
        stored = RESULTS / "oof_top5.csv.gz"  # a new fit can differ on another computer
        saved = pd.read_csv(stored).query("strategy == @strategy and algorithm == @name") if stored.is_file() else []
        if len(saved):
            saved.drop(columns="algorithm").to_csv(part_path(strategy, name), index=False)
        else:
            run_pair(strategy, name)
    oof = pd.read_csv(part_path(strategy, name))
    again = pd.DataFrame([fold_metrics(p.y_true, p.y_pred, p.y_score) for _, p in oof.groupby("fold")])
    saved = folds.query("strategy == @strategy and algorithm == @name").sort_values("fold")[again.columns]
    gap = np.abs(again.to_numpy() - saved.to_numpy()).max()
    if len(oof) != 32934 or not oof.child_id.is_unique or gap > 1e-9:
        raise ValueError(f"{strategy} {name}: scores do not match fold_metrics.csv, largest gap {gap}")
    print(f"{strategy} {name}: {len(oof)} children, largest gap to fold_metrics.csv {gap:.1e}")
    return oof


def select(summary):
    """Return the classifier with the highest mean CA, its strategy and the strategies tied with it."""
    best, top_ca = summary.loc[0, ["algorithm", "ca_mean"]]
    tied = sorted(summary[summary.algorithm.eq(best) & summary.ca_mean.gt(top_ca - TIE)].strategy)
    return tied[0], best, tied


def cells(row):
    return [f"{row[f'{m}_mean']:.4f} ± {row[f'{m}_std']:.4f}" for m in METRICS]


def write_markdown(path, title, table, keys, notes, cells=cells):
    lines = [f"## {title}", "", "| " + " | ".join([k.capitalize() for k in keys] + HEADINGS) + " |",
             "| " + " | ".join(["---"] * len(keys) + ["---:"] * len(METRICS)) + " |"]
    lines += ["| " + " | ".join([*(row[k] for k in keys), *cells(row)]) + " |" for _, row in table.iterrows()]
    path.write_text("\n".join(lines + [""] + [line for note in notes for line in (note, "")]).rstrip() + "\n",
                    encoding="utf-8")


def short_cells(row):
    """Return the metrics with three decimals, with the standard deviation for CA only."""
    return [f"{row.ca_mean:.3f} ± {row.ca_std:.3f}", *(f"{row[f'{name}_mean']:.3f}" for name in METRICS[1:])]


def draw_table(table, strategy):
    fig = plt.figure(figsize=(TEXT_WIDTH, 2.9))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.set_title(f"Classification results under {strategy}, sorted by CA\n(mean over five folds, ± SD for CA)", loc="left", fontsize=8.5)
    drawn = ax.table([[row["algorithm"], *short_cells(row)] for _, row in table.iterrows()],
                     colLabels=["Classifier", *HEADINGS],
                     colWidths=[0.2, 0.2, *[0.12] * 5], bbox=[0, 0, 1, 1], cellLoc="center")
    drawn.auto_set_font_size(False)
    drawn.set_fontsize(7.5)
    for (r, c), cell in drawn.get_celld().items():
        cell.set_edgecolor("#e5e5e5")
        cell.visible_edges = "B"
        cell.get_text().set_fontweight("bold" if r == 0 else "normal")
        cell.PAD = 0.04
        if c == 0:
            cell.get_text().set_horizontalalignment("left")
    save_fig(fig, "b", "table06_results")
    plt.close(fig)


def draw_roc(parts, table, strategy):
    """Average the five fold curves at fixed false positive rates, so the curves match the mean AUC."""
    grid = np.linspace(0, 1, 1001)
    fig, (ax, zoom) = plt.subplots(2, 1, figsize=(TEXT_WIDTH, 7))
    auc = table.set_index("algorithm")
    for name, oof in parts.items():
        curves = []
        for _, part in oof.groupby("fold"):
            fpr, tpr, _ = roc_curve(part.y_true, part.y_score)
            curves.append(np.interp(grid, fpr, tpr))
        mean = np.r_[0, np.mean(curves, axis=0)]
        color, style = LINES[name]
        label = f"{name}: {auc.auc_mean[name]:.4f} ± {auc.auc_std[name]:.4f}"
        for axes in (ax, zoom):
            axes.plot(np.r_[0, grid], mean, color=color, linestyle=style, linewidth=1.5, label=label)
    ax.plot([0, 1], [0, 1], color="#999999", linewidth=0.8)
    ax.text(0.3, 0.32, "chance", color="#666666", fontsize=8, rotation=45, rotation_mode="anchor",
            transform_rotates_text=True)
    x, y = (0.15, 0.35), (0.68, 0.88)
    ax.add_patch(plt.Rectangle((x[0], y[0]), x[1] - x[0], y[1] - y[0], fill=False, edgecolor="#666666", linewidth=0.8))
    ax.set(xlim=(0, 1), ylim=(0, 1.005))
    zoom.set(xlim=x, ylim=y)
    ax.set_title("All false positive rates", loc="left", fontsize=9)
    zoom.set_title("Boxed area, enlarged", loc="left", fontsize=9)
    for axes in (ax, zoom):
        axes.set(xlabel="False positive rate", ylabel="True positive rate")
        axes.grid(True)
    ax.legend(title="AUC, mean ± SD over five folds", loc="lower right", fontsize=8, title_fontsize=8)
    fig.suptitle(f"ROC curves of the five classifiers with the highest CA under {strategy}", fontsize=9.5)
    fig.tight_layout()
    save_fig(fig, "b", "fig05_roc")
    plt.close(fig)


def draw_confusion(oof, name, strategy):
    counts = pd.crosstab(oof.y_true, oof.y_pred).to_numpy()
    shares = counts / counts.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(4.2, 3.6))
    ax.imshow(shares, cmap=LinearSegmentedColormap.from_list("blue", ["#ffffff", "#0072B2"]), vmin=0, vmax=1)
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{'TN FP FN TP'.split()[2*i+j]}\n{counts[i, j]:,}\n{shares[i, j]:.1%} of row", ha="center",
                    va="center", color="white" if shares[i, j] > 0.7 else "#222222")
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["0", "1"], yticklabels=["0", "1"],
           xlabel="Predicted flourishing_all4", ylabel="True flourishing_all4")
    ax.set_title(f"{name}, {strategy}: out-of-fold predictions (n = {counts.sum():,})", fontsize=9.5)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    save_fig(fig, "b", "fig06_confusion")
    plt.close(fig)
    return dict(zip("tn fp fn tp".split(), map(int, counts.ravel())))


def main():
    folds = pd.read_csv(RESULTS / "fold_metrics.csv")
    summary = summarize(folds)
    strategy, best, tied = select(summary)
    tied_ca = summary[summary.algorithm.eq(best) & summary.strategy.isin(tied)].ca_mean
    table = summary[summary.strategy.eq(strategy)]
    top = list(table.algorithm[:5])
    parts = {name: load_part(strategy, name, folds) for name in top}
    pd.concat(parts.values(), keys=parts, names=["algorithm"]).reset_index("algorithm").to_csv(
        RESULTS / "oof_top5.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    summary.to_csv(RESULTS / "metrics_summary.csv", index=False)
    write_markdown(REPORT / "table_06_results.md", f"Table 6. Classification results under {strategy}", table,
                   ["algorithm"], [
        "Values are means over the five contract folds (seed 464), with the standard deviation for CA. The appendix gives "
        "four decimals and all standard deviations. " + NOTE,
        f"{best} has the highest mean CA of the {summary.algorithm.nunique()} classifiers, so it is the best one (D8). "
        + (f"Its CA under {', '.join(tied[:-1])} and {tied[-1]} is practically equal: the values differ by at most "
           f"{tied_ca.max() - tied_ca.min():.4f}, less than the tolerance of {TIE} between computers. We use {strategy}, "
           "the first of them, as the main strategy. " if len(tied) > 1 else "")
        + f"The table and the ROC chart use {strategy} for all classifiers. The best pair was chosen and reported on "
        "the same folds, so its score is slightly optimistic."], short_cells)
    write_markdown(REPORT / "appendix_metrics.md", "Appendix. Results of all classifiers and strategies", summary,
                   ["algorithm", "strategy"], [
        "Values are the mean ± standard deviation over the five contract folds (seed 464). " + NOTE,
        "`fit_seconds` in `fold_metrics.csv` is not fully comparable between classifiers: part of the grid ran "
        "with two parallel workers and the rest with five."])
    draw_table(table, strategy)
    draw_roc(parts, table, strategy)
    confusion = draw_confusion(parts[best], best, strategy)
    selection = {"rule": f"highest mean CA over five folds (D8); strategies within {TIE} CA are tied, first one used",
                 "strategy": strategy, "tied_strategies": tied, "algorithm": best,
                 "top5": top, "confusion": confusion}
    (RESULTS / "selected_model.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(selection))


if __name__ == "__main__":
    main()
