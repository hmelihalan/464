"""C4: who is in the clusters, and how often do they flourish?

The labels come from the finished files of C2. The target is read here for the
first time, only to describe clusters that already exist. Percentages are
unweighted shares of the children in the file.
"""
import contextlib
import io
import tempfile
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats.contingency import association
from sklearn.metrics import adjusted_rand_score

import map_strict_values
from flourish import CONTRACT, ROOT, STRATEGIES
from flourish.data import FEATURES, load_xy
from flourish.plotstyle import save_fig
from track_c_clustering.code import DETAIL_K, MAIN_K, PAGE, REPORT, RESULTS
from track_c_clustering.code.cluster_grid import ALGORITHMS

# S2 keeps "not answered" visible, and E3 uses the same representation.
MAIN = ("S2", "kmeans", MAIN_K)
DETAILS = [("S2", "kmeans", DETAIL_K), ("S1", "kmeans", DETAIL_K)]
TOP = 8
MISSING = -1.0
# feature_blocks.csv comes from the research branch and uses the names of these exact copies (DECISIONS.md, 7.1).
RENAMED = {"CSHCN_23": "SC_CSHCN", "MakeFriend_23": "MAKEFRIEND", "bullied_23": "BULLIED_R",
           "ScreenTime_23": "SCREENTIME", "SchlMiss_23": "K7Q02R_R"}
# One colour and marker per kind of cluster, the same in every panel of Fig. 9.
CLUSTER_STYLE = {
    "Few health needs": ("#0072B2", "o"), "Few needs, family draws on strengths": ("#0072B2", "o"),
    "Few needs, family draws less on strengths": ("#009988", "D"),
    "Special needs, lower burden": ("#E69F00", "v"),
    "Special health care needs": ("#D55E00", "s"), "Special needs, high burden": ("#D55E00", "s"),
}
# Names were written after reading the profiles. Clusters are numbered by size.
CLUSTER_NAMES = {
    "S2_kmeans_k2": ["Few health needs", "Special health care needs"],
    "S2_kmeans_k3": ["Few health needs", "Special needs, lower burden", "Special needs, high burden"],
    "S1_kmeans_k3": ["Few needs, family draws on strengths", "Few needs, family draws less on strengths",
                     "Special health care needs"],
}
# Column headers of the narrow Table 8.
SHORT_NAMES = {"Few health needs": "Few needs", "Special health care needs": "Special needs",
               "Special needs, lower burden": "Special, lower burden", "Special needs, high burden": "Special, high burden",
               "Few needs, family draws on strengths": "Few, more strengths",
               "Few needs, family draws less on strengths": "Few, less strengths"}
# Readable answers of features that lead cluster_profile_features.csv: text, short text, feature, codes.
STATEMENTS = [
    ("Has special health care needs", "Special needs", "SC_CSHCN", {1}),
    ("Medical, social and relational risk together", "All 3 risks", "RiskCombo_23", {8}),
    ("Hard to care for, sometimes or more often", "Hard to care for", "K8Q31", {3, 4, 5}),
    ("Has difficulty making or keeping friends", "Difficulty with friends", "MAKEFRIEND", {2, 3}),
    ("Family arranges health care every week", "Weekly care", "ARRANGEHC", {2, 3, 4, 5}),
    ("General health is good, fair or poor", "Health good or worse", "K2Q01", {3, 4, 5}),
    ("Currently has depression", "Depression", "depress_23", {3}),
    ("Family always draws on its strengths", "Family strengths", "STRENGTHS", {1}),
]


# E3 needs other answers: those that separate errors from correct children of the same class (e3_error_features.csv).
ERROR_STATEMENTS = STATEMENTS[:4] + [
    ("Does not share ideas very well", "Ideas not shared very well", "K8Q21", {2, 3, 4}),
    ("Grades are mostly B's and C's or lower", "Grades B-C or lower", "GRADES", {3, 4, 5}),
    ("School contacted the family about problems", "School contact", "K7Q04R_R", {2, 3}),
    ("Was bullied in the past 12 months", "Bullied", "BULLIED_R", {2, 3, 4, 5}),
]


def feature_blocks():
    """Return the block number of every feature. Features in one block repeat the same information."""
    table = pd.read_csv(ROOT / "track_c_clustering/code/feature_blocks.csv")
    blocks = {RENAMED.get(name, name): row.block for row in table.itertuples() for name in row.members.split()}
    if set(FEATURES) - set(blocks):
        raise ValueError(f"No block for {set(FEATURES) - set(blocks)}")
    return blocks


