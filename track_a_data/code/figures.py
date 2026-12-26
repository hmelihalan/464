"""Figures 1, 2a, 2b and 3 and the images of the report tables, saved in figures/.

    python -m track_a_data.code.figures
    python -m track_a_data.code.figures fig03_strategy_effects    draws one of them
"""

from __future__ import annotations

import sys
import textwrap
from concurrent.futures import ProcessPoolExecutor

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.transforms import blended_transform_factory

from flourish import ROOT, STRATEGIES
from flourish.plotstyle import STRATEGY_COLORS, save_fig
from track_a_data.code import tables
from track_a_data.code.common import CAUSES
from track_a_data.code.effects import TOLERANCE
from track_a_data.code.numbers import fill


TEXT_WIDTH = 4.8  # inches, the column of the report template
INK, MUTED, RULE = "#222222", "#5F5F5F", "#BFBFBF"
CLASS_COLORS = {"flourishing": "#3B4A5A", "not_flourishing": "#9AA8B5"}
# Grey: the question did not apply to the child. Gold: an answer was lost.
CAUSE_COLORS = {"not_applicable": "#4A4A4A", "legitimate_skip": "#949494", "nonresponse": "#C98A00"}
CAUSE_NAMES = {
    "not_applicable": "Not applicable (code 0)",
    "legitimate_skip": "Legitimate skip (code 95)",
    "nonresponse": "Nonresponse (code 99)",
}
STRATEGY_SUMMARY = {
    "S0": "most frequent code\nkept as a number", "S1": "most frequent code\none-hot",
    "S2": "own level for NA\none-hot", "S3": "random draw\none-hot",
}
SHORT_LABELS = {
    "SpEdAge_23": "Age special education started", "SpSerAge_23": "Age special services started",
    "qualnum4_23": "Special-need criteria met", "DiscussOpt_23": "Range of options discussed",
    "RaiseConc_23": "Easy to raise concerns", "BestChoice_23": "Best choice made together",
    "DailyAct_23": "Daily activities affected", "DrCommR_23": "Communication among doctors",
    "CareCoor_23": "Effective care coordination", "FatherHSt_23": "Father's overall health",
    "FatherMH_23": "Father's mental health", "A2_MENTHEALTH": "Adult 2: mental health",
    "MotherHSt_23": "Mother's overall health", "MotherMH_23": "Mother's mental health",
}

matplotlib.rcParams.update({"text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": RULE,
                            "xtick.color": MUTED, "ytick.color": INK})


