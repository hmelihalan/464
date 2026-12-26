"""C5: are the same children misclassified under all four strategies? (E3)

Every strategy uses the contract folds and the logistic regression of decision
D9, so the predictions differ only in the preprocessing.
"""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from flourish import STRATEGIES
from flourish.data import load_xy
from flourish.oof import oof_predict
from flourish.plotstyle import save_fig
from track_c_clustering.code import REPORT, RESULTS

ERRORS = [f"err_{strategy}" for strategy in STRATEGIES]
FP, FN = "false_positive", "false_negative"
THRESHOLDS = (0.4, 0.5, 0.6)
ERROR_COLORS = {FP: "#D55E00", FN: "#0072B2"}


def predict(strategy):
    # One thread, as in track B: the solver stops at a tolerance, so more threads change about ten children.
    with threadpool_limits(limits=1):
        return oof_predict(strategy, LogisticRegression(C=0.05, max_iter=2000))


def expected_if_independent(rates):
    """Return the expected share of children with 0, 1, ... errors if errors were unrelated."""
    shares = np.array([1.0])
    for rate in rates:
        shares = np.convolve(shares, [1 - rate, rate])
    return shares


def threshold_check(predictions, special):
    """Return the accuracy per strategy and the always misclassified share per group for other thresholds.

    0.5 is the threshold of the study. A higher threshold finds more children who do not
    flourish and flags more children who do.
    """
    y = predictions["S0"]["y_true"].eq(1).to_numpy()
    rows = []
    for threshold in THRESHOLDS:
        wrong = {s: part["y_score"].ge(threshold).to_numpy() != y for s, part in predictions.items()}
        always = np.logical_and.reduce(list(wrong.values()))
        rows.append(dict(threshold=threshold) | {f"ca_{s}": 1 - w.mean() for s, w in wrong.items()}
                    | {"always_wrong": int(always.sum())}
                    | {f"{group}_{outcome}": always[inside & (y == value)].mean()
                       for group, inside in (("no_special_needs", ~special), ("special_needs", special))
                       for outcome, value in (("not_flourishing", False), ("flourishing", True))})
    return pd.DataFrame(rows)