def answer_meanings():
    """Return the text of every observed code, from the frozen mapping script."""
    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
        map_strict_values.main(ROOT / map_strict_values.DEFAULT_INPUT, Path(folder))
        table = pd.read_csv(Path(folder) / "observed_value_meanings.csv", encoding="utf-8-sig",
                            keep_default_na=False)  # "None" is an answer
    table = table[table["column"].isin(FEATURES)]
    codes = pd.to_numeric(table["observed_value"])
    return {(name, code): text for name, code, text in zip(table["column"], codes, table["meaning"])}


def answer_text(meanings, feature, code):
    return "No answer or not applicable" if code == MISSING else meanings[feature, code]


def strengths(filled, cluster):
    """Return Cramer's V between every feature and the cluster, strongest first."""
    return pd.Series({name: association(pd.crosstab(filled[name], cluster).to_numpy(), "cramer")
                      for name in FEATURES}).sort_values(ascending=False)


def distinguishing(filled, cluster, blocks, labels, meanings):
    """Return the strongest feature of each of the TOP blocks and its answers per cluster.

    Cramer's V is 0 if the answers are the same in all clusters and 1 if the
    cluster fixes the answer.
    """
    strength = strengths(filled, cluster)
    best = strength[~strength.index.map(blocks).duplicated()].head(TOP)
    rows = []
    for rank, (name, value) in enumerate(best.items(), start=1):
        percent = pd.crosstab(filled[name], cluster, normalize="columns") * 100
        for code, line in percent.iterrows():
            rows.append(dict(rank=rank, block=blocks[name], feature=name, label_en=labels[name], cramers_v=value,
                             code=code, answer=answer_text(meanings, name, code))
                        | {f"cluster_{c}": line[c] for c in percent})
    return pd.DataFrame(rows)


def statement_shares(X, y, cluster, solution):
    """Return one row per cluster: size, flourishing rate and the share of all its children per statement."""
    if len(CLUSTER_NAMES.get(solution, [])) != cluster.nunique():
        raise ValueError(f"Write names for the clusters of {solution} in CLUSTER_NAMES")
    rows = []
    for c, name in enumerate(CLUSTER_NAMES[solution]):
        inside = cluster.eq(c)
        rows.append(dict(solution=solution, cluster=c, name=name, children=int(inside.sum()),
                         share=100 * inside.mean(), flourishing=100 * y[inside].mean())
                    | {short: 100 * X.loc[inside, feature].isin(codes).mean()
                       for _, short, feature, codes in STATEMENTS})
    return pd.DataFrame(rows)


def title(solution):
    strategy, _, k = solution.split("_")
    return f"{strategy}, {k[1:]} clusters"


def draw_profiles(table):
    rows = [("Flourishing (not used to cluster)", "flourishing")] + [(text, short) for text, short, _, _ in STATEMENTS]
    solutions = list(table["solution"].unique())
    fig, axes = plt.subplots(len(solutions), 1, figsize=(PAGE, 7.2), sharex=True, layout="constrained")
    for ax, solution in zip(axes, solutions):
        part = table[table["solution"].eq(solution)]
        for y, (_, column) in enumerate(rows):
            ax.plot([part[column].min(), part[column].max()], [y, y], color="#cccccc", linewidth=1.5, zorder=1)
        for _, line in part.iterrows():
            color, marker = CLUSTER_STYLE[line["name"]]
            ax.scatter([line[column] for _, column in rows], range(len(rows)), color=color, marker=marker, s=30,
                       edgecolor="white", linewidth=0.6, zorder=2, label=f"{line['name']} ({line['share']:.0f}%)")
        ax.axhline(0.5, color="#888888", linewidth=0.8)
        ax.set(xlim=(-3, 103), ylim=(len(rows) - 0.5, -0.5))
        ax.set_yticks(range(len(rows)), [text for text, _ in rows], fontsize=7.5)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=8, labelbottom=True)
        ax.grid(axis="x")
        ax.set_title(f"k-means, {title(solution)} (share of each cluster, %)", loc="left", x=-0.75, fontsize=9, fontweight="bold")
        ax.legend(loc="lower left", bbox_to_anchor=(-0.77, -0.24 - 0.075 * len(part)), fontsize=7.5, handletextpad=0.3,
                  labelspacing=0.25, borderpad=0)
    save_fig(fig, "c", "fig09_cluster_profiles")
    plt.close(fig)


