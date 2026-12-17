"""Checks requested after the external codebook review (hand-off round 1, D1-D11).

Hypothesis H from that review: the target was built from the autism items
K2Q35A-D, i.e. target = 1 when severity is mild or moderate AND the first
provider to give the diagnosis was primary care or a specialist. The raw items
are not in the extract, so H is tested through the derived columns
ASDDrType_23 (provider) and AutismSev_23 (2 = mild, 3 = moderate or severe).
"""

from __future__ import annotations

import pandas as pd

from common import TARGET, load_raw, status_frames, team_feature_set

ZERO_IS_NOT_APPLICABLE = [
    "FamCent_23", "time_23", "listen_23", "sensitiv_23", "info_23", "partner_23", "NoRefPrb_23",
    "DrCommR_23", "CareCoor_23", "ShareDec_23", "DiscussOpt_23", "RaiseConc_23", "BestChoice_23",
    "MedBills_23", "DailyAct_23", "CSHCNtype_23", "SpSerAge_23", "SpEdAge_23",
]


def main() -> None:
    raw = load_raw()
    y = raw[TARGET]
    features, _, _ = team_feature_set(raw)
    provider, severity, age = raw["ASDDrType_23"], raw["AutismSev_23"], raw["SC_AGE_YEARS"]

    print("== D1 columns present")
    for name in ("K2Q35A", "K2Q35B", "K2Q35C", "K2Q35D", "K2Q35A_1_YEARS", "AUTISMMED", "AUTISMTREAT", "FPL_IF"):
        print(f"  {name:16s} {name in raw.columns}")

    print("\n== D2 target by provider and severity")
    print(pd.crosstab([provider, severity], y).to_string())
    against = int((provider.isin([3, 4, 5, 99]) & (y == 1)).sum() + (provider.isin([1, 2]) & (severity == 2) & (y == 0)).sum())
    fixed = int(provider.isin([3, 4, 5, 99]).sum() + (provider.isin([1, 2]) & (severity == 2)).sum())
    print(f"  counter-examples to H: {against}; rows whose target is fixed by the two columns: {fixed} of {len(raw)}")

    print("\n== D3 / D6 children under 3")
    young = age < 3
    print("  ASDDrType_23 == 95 equals age < 3:", bool(((provider == 95) == young).all()),
          "| autism_23 == 95 equals age < 3:", bool(((raw["autism_23"] == 95) == young).all()),
          "| MentHDiff_23 == 96 equals age < 3:", bool(((raw["MentHDiff_23"] == 96) == young).all()),
          "| n =", int(young.sum()))

    print("\n== D7 SatOthComm_23 code 96 against OtherComm_23")
    print(pd.crosstab(raw["SatOthComm_23"], raw["OtherComm_23"]).to_string())

    print("\n== D9 month component is 96 exactly when the year component is 3 or more")
    for year, month in (("SESPLANYR", "SESPLANMO"), ("K4Q37", "SPCSERVMO")):
        valid_year = raw[year].between(0, 16)
        print(f"  {month}: 96 equals ({year} >= 3):", bool(((raw[month] == 96) == (valid_year & (raw[year] >= 3))).all()))

    print("\n== D8 value 0 meaning 'not applicable' in derived indicators")
    zeros = {name: int((raw[name] == 0).sum()) for name in ZERO_IS_NOT_APPLICABLE}
    print(" ", zeros)
    _, structural, _ = status_frames(raw, features)
    cells = structural.size
    base = int(structural.to_numpy().sum())
    extra = sum(zeros.values())
    print(f"  structural share {base / cells:.2%} -> {(base + extra) / cells:.2%} when these {extra} cells are counted")

    print("\n== D10 poverty-ratio implicates")
    implicates = raw[[f"FPL_I{i}" for i in range(1, 7)]]
    differs = implicates.std(axis=1) > 0
    print(f"  rows where the six implicates differ: {int(differs.sum())} ({differs.mean():.2%}); FPL_IF == 1: {int((raw['FPL_IF'] == 1).sum())}")

    print("\n== code 96 among draft features (measurement columns excluded)")
    skip = {"BIRTHWT_OZ_S", *implicates.columns}
    count = (raw[[c for c in features if c not in skip]] == 96).sum()
    print(" ", count[count > 0].sort_values(ascending=False).to_dict())

    print("\n== D11 observed value sets")
    for name in ("DentCare_23", "SpSerAge_23", "SpEdAge_23", "ACEct_23", "CSHCNComplex_23", "mhneeds_23", "frustrated_23", "FamResilience_23"):
        print(f"  {name}: {raw[name].value_counts().sort_index().to_dict()}")


if __name__ == "__main__":
    main()
