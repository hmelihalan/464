"""Draw report/table_02_classifiers.md as an image for the figures folder."""
import textwrap

import matplotlib.pyplot as plt

from flourish.plotstyle import save_fig
from track_b_classification.code.main_results import REPORT

COLUMNS = {"Name": (0.0, 14), "Classifier": (0.12, 28), "Settings": (0.34, 38), "Rationale": (0.63, 52)}


def main():
    lines = (REPORT / "table_02_classifiers.md").read_text(encoding="utf-8").splitlines()
    rows = [[cell.strip().replace("`", "") for cell in line.strip("| ").split(" | ")]
            for line in lines if line.startswith("| ") and not line.startswith("| ---")]
    if rows[0] != list(COLUMNS) or len(rows) != 13:
        raise ValueError("Table 2 does not have the expected 12 rows and four columns")
    wrapped = [[textwrap.fill(cell, width) for cell, (_, width) in zip(row, COLUMNS.values())] for row in rows]
    heights = [max(cell.count("\n") + 1 for cell in row) + 0.7 for row in wrapped]
    fig, ax = plt.subplots(figsize=(11, sum(heights) * 0.165))
    ax.set(xlim=(0, 1), ylim=(sum(heights), 0))
    ax.axis("off")
    ax.set_title("Classifier configurations and rationale (scikit-learn 1.9.1)", loc="left", pad=10)
    top = 0
    for index, (row, height) in enumerate(zip(wrapped, heights)):
        for cell, (x, _) in zip(row, COLUMNS.values()):
            ax.text(x, top + 0.35, cell, va="top", fontsize=8, fontweight="normal" if index else "bold")
        top += height
        ax.axhline(top, color="#cccccc", linewidth=0.7)
    save_fig(fig, "b", "table02_classifiers")
    plt.close(fig)


if __name__ == "__main__":
    main()