def pipeline() -> plt.Figure:
    info = tables.quality()
    file, missing = info["file"], info["missing"]
    fig = plt.figure(figsize=(TEXT_WIDTH, 5.0))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(-0.5, 100.5), ylim=(-0.5, 104.5))
    ax.axis("off")

    def box(x, y, width, height, title, lines="", face="#F4F6F8", edge=RULE, color=INK, style="-"):
        ax.add_patch(FancyBboxPatch(
            (x, y), width, height, boxstyle="round,pad=0,rounding_size=1.2", facecolor=face, edgecolor=edge,
            linewidth=0.8, linestyle=style))
        middle = y + height / 2
        count = lines.count("\n") + 1 if lines else 0
        ax.text(x + width / 2, middle + 1.75 * count, title, ha="center", va="center", fontsize=8,
                fontweight="bold", color=color)
        if lines:
            ax.text(x + width / 2, middle - 1.9, lines, ha="center", va="center", fontsize=7, color=color,
                    linespacing=1.25)

    def arrow(x, top, bottom, x_end=None):
        ax.annotate("", xy=(x if x_end is None else x_end, bottom), xytext=(x, top),
                    arrowprops={"arrowstyle": "-|>", "color": MUTED, "linewidth": 0.8, "shrinkA": 0, "shrinkB": 0,
                                "mutation_scale": 7})

    box(8, 95, 84, 9, "Strict extract of NSCH-Flourishing-ML", f"{file['rows']:,} children, {file['columns']} columns")
    arrow(50, 95, 91)
    box(8, 82, 84, 9, "Column selection", f"{file['other_columns']} columns excluded (Table 4), "
                                          f"{file['features']} valid features kept")
    arrow(50, 82, 78)
    box(8, 69, 84, 9, "Special survey codes become NA",
        f"codes 95 and 99, and 0 where it means not applicable: {missing['cells']:,} cells")
    arrow(37, 69, 65)
    arrow(87, 69, 65)
    box(0, 55, 73, 10, "Stratified five-fold split, seed 464", "fitted on four folds, scored on the fifth")
    box(76, 55, 24, 10, "All children", "target left out", style="--")
    arrow(37, 55, 51)
    arrow(87, 55, 51)
    ax.add_patch(FancyBboxPatch((0, 31.5), 100, 19.5, boxstyle="round,pad=0,rounding_size=1.2", facecolor="white",
                                edgecolor=RULE, linewidth=0.8))
    ax.text(50, 47.6, "Four preprocessing strategies", ha="center", va="center", fontsize=8, fontweight="bold")
    for index, name in enumerate(STRATEGIES):
        box(1.5 + index * 24.4, 33, 23.8, 12, name, STRATEGY_SUMMARY[name], face=STRATEGY_COLORS[name],
            edge=STRATEGY_COLORS[name], color="white")
    # One line feeds every branch: each of them uses all four strategies.
    ax.plot([50, 50], [31.5, 30], color=MUTED, linewidth=0.8)
    ax.plot([12, 88], [30, 30], color=MUTED, linewidth=0.8)
    for x in (12, 37.3, 62.6, 88):
        arrow(x, 30, 26.5)
    box(0, 9.5, 24, 17, "One decision", "changed at a time,\n3 classifiers, 5 seeds\nSection 5.1")
    box(25.3, 9.5, 24, 17, "Classification", "CA, F1, precision,\nrecall, GPS, AUC\nSections 5.2, 5.3")
    box(50.6, 9.5, 24, 17, "Extension E3", "children misclassified\nin all strategies\nSection 6")
    box(76, 9.5, 24, 17, "Clustering", "PCA, k-means,\nWard, GMM, k = 2-6\nSection 5.4", style="--")
    for x in (12, 37.3, 62.6, 88):
        arrow(x, 9.5, 6.5)
    box(0, 0, 100, 6.5, "RQ2: effect on performance, cluster structure and stability", face="white")
    return fig


def class_balance() -> plt.Figure:
    target = tables.quality()["target"]
    names = {"flourishing": "Flourishing (1)", "not_flourishing": "Not flourishing (0)"}
    fig, (left, right) = plt.subplots(1, 2, figsize=(TEXT_WIDTH, 1.9), width_ratios=[1.3, 2])
    children = target["flourishing"] + target["not_flourishing"]
    for x, key in enumerate(names):
        left.bar(x, target[key], width=0.62, color=CLASS_COLORS[key])
        left.text(x, target[key] + 400, f"{target[key]:,}\n{target[key] / children:.1%}", ha="center", va="bottom",
                  fontsize=8)
    left.set_xticks(range(2), ["Flourishing", "Not flourishing"], fontsize=8)
    left.set(ylim=(0, 25_500), yticks=[])
    left.spines["left"].set_visible(False)
    left.set_title("All children", fontsize=8.5, loc="left")
    folds = target["per_fold"]
    bottom = np.zeros(len(folds))
    for key, name in names.items():
        values = np.array([fold[key] for fold in folds])
        right.bar(range(len(folds)), values, width=0.74, bottom=bottom, color=CLASS_COLORS[key], label=name,
                  edgecolor="white", linewidth=1)
        for x, (value, base) in enumerate(zip(values, bottom)):
            right.text(x, base + value / 2, f"{value:,}", ha="center", va="center", fontsize=7.5,
                       color="white" if key == "flourishing" else INK)
        bottom += values
    right.set_xticks(range(len(folds)), [f"Fold {fold['fold']}" for fold in folds], fontsize=8)
    right.set(ylim=(0, 8_600), yticks=[])
    right.spines["left"].set_visible(False)
    right.set_title("Held-out folds", fontsize=8.5, loc="left")
    right.legend(loc="upper right", ncols=2, fontsize=7.5, handlelength=1, handletextpad=0.4, columnspacing=1,
                 borderaxespad=0)
    fig.tight_layout(w_pad=1.5)
    return fig


