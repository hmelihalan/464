"""Accuracy of the selected model by the confidence of its prediction.

Run python -m track_b_classification.code.confidence after main_results. Confidence
is the larger of the two class probabilities, max(p, 1 - p), from the pooled
out-of-fold predictions.
"""
import json

import numpy as np
import pandas as pd

from track_b_classification.code.main_results import REPORT
from track_b_classification.code.run_all import RESULTS

EDGES = [0.5, 0.6, 0.7, 0.8, 0.9]


def main():
    selected = json.loads((RESULTS / "selected_model.json").read_text(encoding="utf-8"))
    strategy, name = selected["strategy"], selected["algorithm"]
    oof = pd.read_csv(RESULTS / "oof_top5.csv.gz").query("algorithm == @name")
    if not oof.y_score.between(0, 1).all() or not oof.y_pred.eq(oof.y_score > 0.5).all():
        raise ValueError(f"The scores of {name} are not probabilities with a 0.5 threshold")
    confidence, right = np.maximum(oof.y_score, 1 - oof.y_score), oof.y_pred.eq(oof.y_true)
    rows = []
    for low, high in zip(EDGES, [*EDGES[1:], 1.0]):
        band = confidence.ge(low) & (confidence.lt(high) | (high == 1.0))
        above = confidence.ge(low)
        rows.append({"confidence_from": low, "confidence_to": high,
                     "n_band": int(band.sum()), "share_band": band.mean(), "ca_band": right[band].mean(),
                     "mean_confidence_band": confidence[band].mean(),
                     "n_at_least": int(above.sum()), "share_at_least": above.mean(), "ca_at_least": right[above].mean()})
    table = pd.DataFrame(rows)
    if table.n_band.sum() != len(oof):
        raise ValueError("The confidence bands do not cover every child once")
    table.to_csv(RESULTS / "confidence_accuracy.csv", index=False)
    lines = [f"## Accuracy by prediction confidence ({name} with {strategy})", "",
             "| Confidence | Children in band | CA in band | Children at or above lower limit | CA at or above lower limit |",
             "| --- | ---: | ---: | ---: | ---: |"]
    lines += [f"| {r.confidence_from:.2f}-{r.confidence_to:.2f} | {r.n_band:,} ({r.share_band:.1%}) | {r.ca_band:.3f} "
              f"| {r.n_at_least:,} ({r.share_at_least:.1%}) | {r.ca_at_least:.3f} |" for r in table.itertuples()]
    lines += ["", "Confidence is the larger of the two predicted class probabilities, from the pooled out-of-fold "
              f"predictions. The CA of the model for all {len(oof):,} children is {right.mean():.3f}. The higher values "
              "apply only to the children in that row. They are not the accuracy of the model, and they leave out the "
              "children whose outcome is hardest to predict. Each band includes its lower limit."]
    (REPORT / "confidence_accuracy.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
