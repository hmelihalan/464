"""C6: clusters and profiles of the children misclassified under all four strategies (E3).

The error clusters use the S2 representation of C1, fitted on all children.
Errors are compared with children whom all four strategies classify correctly:
those of the same true class, and those of the class that the model predicted.
"""
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score,
                             silhouette_score)

from flourish import CONTRACT, STRATEGIES
from flourish.data import load_xy
from flourish.plotstyle import save_fig
from track_c_clustering.code import PAGE, REPORT, RESULTS
from track_c_clustering.code.cluster_grid import ALGORITHMS, KS, choose_k, cluster
from track_c_clustering.code.cluster_profiles import (ERROR_STATEMENTS, MISSING, answer_meanings,
                                                      distinguishing, draw_table, feature_blocks, strengths)
from track_c_clustering.code.representation import represent
from track_c_clustering.code.shared_errors import ERRORS, FN, FP, markdown

SPACE = "S2"
# Names were written after reading the profiles. Clusters are numbered by size.
E3_NAMES = ["Few health needs", "Special health care needs"]
GROUP_STYLE = {"error": ("#D55E00", "D", 28), "same": ("#0072B2", "o", 34), "predicted": ("#999999", "s", 60)}


def cluster_errors(X, wrong):
    """Cluster the errors in the space of every strategy. SPACE is used, the others test its stability."""
    rows, labels = [], {}
    for strategy in STRATEGIES:
        scores = represent(X, strategy)[0][wrong]
        for algorithm in ALGORITHMS if strategy == SPACE else ("kmeans",):
            for k in KS:
                found, _ = cluster(scores, algorithm, k)
                labels[strategy, algorithm, k] = found
                rows.append(dict(strategy=strategy, algorithm=algorithm, k=k,
                                 sizes="/".join(map(str, np.bincount(found))), silhouette=silhouette_score(scores, found),
                                 davies_bouldin=davies_bouldin_score(scores, found),
                                 calinski_harabasz=calinski_harabasz_score(scores, found)))
    return pd.DataFrame(rows), labels


def shares(X, y, inside):
    return {short: 100 * X.loc[inside, feature].isin(codes).mean() for _, short, feature, codes in ERROR_STATEMENTS}


def adjusted_gaps(X, special, error, correct):
    """Compare errors with correct children of the same class, before and after both get the same special needs share.

    The correct children are weighted so that their share of special needs equals that of the errors.
    """
    share = special[error].mean()
    rows = []
    for _, short, feature, codes in ERROR_STATEMENTS[1:]:
        answer = 100 * X[feature].isin(codes).to_numpy()
        adjusted = share * answer[correct & special].mean() + (1 - share) * answer[correct & ~special].mean()
        rows.append(dict(statement=short, error=answer[error].mean(), correct=answer[correct].mean(),
                         correct_adjusted=adjusted, gap=answer[correct].mean() - answer[error].mean(),
                         gap_adjusted=adjusted - answer[error].mean()))
    return pd.DataFrame(rows).assign(special_needs_error=100 * share, special_needs_correct=100 * special[correct].mean())


def draw(profile):
    panels = [("Predicted flourishing, but not flourishing", "fp", "tn", "tp",
               ("False positives", "Same class, correct (not flourishing)", "Predicted class, correct (flourishing)")),
              ("Predicted not flourishing, but flourishing", "fn", "tp", "tn",
               ("False negatives", "Same class, correct (flourishing)", "Predicted class, correct (not flourishing)"))]
    table = profile.set_index("group")
    shorts = [short for _, short, _, _ in ERROR_STATEMENTS]
    fig, axes = plt.subplots(2, 1, figsize=(PAGE, 6.2), layout="constrained")
    for ax, (title, *groups, names) in zip(axes, panels):
        for row, short in enumerate(shorts):
            values = table.loc[groups, short]
            ax.plot([values.min(), values.max()], [row, row], color="#dddddd", linewidth=2, zorder=1)
        for (color, marker, size), group, name in reversed(list(zip(GROUP_STYLE.values(), groups, names))):
            ax.scatter(table.loc[group, shorts], range(len(shorts)), color=color, marker=marker, s=size,
                       edgecolor="white", linewidth=0.8, zorder=3 if group in ("fp", "fn") else 2,
                       label=f"{name}: {table.loc[group, 'children']:,}")
        ax.set(xlim=(-3, 103), ylim=(len(shorts) - 0.5, -0.5))
        ax.set_xlabel("Share of the group (%)", fontsize=8)
        ax.set_yticks(range(len(shorts)), [text for text, _, _, _ in ERROR_STATEMENTS], fontsize=7.5)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=8)
        ax.grid(axis="x")
        ax.set_title(title, loc="left", x=-0.75, fontsize=9, fontweight="bold")
        ax.legend(loc="upper left", bbox_to_anchor=(-0.77, -0.2), fontsize=7.5, handletextpad=0.3, labelspacing=0.35,
                  borderpad=0, reverse=True)
    save_fig(fig, "c", "fig12_error_profiles")
    plt.close(fig)


