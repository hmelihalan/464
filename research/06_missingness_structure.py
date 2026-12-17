"""R3. Structure of the two kinds of absent values and their relation to the target.

Structural = the question was not asked (form or skip rule). Nonresponse = the
question was asked and not answered. The script measures how much of each a
"turn everything into NaN and impute" strategy would have to invent.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from common import OUT, load_raw, status_frames, team_feature_set


def main() -> None:
    raw = load_raw()
    features, y, _ = team_feature_set(raw)
    values, structural, missing = status_frames(raw, features)
    form = raw["FORMTYPE"]
    profile = pd.read_csv(OUT / "02_feature_profile.csv").set_index("column")
    cells = values.size
    print(f"features {len(features)}, cells {cells}")
    print(f"structural {structural.to_numpy().sum()} ({structural.to_numpy().mean():.2%}), "
          f"nonresponse {missing.to_numpy().sum()} ({missing.to_numpy().mean():.2%})")

    # Split structural cells into form-driven (whole form never asked) and skip-driven.
    form_driven = pd.DataFrame({c: structural[c] & form.map(structural[c].groupby(form).all()) for c in features})
    skip_driven = structural & ~form_driven
    print(f"form-driven structural {form_driven.to_numpy().sum()} ({form_driven.to_numpy().mean():.2%}); "
          f"skip-rule structural {skip_driven.to_numpy().sum()} ({skip_driven.to_numpy().mean():.2%})")
    print("\n== per form: share of a child's 619 feature cells")
    per_row = pd.DataFrame({"form": form, "form_driven": form_driven.mean(axis=1),
                            "skip_driven": skip_driven.mean(axis=1), "nonresponse": missing.mean(axis=1),
                            "valid": values.notna().mean(axis=1)})
    print(per_row.groupby("form").mean().round(4).to_string())

    print("\n== distinct row patterns")
    for label, frame in (("form-driven", form_driven), ("skip-driven", skip_driven), ("nonresponse", missing)):
        used = frame.loc[:, frame.any()]
        patterns = used.T.drop_duplicates().shape[0]
        print(f"{label:12s}: {used.shape[1]} columns carry it, {patterns} distinct column patterns")

    print("\n== nonresponse per child")
    count = missing.sum(axis=1)
    print(count.describe().round(2).to_string())
    print("children with 0 nonresponse:", int((count == 0).sum()), "| with >=20:", int((count >= 20).sum()))
    print("\n== does absence predict the target? (AUC of the count; 0.5 = no relation)")
    for label, vec in (("nonresponse count", count), ("skip-driven count", skip_driven.sum(axis=1)),
                       ("form-driven count", form_driven.sum(axis=1))):
        overall = roc_auc_score(y, vec)
        within = [roc_auc_score(y[form == f], vec[form == f]) if vec[form == f].nunique() > 1 else np.nan for f in (1, 2, 3)]
        print(f"{label:18s} overall {overall:.3f} | T1 {within[0]:.3f} T2 {within[1]:.3f} T3 {within[2]:.3f}")

    print("\n== top nonresponse columns")
    top = (missing.mean() * 100).sort_values(ascending=False).head(15)
    print(pd.DataFrame({"pct_nonresponse": top.round(2), "type": profile.proposed_type[top.index],
                        "description": profile.description[top.index]}).to_string())

    # What mode imputation writes into never-asked cells.
    cat = [c for c in features if profile.proposed_type[c] in ("binary", "nominal", "ordinal")]
    invented = int(structural[cat].to_numpy().sum())
    print(f"\ncategorical/ordinal structural cells that a mode fill would overwrite with an answer: {invented} "
          f"({invented / (len(cat) * len(raw)):.2%} of those columns' cells)")
    heavy = profile[(profile.pct_structural >= 70)]
    print(f"features with >=70% structural: {len(heavy)}; by asked_forms: {heavy.asked_forms.value_counts().to_dict()}")
    out = profile.assign(pct_form_driven=(form_driven.mean() * 100).round(2),
                         pct_skip_driven=(skip_driven.mean() * 100).round(2))
    out.reset_index().to_csv(OUT / "06_feature_absence.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
