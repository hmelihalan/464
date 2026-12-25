"""Rebuild every result, figure, table, report section and slide of Track A.

    python -m track_a_data.code.run_all            finished model runs and an unchanged Data.xlsx are reused
    python -m track_a_data.code.run_all --fresh    computes everything again

Only the screenshots of Appendix C are not rebuilt: they need a desktop
(track_a_data/code/screenshots.ps1).
"""

from __future__ import annotations

import argparse
import time

from flourish.run_info import write_run_info
from track_a_data.code import (
    delivery, dictionary, effects, exclusions, figures, numbers, quality, report, slides, strategy_summary, stress)
from track_a_data.code.common import RESULTS


SEED = 464  # the folds in contract/; runs.py adds the seeds 465 to 468


def main(fresh: bool = False) -> None:
    dictionary.main()  # A1
    exclusions.main()  # A2
    quality.main()  # A3
    strategy_summary.main()
    effects.main(fresh)  # A4
    stress.main(fresh)  # A5
    delivery.main(fresh)  # A6
    write_run_info(RESULTS, SEED)
    numbers.main()  # A7
    figures.main()
    report.main()
    slides.main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rebuild everything that Track A delivers.")
    parser.add_argument("--fresh", action="store_true", help="repeat the 120 model runs and write Data.xlsx again")
    options = parser.parse_args()
    start = time.perf_counter()
    main(options.fresh)
    print(f"\nTrack A is complete after {time.perf_counter() - start:.0f} seconds")