def draw_table(header, rows, name, widths, groups=()):
    """Draw a table as wide as the page: first column left, the others right. groups adds a line above the header."""
    lines = max(cell.count("\n") + 1 for cell in header)
    top, head = (1.1 if groups else 0), 0.85 * lines + 0.5
    fig, ax = plt.subplots(figsize=(PAGE, 0.165 * (top + head + 1.15 * len(rows))))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 1), ylim=(top + head + 1.15 * len(rows), 0))
    ax.axis("off")
    edges = np.cumsum(widths) / sum(widths)
    for text, first, last in groups:
        ax.text((edges[first - 1] + edges[last]) / 2, 0.5, text, va="center", ha="center", fontsize=7.5, fontweight="bold")
        ax.plot([edges[first - 1] + 0.015, edges[last]], [top, top], color="#888888", linewidth=0.7)
    for i, row in enumerate([header, *rows]):
        y = top + head - 0.25 if i == 0 else top + head + 1.15 * (i - 0.5)
        for j, cell in enumerate(row):
            ax.text(edges[j] if j else 0, y, cell, va="center" if i else "bottom", ha="right" if j else "left",
                    fontsize=7.5 if i else 6.8, linespacing=1.05)
        ax.axhline(top + head + 1.15 * i, color="#cccccc" if i else "#444444", linewidth=0.7)
    save_fig(fig, "c", name)
    plt.close(fig)


def table_rows(table):
    """Return Table 8 with one column per cluster, so that it fits the page width."""
    header = ["", *[f"{title(line['solution'])}: {line['name']}" for _, line in table.iterrows()]]
    rows = [["Children", *[f"{n:,}" for n in table["children"]]]]
    rows += [[text, *[f"{value:.1f}%" for value in table[column]]] for text, column in
             [("Share of all children", "share"), ("Flourishing", "flourishing"), *[(s, s) for _, s, _, _ in STATEMENTS]]]
    return header, rows


def write_table(table):
    header, rows = table_rows(table)
    lines = [header, ["---"] + ["---:"] * (len(header) - 1), *rows]
    (REPORT / "table_08_clusters.md").write_text(
        "\n".join("| " + " | ".join(line) + " |" for line in lines) + "\n", encoding="utf-8")
    names = ["", *[textwrap.fill(SHORT_NAMES[name], 8, break_long_words=False) for name in table["name"]]]
    groups = [(title(solution), int(part.index[0]) + 1, int(part.index[-1]) + 1)
              for solution, part in table.groupby("solution", sort=False)]
    draw_table(names, rows, "table08_clusters", (2.25, *[1] * len(table)), groups)


def main():
    X, y, child_id = load_xy()
    saved = pd.read_csv(RESULTS / "cluster_labels.csv.gz")
    if not saved["child_id"].equals(child_id):
        raise ValueError("The labels are not in file order")
    rows = []
    for strategy in STRATEGIES:
        for algorithm in ALGORITHMS:
            for k in (MAIN_K, DETAIL_K):
                cluster = saved[f"{strategy}_{algorithm}_k{k}"]
                for c in range(k):
                    inside = cluster.eq(c)
                    rows.append(dict(strategy=strategy, algorithm=algorithm, k=k, cluster=c, children=int(inside.sum()),
                                     share=inside.mean(), flourishing_rate=y[inside].mean(),
                                     special_needs_share=X.loc[inside, "SC_CSHCN"].eq(1).mean(),
                                     ari_special_needs=adjusted_rand_score(X["SC_CSHCN"].eq(1), cluster)))
    profiles = pd.DataFrame(rows)
    profiles.to_csv(RESULTS / "cluster_profiles.csv", index=False)

    labels = pd.read_csv(CONTRACT / "feature_labels.csv", index_col="column")["label_en"]
    filled, blocks, meanings = X.fillna(MISSING), feature_blocks(), answer_meanings()
    parts = []
    for strategy, algorithm, k in (MAIN, *DETAILS):
        name = f"{strategy}_{algorithm}_k{k}"
        part = distinguishing(filled, saved[name], blocks, labels, meanings)
        part.insert(0, "solution", name)
        parts.append(part)
    features = pd.concat(parts, ignore_index=True)
    features.to_csv(RESULTS / "cluster_profile_features.csv", index=False)

    table = pd.concat([statement_shares(X, y, saved[f"{a}_{b}_k{k}"], f"{a}_{b}_k{k}")
                       for a, b, k in (MAIN, *DETAILS)], ignore_index=True)
    table.to_csv(RESULTS / "cluster_profile_table.csv", index=False)
    draw_profiles(table)
    write_table(table)
    print(profiles[profiles["k"].eq(MAIN_K)].round(3).to_string(index=False))
    print(table.round(1).T.to_string(header=False))


if __name__ == "__main__":
    main()
