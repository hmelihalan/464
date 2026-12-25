"""One look for every figure in the report. Importing this module applies it."""

from __future__ import annotations

from pathlib import Path

import matplotlib

from flourish import ROOT, TRACK_DIRS


matplotlib.use("Agg")
matplotlib.rcParams.update({
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
    "grid.color": "#e5e5e5",
    "legend.frameon": False,
})

# Any two of these stay distinguishable with deuteranopia, protanopia and
# tritanopia, and each has at least 3:1 contrast on white.
STRATEGY_COLORS = {"S0": "#0072B2", "S1": "#D55E00", "S2": "#009988", "S3": "#882255"}


def save_fig(fig, track: str, name: str) -> Path:
    """Save fig as a 300 dpi PNG in the track's figures folder and return the path.

    Start the name with the report number, for example "fig05_roc" or "table06_results".
    """
    path = ROOT / TRACK_DIRS[track] / "figures" / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    return path
