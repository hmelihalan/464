"""Reliability of the selected model in subgroups of children (B6, Table 7).

Run python -m track_b_classification.code.subgroup_reliability after main_results.
The metrics use the pooled out-of-fold predictions, because some groups are too
small for a result per fold. subgroup_intervals.csv adds the confusion counts,
specificity, the majority baseline and the 95% intervals to subgroup_metrics.csv.
"""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from flourish.data import load_xy
from flourish.metrics import fold_metrics
from flourish.plotstyle import save_fig
from track_b_classification.code.main_results import REPORT
from track_b_classification.code.run_all import RESULTS, part_path

GROUPS = {
    "SC_CSHCN": ("Special health care needs", {1: "Yes", 2: "No"}),
    "AutismInd_23": ("Autism", {1: "Never", 2: "Told before, not current", 3: "Current"}),
    "WCRIdomains_23": ("Risk domains", {0: "0", 1: "1", 2: "2", 3: "3"}),
}
SHOWN = ["ca", "precision", "recall", "specificity", "gps"]
HEADINGS = ["CA", "Precision", "Recall", "Specificity", "GPS"]
RESAMPLES = 10_000
SMALL = 100


def ratios(tn, fp, fn, tp):
    """Return the five shown metrics. A ratio with a zero denominator counts as 0, as in flourish.metrics."""
    tn, fp, fn, tp = (np.asarray(count, dtype=float) for count in (tn, fp, fn, tp))

    def ratio(top, bottom):
        return np.divide(top, bottom, out=np.zeros_like(top), where=bottom > 0)

    return {"ca": ratio(tp + tn, tn + fp + fn + tp), "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn),
            "specificity": ratio(tn, tn + fp), "gps": ratio(4 * tp * tn, 4 * tp * tn + (tp + tn) * (fp + fn))}


def describe(variable, group, part, rng):
    metrics = fold_metrics(part.y_true, part.y_pred, part.y_score)
    counts = np.array([metrics[name] for name in ("tn", "fp", "fn", "tp")])
    n = int(counts.sum())
    share = float(part.y_true.mean())
    values = {name: float(value) for name, value in ratios(*counts).items()}
    if any(abs(values[name] - metrics[name]) > 1e-12 for name in ("ca", "precision", "recall", "gps")):
        raise ValueError("Metrics differ from flourish.metrics")
    draws = ratios(*rng.multinomial(n, counts / n, size=RESAMPLES).T)
    row = {"variable": variable, "group": group, "n": n, "share_flourishing": share,
           "majority_ca": max(share, 1 - share), **dict(zip(("tn", "fp", "fn", "tp"), map(int, counts)))}
    for name in SHOWN:
        low, high = np.quantile(draws[name], [0.025, 0.975])
        row |= {name: values[name], f"{name}_low": low, f"{name}_high": high}
    return row | {"auc": metrics["auc"]}


def cell(row, name):
    return f"{row[name]:.3f} ({row[f'{name}_low']:.3f}-{row[f'{name}_high']:.3f})"


def table_rows(table):
    return [[f"{r.variable}: {r.group}" if r.group else r.variable, f"{r.n:,}" + (" *" if r.n < SMALL else ""),
             f"{r.share_flourishing:.1%}", f"{r.majority_ca:.3f}", *(cell(r, name) for name in SHOWN)]
            for _, r in table.iterrows()]


def write_report(table, title):
    head = ["Group", "n", "Flourishing", "Majority CA", *HEADINGS]
    lines = [f"## Table 7. {title}", "", "| " + " | ".join(head) + " |", "| --- |" + " ---: |" * (len(head) - 1)]
    lines += ["| " + " | ".join(row).replace(" *", " \\*") + " |" for row in table_rows(table)]
    lines += ["", "Values come from the pooled out-of-fold predictions, with 95% intervals from "
              f"{RESAMPLES:,} bootstrap samples of the children in the group (seed 464). The intervals take the fitted "
              "models as given and do not use the survey weights. The positive class is `flourishing_all4 = 1`. "
              "Majority CA is the accuracy of always predicting the more common class in the group. CA depends on how "
              "common flourishing is, so it should be read next to this value. GPS follows the working assumption in "
              f"Table 6. \\* marks a group with fewer than {SMALL} children. "
              "Risk domains are the medical, social and relational domains of the Whole Child Risk Index. "
              "The three group variables are also "
              "features of the model. The groups overlap between variables, and the differences are descriptive. A wide "
              "interval, as in the smallest groups, does not support a firm conclusion."]
    (REPORT / "table_07_subgroups.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def draw(table, title):
    fig, ax = plt.subplots(figsize=(14.5, 3.9))
    ax.axis("off")
    ax.set_title(title + " (95% interval)", loc="left", pad=12)
    drawn = ax.table(table_rows(table), colLabels=["Group", "n", "Flourishing", "Majority CA", *HEADINGS],
                     colWidths=[0.19, 0.06, 0.08, 0.08, *[0.118] * 5], loc="center", cellLoc="center")
    drawn.auto_set_font_size(False)
    drawn.set_fontsize(8)
    drawn.scale(1, 1.4)
    for (r, c), box in drawn.get_celld().items():
        box.set_edgecolor("#e5e5e5")
        box.visible_edges = "B"
        box.get_text().set_fontweight("bold" if r == 0 else "normal")
        if c == 0:
            box.get_text().set_horizontalalignment("left")
    ax.text(0, -0.04, f"* Fewer than {SMALL} children. Majority CA: always predicting the more common class.",
            transform=ax.transAxes, fontsize=8, color="#444444")
    save_fig(fig, "b", "table07_subgroups")
    plt.close(fig)


def main():
    selected = json.loads((RESULTS / "selected_model.json").read_text(encoding="utf-8"))
    strategy, name = selected["strategy"], selected["algorithm"]
    oof = pd.read_csv(part_path(strategy, name)) if part_path(strategy, name).is_file() else (
        pd.read_csv(RESULTS / "oof_top5.csv.gz").query("algorithm == @name"))
    X, _, child_id = load_xy()
    data = oof.merge(X[list(GROUPS)].assign(child_id=child_id), on="child_id", validate="one_to_one")
    rng = np.random.default_rng(464)
    rows = [describe("All children", "", data, rng)]
    for column, (label, levels) in GROUPS.items():
        parts = [(text, data[data[column].eq(code)]) for code, text in levels.items()]
        parts.append(("Missing", data[data[column].isna()]))
        if sum(len(part) for _, part in parts) != len(data):
            raise ValueError(f"{column} has a code without a label")
        rows += [describe(label, text, part, rng) for text, part in parts if len(part)]
    table = pd.DataFrame(rows)
    table[["variable", "group", "n", "ca", "precision", "recall", "gps"]].to_csv(
        RESULTS / "subgroup_metrics.csv", index=False)
    table.to_csv(RESULTS / "subgroup_intervals.csv", index=False)
    title = f"Reliability of {name} with {strategy} in subgroups"
    write_report(table, title)
    draw(table, title)


if __name__ == "__main__":
    main()