def missing_values() -> plt.Figure:
    table = tables.result("na_by_feature.csv").set_index("column")
    children = tables.quality()["file"]["rows"]
    structural = table["not_applicable"] + table["legitimate_skip"]
    shown = table[structural.gt(0)].sort_values("na_share", ascending=False)
    others = table[structural.eq(0)]
    labels = [f"{SHORT_LABELS[name]}  ({name})" for name in shown.index] + [f"Mean of the other {len(others)} features"]
    shares = {cause: [*(shown[cause] / children * 100), others[cause].mean() / children * 100] for cause in CAUSES}
    y = np.array([*range(len(shown)), len(shown) + 0.5])
    fig, ax = plt.subplots(figsize=(TEXT_WIDTH, 3.5))
    left = np.zeros(len(y))
    for cause in ("not_applicable", "legitimate_skip", "nonresponse"):
        values = np.array(shares[cause])
        ax.barh(y, values, height=0.68, left=left, color=CAUSE_COLORS[cause], label=CAUSE_NAMES[cause],
                edgecolor="white", linewidth=0.6)
        left += values
    for position, total in zip(y, left):
        ax.text(total + 1.2, position, f"{total:.1f}%", va="center", fontsize=7.5)
    ax.set_yticks(y, labels, fontsize=7.5)
    ax.tick_params(axis="y", length=0)
    ax.invert_yaxis()
    ax.set(xlim=(0, 100), xlabel="Children with a missing value (%)")
    ax.xaxis.label.set_fontsize(8)
    ax.tick_params(axis="x", labelsize=7.5)
    ax.grid(axis="x")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.1), fontsize=7.5, handlelength=1, handletextpad=0.5)
    return fig


