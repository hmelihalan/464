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
from track_c_clustering.code import DETAIL_K, MAIN_K, REPORT, RESULTS
from track_c_clustering.code.cluster_grid import ALGORITHMS

# S2 keeps "not answered" visible, and E3 uses the same representation.
MAIN = ("S2", "kmeans", MAIN_K)
DETAILS = [("S2", "kmeans", DETAIL_K), ("S1", "kmeans", DETAIL_K)]
TOP = 8
MISSING = -1.0
# feature_blocks.csv comes from the research branch and uses the names of these exact copies (DECISIONS.md, 7.1).
RENAMED = {"CSHCN_23": "SC_CSHCN", "MakeFriend_23": "MAKEFRIEND", "bullied_23": "BULLIED_R",
           "ScreenTime_23": "SCREENTIME", "SchlMiss_23": "K7Q02R_R"}
CLUSTER_COLORS = ["#0072B2", "#D55E00", "#882255"]
# Names were written after reading the profiles. Clusters are numbered by size.
CLUSTER_NAMES = {
    "S2_kmeans_k2": ["Few health needs", "Special health care needs"],
    "S2_kmeans_k3": ["Few health needs", "Special needs, lower burden", "Special needs, high burden"],
    "S1_kmeans_k3": ["Few needs, family draws on strengths", "Few needs, family draws less on strengths",
                     "Special health care needs"],
}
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
    rows = [("Flourishing (not used for clustering)", "flourishing")] + [(text, short) for text, short, _, _ in STATEMENTS]
    solutions = list(table["solution"].unique())
    fig, axes = plt.subplots(1, len(solutions), figsize=(11, 5), sharey=True, layout="constrained")
    for ax, solution in zip(axes, solutions):
        part = table[table["solution"].eq(solution)]
        for y, (_, column) in enumerate(rows):
            ax.plot([part[column].min(), part[column].max()], [y, y], color="#cccccc", linewidth=2, zorder=1)
        for (_, line), color, marker, size in zip(part.iterrows(), CLUSTER_COLORS, "osD", (95, 42, 42)):
            ax.scatter([line[column] for _, column in rows], range(len(rows)), color=color, marker=marker, s=size,
                       edgecolor="white", linewidth=1, zorder=2, label=f"{line['name']} ({line['share']:.0f}%)")
            ax.annotate(f"{line['flourishing']:.0f}", (line["flourishing"], 0), xytext=(0, 8),
                        textcoords="offset points", ha="center", fontsize=8)
        ax.axhline(0.5, color="#888888", linewidth=0.8)
        ax.set(xlim=(-3, 103), ylim=(len(rows) - 0.5, -0.7), xlabel="Share of the cluster (%)")
        ax.set_yticks(range(len(rows)), [text for text, _ in rows])
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x")
        ax.set_title(f"k-means, {title(solution)}", loc="left")
        ax.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.12), fontsize=8, handletextpad=0.3)
    save_fig(fig, "c", "fig09_cluster_profiles")
    plt.close(fig)


def table_rows(table):
    header = ["Solution", "Cluster", "Children", "Share", "Flourishing", *[short for _, short, _, _ in STATEMENTS]]
    rows = [[title(line["solution"]), line["name"], f"{line['children']:,}", f"{line['share']:.1f}%",
             f"{line['flourishing']:.1f}%", *[f"{line[short]:.1f}%" for _, short, _, _ in STATEMENTS]]
            for _, line in table.iterrows()]
    return header, rows


def write_table(table):
    header, rows = table_rows(table)
    lines = ["| " + " | ".join(row) + " |" for row in (header, ["---", "---"] + ["---:"] * (len(header) - 2), *rows)]
    (REPORT / "table_08_clusters.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    wrapped = [[textwrap.fill(cell, 22 if j == 1 else 14 if j == 0 else 10, break_long_words=False) for j, cell in enumerate(row)] for row in (header, *rows)]
    x = np.r_[0, 0.085, 0.225 + np.arange(len(header) - 2) * 0.0715]
    fig, ax = plt.subplots(figsize=(13, 4.4))
    ax.set(xlim=(0, 1), ylim=(sum(max(c.count("\n") + 1 for c in row) + 0.8 for row in wrapped), 0))
    ax.axis("off")
    top = 0
    for i, row in enumerate(wrapped):
        for j, cell in enumerate(row):
            ax.text(x[j] + (0.062 if j > 1 else 0), top + 0.4, cell, va="top", ha="right" if j > 1 else "left",
                    fontsize=8 if i else 7.5, fontweight="normal" if i else "bold")
        top += max(cell.count("\n") + 1 for cell in row) + 0.8
        ax.axhline(top, color="#cccccc", linewidth=0.7)
    save_fig(fig, "c", "table08_clusters")
    plt.close(fig)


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
