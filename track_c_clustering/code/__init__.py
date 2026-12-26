"""Track C: clustering and the E3 extension."""

from flourish import ROOT, TRACK_DIRS

RESULTS = ROOT / TRACK_DIRS["c"] / "results"
REPORT = ROOT / TRACK_DIRS["c"] / "report"

# Change these two to report another number of clusters (2, 3 or 4), then run run_all again.
MAIN_K = 2  # main result, chosen by all three metrics in C2
DETAIL_K = 3  # second level of detail

PAGE = 4.8  # text width of the report template in inches; figures are drawn at this size