def main():
    X, y, child_id = load_xy()
    members = pd.read_csv(RESULTS / "e3_membership.csv")
    if not members["child_id"].equals(child_id):
        raise ValueError("e3_membership.csv is not in file order")
    wrong = members["always_wrong"].eq(1).to_numpy()
    right = members[ERRORS].sum(axis=1).eq(0).to_numpy()
    y = y.to_numpy()

    metrics, labels = cluster_errors(X, wrong)
    metrics.to_csv(RESULTS / "e3_cluster_metrics.csv", index=False)
    choice = choose_k(metrics.assign(n=wrong.sum()))
    choice.to_csv(RESULTS / "e3_cluster_choice.csv", index=False)
    k = choice.set_index(["strategy", "algorithm"]).loc[(SPACE, "kmeans"), "chosen_k"]
    if k != len(E3_NAMES):
        raise ValueError(f"The metrics choose k = {k}; write that many names in E3_NAMES")
    chosen = labels[SPACE, "kmeans", k]
    agreement = pd.DataFrame([dict(strategy=s, algorithm=a, k=other_k, ari=adjusted_rand_score(chosen, found))
                              for (s, a, other_k), found in labels.items() if other_k == k])
    everyone = pd.read_csv(RESULTS / "cluster_labels.csv.gz")[f"{SPACE}_kmeans_k{k}"][wrong]
    agreement.loc[len(agreement)] = [SPACE, "kmeans on all children", k, adjusted_rand_score(chosen, everyone)]
    agreement.to_csv(RESULTS / "e3_cluster_agreement.csv", index=False)
    members["e3_cluster"] = members["e3_cluster"].astype("Int64")
    members.loc[wrong, "e3_cluster"] = chosen
    members.to_csv(RESULTS / "e3_membership.csv", index=False)

    groups = {f"cluster_{c}": members["e3_cluster"].eq(c).fillna(False).to_numpy(bool) for c in range(k)}
    groups |= {"fp": wrong & (y == 0), "tn": right & (y == 0), "fn": wrong & (y == 1), "tp": right & (y == 1),
               "all_errors": wrong, "all_correct": right}
    for c in range(k):
        groups |= {f"cluster_{c}_fp": groups[f"cluster_{c}"] & (y == 0), f"cluster_{c}_fn": groups[f"cluster_{c}"] & (y == 1)}
    profile = pd.DataFrame([dict(group=name, children=int(inside.sum()), false_positive=int((inside & wrong & (y == 0)).sum()),
                                 false_negative=int((inside & wrong & (y == 1)).sum())) | shares(X, y, inside)
                            for name, inside in groups.items()])
    profile.to_csv(RESULTS / "e3_cluster_profiles.csv", index=False)

    # Does the model miss the children who differ from the usual outcome of their group?
    special = X["SC_CSHCN"].eq(1).to_numpy()
    rows = []
    for name, group in (("No special health care needs", ~special), ("Special health care needs", special)):
        for value, outcome in ((1, "flourishing"), (0, "not flourishing")):
            inside = group & (y == value)
            rows.append(dict(group=name, outcome=outcome, children=int(inside.sum()), share_of_group=inside.sum() / group.sum(),
                             always_wrong=int((inside & wrong).sum()), always_wrong_rate=wrong[inside].mean()))
    against = pd.DataFrame(rows)
    against.to_csv(RESULTS / "e3_group_pattern.csv", index=False)

    gaps = pd.concat([adjusted_gaps(X, special, groups["fp"], groups["tn"]).assign(comparison=FP),
                      adjusted_gaps(X, special, groups["fn"], groups["tp"]).assign(comparison=FN)], ignore_index=True)
    gaps.to_csv(RESULTS / "e3_adjusted_gaps.csv", index=False)

    names = pd.read_csv(CONTRACT / "feature_labels.csv", index_col="column")["label_en"]
    filled, blocks, meanings = X.fillna(MISSING), feature_blocks(), answer_meanings()
    parts, ranks = [], {}
    for error, value in ((FP, 0), (FN, 1)):
        use = (wrong | right) & (y == value)
        is_error = pd.Series(wrong[use].astype(int), index=filled.index[use])
        part = distinguishing(filled[use], is_error, blocks, names, meanings)
        strength = strengths(filled[use], is_error)
        ranks |= {f"{error}_cramers_v": strength, f"{error}_rank": strength.rank(ascending=False).astype(int)}
        parts.append(part.rename(columns={"cluster_0": "correct", "cluster_1": "error"}).assign(comparison=error))
    leading = pd.concat(parts, ignore_index=True)
    leading.to_csv(RESULTS / "e3_error_features.csv", index=False)

    pd.DataFrame(ranks).rename_axis("feature").sort_values("false_positive_rank").to_csv(
        RESULTS / "e3_feature_ranks.csv")

    draw(profile)
    shown = {f"cluster_{c}": name for c, name in enumerate(E3_NAMES)} | {
        "all_errors": "All shared errors", "tn": "Correct, not flourishing", "tp": "Correct, flourishing"}
    # One column per group, so that the table fits the page width.
    header = ["", *shown.values()]
    lines = profile.set_index("group").loc[list(shown)]
    correct = lines.index.isin(["tn", "tp"])
    table = [["Children", *[f"{n:,}" for n in lines["children"]]]]
    for text, column in (("False positive", FP), ("False negative", FN)):
        table.append([text, *["-" if skip else f"{part / n:.1%}" for skip, part, n in
                              zip(correct, lines[column], lines["children"])]])
    table += [[short, *[f"{value:.1f}%" for value in lines[short]]] for _, short, _, _ in ERROR_STATEMENTS]
    (REPORT / "table_10_error_clusters.md").write_text(markdown(header, table), encoding="utf-8")
    draw_table([textwrap.fill(word, 11) for word in header], table, "table10_error_clusters", (2.3, 1, 1, 1, 1, 1))
    print(choice.to_string(index=False))
    print(agreement.round(3).to_string(index=False))
    print(against.round(3).to_string(index=False))
    print(gaps.iloc[:, :6].round(1).assign(comparison=gaps["comparison"]).to_string(index=False))
    print(markdown(header, table))


if __name__ == "__main__":
    main()