def strategy_effects() -> plt.Figure:
    seeds, summary = tables.result("strategy_effects.csv"), tables.result("strategy_effects_summary.csv")
    explained = {
        "S0_to_S1": "one-hot instead of code numbers",
        "S1_to_S2": "own level for NA instead of the most frequent code",
        "S1_to_S3": "random draw instead of the most frequent code",
    }
    fig = plt.figure(figsize=(TEXT_WIDTH, 3.6))
    left = fig.add_axes((0.13, 0.17, 0.41, 0.76))
    right = fig.add_axes((0.58, 0.17, 0.41, 0.76), sharey=left)
    position, ticks, names, headings = 0.0, [], [], []
    for contrast in explained:
        headings.append((position, f"{contrast.replace('_to_', ' → ')}: {explained[contrast]}"))
        for row in summary[summary["contrast"].eq(contrast)].itertuples():
            position += 1
            ticks.append(position)
            names.append(row.classifier)
            color = STRATEGY_COLORS[contrast[-2:]]
            part = seeds[seeds["contrast"].eq(contrast) & seeds["classifier"].eq(row.classifier)]
            for ax, metric in ((left, "auc"), (right, "ca")):
                mean, sd = getattr(row, f"mean_delta_{metric}"), getattr(row, f"sd_delta_{metric}")
                is_effect = getattr(row, f"verdict_{metric}") == "effect"
                ax.scatter(part[f"delta_{metric}"], [position + 0.3] * len(part), s=7, color=color, alpha=0.55,
                           linewidths=0)
                ax.errorbar(mean, position, xerr=sd, fmt="o", markersize=5, color=color, elinewidth=1.4,
                            markerfacecolor=color if is_effect else "white", markeredgewidth=1.2)
        position += 1.5
    limit = 1.12 * seeds[["delta_auc", "delta_ca"]].abs().max().max()
    for ax, title in ((left, "Δ AUC"), (right, "Δ CA")):
        ax.axvspan(-TOLERANCE, TOLERANCE, color="#EFEFEF", linewidth=0, zorder=0)
        ax.axvline(0, color=MUTED, linewidth=0.8, zorder=0.5)
        ax.set(xlim=(-limit, limit), xticks=[-0.005, 0, 0.005])
        ax.set_title(title, fontsize=8.5)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="x", labelsize=7.5)
        ax.tick_params(axis="y", length=0)
    left.set_yticks(ticks, names, fontsize=8)
    left.set_ylim(position - 0.8, -0.6)
    right.tick_params(labelleft=False)
    # A heading runs across both panels, so it belongs to the figure and hides the lines behind it.
    row_of_figure = blended_transform_factory(fig.transFigure, left.transData)
    for y, text in headings:
        right.text(0.005, y, text, transform=row_of_figure, fontsize=8, fontweight="bold", va="center",
                   clip_on=False, bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    line = {"marker": "o", "color": MUTED, "markersize": 5, "linewidth": 1.4}
    handles = [
        plt.Line2D([], [], **line, label="mean ± SD, effect"),
        plt.Line2D([], [], **line, markerfacecolor="white", label="mean ± SD, no effect"),
        plt.Line2D([], [], marker="o", color=MUTED, markersize=2.6, linewidth=0, alpha=0.7, label="one seed"),
        Patch(color="#EFEFEF", label=f"below {TOLERANCE}"),
    ]
    fig.legend(handles=handles, loc="lower center", ncols=4, fontsize=7.5, handlelength=1.6, handletextpad=0.4,
               columnspacing=1.2, bbox_to_anchor=(0.5, 0.0), borderaxespad=0)
    return fig


def table_image(table: tables.Table, width: float = 7.2) -> plt.Figure:
    """Draw a report table as an image for figures/. The report uses real Word tables."""
    size = 8
    characters = width * 15.5
    align = {"l": "left", "c": "center", "r": "right"}
    cells = [["\n".join(textwrap.wrap(cell, max(6, int(characters * share)))) for cell, share in zip(row, table.widths)]
             for row in [table.header, *table.rows]]
    lines = [max(cell.count("\n") + 1 for cell in row) for row in cells]
    line, gap = 0.145, 0.09
    title = textwrap.wrap(f"{table.number}. {fill(table.title)}", int(characters))
    note = textwrap.wrap(fill(table.note), int(characters * 1.05))
    height = sum(count * line + gap for count in lines) + (len(title) + len(note)) * line + 0.25
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(height, 0))
    ax.axis("off")
    ax.text(0, 0, "\n".join(title), fontsize=size, fontweight="bold", va="top")
    y = len(title) * line + 0.1
    lefts = np.concatenate([[0], np.cumsum(table.widths)]) * width
    ax.plot([0, width], [y, y], color=INK, linewidth=1)
    for number, (row, count) in enumerate(zip(cells, lines)):
        row_height = count * line + gap
        for cell, start, stop, how in zip(row, lefts[:-1], lefts[1:], table.align):
            x = {"l": start + 0.03, "c": (start + stop) / 2, "r": stop - 0.12}[how]
            for index, part in enumerate(cell.split("\n")):
                ax.text(x, y + gap / 2 + (index + 0.77) * line, part, fontsize=size, ha=align[how], va="baseline",
                        fontweight="bold" if number == 0 else "normal")
        y += row_height
        ax.plot([0, width], [y, y], color=INK if number in (0, len(cells) - 1) else RULE,
                linewidth=1 if number in (0, len(cells) - 1) else 0.4)
    if note:
        ax.text(0, y + 0.06, "\n".join(note), fontsize=size - 0.5, color=MUTED, va="top")
    return fig


IMAGES = {
    "fig01_pipeline": pipeline,
    "fig02a_class_balance": class_balance,
    "fig02b_missing_values": missing_values,
    "fig03_strategy_effects": strategy_effects,
    "table01_strategies": lambda: table_image(tables.strategies()),
    "table03_feature_blocks": lambda: table_image(tables.blocks()),
    "table04_exclusions": lambda: table_image(tables.exclusion_groups()),
    "table05_strategy_effects": lambda: table_image(tables.effects()),
    "table_a2_after_deletion": lambda: table_image(tables.effects_after_deletion()),
}


def draw(name: str) -> str:
    fig = IMAGES[name]()
    path = save_fig(fig, "a", name)
    plt.close(fig)
    return f"Wrote {path.relative_to(ROOT).as_posix()}"


def main(names: list[str] = ()) -> None:
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(draw, names or IMAGES):
            print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