def draw(counts):
    fig, ax = plt.subplots(figsize=(6.4, 3.6), layout="constrained")
    x, width = counts["strategies_wrong"], 0.38
    ax.bar(x - width / 2, counts[FP], width, color=ERROR_COLORS[FP], edgecolor="white",
           label="Observed, not flourishing but predicted flourishing")
    ax.bar(x - width / 2, counts[FN], width, bottom=counts[FP], color=ERROR_COLORS[FN], edgecolor="white",
           label="Observed, flourishing but predicted not")
    ax.bar(x + width / 2, counts["expected_if_independent"], width, color="#bbbbbb",
           label="Expected if the errors were unrelated")
    for row in counts.itertuples():
        ax.text(row.strategies_wrong - width / 2, row.children + 90, f"{row.children:,}", ha="center", fontsize=8)
        ax.text(row.strategies_wrong + width / 2, row.expected_if_independent + 90,
                f"{row.expected_if_independent:,.0f}", ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set(xlabel="Number of strategies that misclassify the child", ylabel="Children")
    ax.grid(axis="y")
    ax.legend(fontsize=8)
    save_fig(fig, "c", "fig11_shared_errors")
    plt.close(fig)


def draw_table(header, rows, name, widths, size=(8, 3)):
    """Draw a table as an image: first column left, the others right."""
    fig, ax = plt.subplots(figsize=size)
    ax.set(xlim=(0, 1), ylim=(len(rows) + 1, 0))
    ax.axis("off")
    edges = np.cumsum(widths) / sum(widths)
    for i, row in enumerate([header, *rows]):
        for j, cell in enumerate(row):
            ax.text(edges[j] if j else 0, i + 0.5, cell, va="center", ha="right" if j else "left", fontsize=8.5,
                    fontweight="normal" if i else "bold")
        ax.axhline(i + 1, color="#cccccc", linewidth=0.7)
    save_fig(fig, "c", name)
    plt.close(fig)


def markdown(header, rows):
    lines = [header, ["---"] + ["---:"] * (len(header) - 1), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines) + "\n"


def main():
    with ProcessPoolExecutor(max_workers=len(STRATEGIES)) as pool:
        predictions = dict(zip(STRATEGIES, pool.map(predict, STRATEGIES)))
    first = predictions["S0"]
    members = pd.DataFrame({"child_id": first["child_id"], "y_true": first["y_true"]})
    for strategy, part in predictions.items():
        members[f"err_{strategy}"] = part["y_pred"].ne(part["y_true"]).astype(int)
    members["always_wrong"] = members[ERRORS].all(axis=1).astype(int)
    kind = members["y_true"].map({0: FP, 1: FN})  # the error that a child of this class can have
    members["error_type"] = kind.where(members["always_wrong"].eq(1))
    members["e3_cluster"] = pd.NA  # C6 fills this column
    members.to_csv(RESULTS / "e3_membership.csv", index=False)

    wrong = members[ERRORS].sum(axis=1)
    # How far the predicted probability is from the 0.5 threshold, averaged over the strategies.
    distance = np.mean([(part["y_score"] - 0.5).abs() for part in predictions.values()], axis=0)
    rows = []
    expected = expected_if_independent(members[ERRORS].mean()) * len(members)
    for count in range(len(STRATEGIES) + 1):
        inside = wrong.eq(count)
        # With no error the split shows the true class, not an error type.
        rows.append(dict(strategies_wrong=count, children=int(inside.sum()), share=inside.mean(),
                         false_positive=int((inside & kind.eq(FP)).sum()) if count else 0,
                         false_negative=int((inside & kind.eq(FN)).sum()) if count else 0,
                         expected_if_independent=expected[count],
                         median_distance_to_threshold=np.median(distance[inside])))
    counts = pd.DataFrame(rows)
    counts.to_csv(RESULTS / "e3_error_counts.csv", index=False)
    pairs = pd.DataFrame([dict(first=a, second=b, both=int((members[f"err_{a}"] & members[f"err_{b}"]).sum()),
                               either=int((members[f"err_{a}"] | members[f"err_{b}"]).sum()))
                          for a, b in combinations(STRATEGIES, 2)])
    pairs["shared_share"] = pairs["both"] / pairs["either"]
    pairs.to_csv(RESULTS / "e3_error_pairs.csv", index=False)

    X, _, child_id = load_xy()
    if not child_id.equals(first["child_id"]):
        raise ValueError("The predictions are not in file order")
    thresholds = threshold_check(predictions, X["SC_CSHCN"].eq(1).to_numpy())
    if thresholds.set_index("threshold").loc[0.5, "always_wrong"] != members["always_wrong"].sum():
        raise ValueError("The threshold 0.5 does not give the errors of e3_membership.csv")
    thresholds.to_csv(RESULTS / "e3_thresholds.csv", index=False)

    header = ["Children misclassified", "Children", "Share", "False positive", "False negative", "FP rate", "FN rate"]
    negatives, positives = (members["y_true"].eq(value) for value in (0, 1))
    groups = {f"under {s}": members[f"err_{s}"].eq(1) for s in STRATEGIES}
    groups |= {"under at least one strategy": wrong.ge(1), "under all four strategies": wrong.eq(4)}
    table = [[name, f"{group.sum():,}", f"{group.mean():.1%}", f"{(group & negatives).sum():,}",
              f"{(group & positives).sum():,}", f"{group[negatives].mean():.1%}", f"{group[positives].mean():.1%}"]
             for name, group in groups.items()]
    (REPORT / "table_09_shared_errors.md").write_text(markdown(header, table), encoding="utf-8")
    draw_table(header, table, "table09_shared_errors", (2.4, 1, 0.8, 1.5, 1.6, 1, 1), size=(9.5, 2.4))
    draw(counts[counts["strategies_wrong"].ge(1)])
    print(markdown(header, table))
    print(counts.round(3).to_string(index=False))
    print(pairs.round(3).to_string(index=False))
    print(thresholds.round(4).T.to_string(header=False))


if __name__ == "__main__":
    main()
