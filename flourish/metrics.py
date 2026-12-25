"""Classification metrics. The positive class is 1."""

from __future__ import annotations

from sklearn.metrics import confusion_matrix, roc_auc_score


def _ratio(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def fold_metrics(y_true, y_pred, y_score) -> dict[str, float]:
    """Return the confusion counts, CA, F1, precision, recall, GPS and AUC.

    GPS is the harmonic mean of precision, recall, specificity and negative
    predictive value (De Diego et al. 2022, DOI 10.1007/s10489-021-03041-7).
    A ratio with a zero denominator counts as 0.
    """
    tn, fp, fn, tp = (int(count) for count in confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel())
    return {
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
        "ca": _ratio(tp + tn, tn + fp + fn + tp),
        "f1": _ratio(2 * tp, 2 * tp + fp + fn),
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, tp + fn),
        "gps": _ratio(4 * tp * tn, 4 * tp * tn + (tp + tn) * (fp + fn)),
        "auc": float(roc_auc_score(y_true, y_score)),
    }
