"""V2-6. Check the official 2023 DRC codebook rules against the revised data.

Rules were read in the CAHMI/DRC "2023 NSCH SPSS Codebook for Data Users" (v1.1)
and are reproduced here only as far as their source columns exist in the file.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from data import TARGET, feature_columns, load_raw

NOT_APPLICABLE_ZERO = ["DailyAct_23", "SpEdAge_23", "SpSerAge_23", "RaiseConc_23", "BestChoice_23",
                       "DiscussOpt_23", "DrCommR_23", "CareCoorR_23", "npmCareCoorR_23", "qualnum4_23"]


def check(label: str, predicted: pd.Series, actual: pd.Series, where: pd.Series | None = None) -> None:
    mask = pd.Series(True, index=actual.index) if where is None else where
    agree = int((predicted[mask] == actual[mask]).sum())
    print(f"{label}: {agree}/{int(mask.sum())} rows agree")


def main() -> None:
    raw = load_raw()
    r = raw
    valid = lambda *cols: ~r[list(cols)].isin([95, 96, 99]).any(axis=1)  # noqa: E731

    print("== recodes of a single source item")
    for derived, source, mapping in (
        ("DiffCare_23", "K8Q31", {5: 4}), ("bother_23", "K8Q32", {5: 4}), ("angry_23", "K8Q34", {5: 4}),
        ("ParCoping_23", "K8Q30", {4: 3}), ("ShareIdeas_23", "K8Q21", {4: 3}), ("hopeful_23", "HOPEFUL", {4: 3}),
        ("strengths_23", "STRENGTHS", {4: 3}), ("WrkToSolve_23", "WKTOSOLVE", {4: 3}), ("TalkAbout_23", "TALKABOUT", {4: 3}),
        ("frustrated_23", "C4Q04", {4: 3}), ("BedTime_23", "BEDTIME", {5: 4}),
        ("ChHlthSt_23", "K2Q01", {1: 1, 2: 1, 3: 2, 4: 3, 5: 3}), ("nomChHlthSt_23", "K2Q01", {1: 1, 2: 1, 3: 2, 4: 2, 5: 2}),
        ("TeethCond_23", "K2Q01_D", {1: 1, 2: 1, 3: 2, 4: 3, 5: 3}),
        ("Cond2more_23", "CondCnt_23", {0: 1, 1: 2, **{k: 3 for k in range(2, 25)}}),
        ("Diff2more_23", "cntdiff", {**{k: 2 for k in range(2, 13)}}),
        ("ACE2more_23", "ACEct_23", {0: 1, 1: 2, **{k: 3 for k in range(2, 11)}}),
        ("ACE2more6HH_23", "ACE6ctHH_23", {0: 1, 1: 2, **{k: 3 for k in range(2, 7)}}),
        ("MedRisk2more_23", "MedRiskct_23", {0: 1, 1: 2, 2: 3, 3: 3, 4: 3}),
        ("MedRisk1more_23", "MedRiskct_23", {0: 2, 1: 1, 2: 1, 3: 1, 4: 1}),
        ("SocRisk2more_23", "SocRiskct_23", {0: 1, 1: 2, 2: 3, 3: 3, 4: 3}),
        ("RelHlthRisk1more_23", "RelHlthRiskct_23", {0: 2, 1: 1, 2: 1, 3: 1, 4: 1}),
        ("FamResilience_23", "CtFamRes_23", {0: 1, 1: 1, 2: 2, 3: 2, 4: 3}),
        ("CSHCNComplex_23", "CSHCNtype_23", {0: 3, 1: 1, 2: 2, 3: 1, 4: 1}),
        ("qualnum4_23", "CSHCN_23", None),
    ):
        if mapping is None:
            check("qualnum4_23 = 0 exactly when CSHCN_23 = 2", (r.qualnum4_23 == 0), (r.CSHCN_23 == 2))
            continue
        check(f"{derived} from {source}", r[source].replace(mapping), r[derived])

    print("\n== composites")
    aggravated = ((r[["DiffCare_23", "bother_23", "angry_23"]] == 4).sum(axis=1) >= 1).map({True: 1, False: 2})
    check("ParAggrav_23 = 1 if any of the three items is usually/always", aggravated, r.ParAggrav_23, r.ParAggrav_23 != 99)
    family = r[["TalkAbout_23", "WrkToSolve_23", "strengths_23", "hopeful_23"]].isin([1, 2]).sum(axis=1)
    check("CtFamRes_23 = count of all/most of the time", family, r.CtFamRes_23, r.CtFamRes_23 != 99)
    domains = (r[["MedRisk1more_23", "SocRisk1more_23", "RelHlthRisk1more_23"]] == 1).sum(axis=1)
    check("WCRIdomains_23 = number of domains with 1+ risk", domains, r.WCRIdomains_23, r.WCRIdomains_23 != 99)
    mh = pd.Series(np.select([r.CSHCN_23 == 2, r.mhealth_23 == 2], [3, 2], 1), index=r.index)
    check("mhneeds_23 from CSHCN_23 and mhealth_23", mh, r.mhneeds_23)
    daily = r.HCABILITY.map({1: 0, 2: 1})
    check("DailyAct_23 for HCABILITY 1/2 (no condition / never)", daily, r.DailyAct_23, r.HCABILITY.isin([1, 2]))
    check("mhealth_23 = 1 implies SC_K2Q22 = 1", (r.SC_K2Q22 == 1), pd.Series(True, index=r.index), r.mhealth_23 == 1)
    check("SpEdAge_23 = 0 exactly when K6Q15 = 2", (r.SpEdAge_23 == 0), (r.K6Q15 == 2))
    check("SpSerAge_23 = 0 exactly when K4Q36 = 2", (r.SpSerAge_23 == 0), (r.K4Q36 == 2))
    check("ASDDrType_23 = 96 exactly when AutismInd_23 = 1 (never told)", (r.ASDDrType_23 == 96), (r.AutismInd_23 == 1))
    check("mother codes: MotherHSt_23 = 1 implies MotherMH_23 = 1", (r.MotherMH_23 == 1), pd.Series(True, index=r.index), r.MotherHSt_23 == 1)

    print("\n== value 0 that the codebook declares 'not applicable' (user-missing in SPSS)")
    features = feature_columns(raw)
    cells = len(raw) * len(features)
    total = 0
    for name in NOT_APPLICABLE_ZERO:
        n = int((r[name] == 0).sum()); total += n
        print(f"  {name}: {n} rows ({n / len(r):.1%}), target share {r.loc[r[name] == 0, TARGET].mean():.3f} vs {r.loc[r[name] != 0, TARGET].mean():.3f} elsewhere")
    codes = int(r[features].isin([95, 96]).to_numpy().sum())
    print(f"not-applicable zeros: {total} cells = {total / cells:.2%} of feature cells; with 95/96 skips {total + codes} = {(total + codes) / cells:.2%}; nonresponse {int((r[features] == 99).to_numpy().sum()) / cells:.2%}")
    print("same structural information also sits in regular levels, for example:",
          {"ADHDMed_23 = 3 (no current condition)": int((r.ADHDMed_23 == 3).sum()), "mhneeds_23 = 3 (non-CSHCN)": int((r.mhneeds_23 == 3).sum()),
           "ARRANGEHC = 6 (no weekly coordination needed)": int((r.ARRANGEHC == 6).sum()), "GRADES = 6 (school gives no grades)": int((r.GRADES == 6).sum()),
           "SchlMiss_23 = 6 (not enrolled)": int((r.SchlMiss_23 == 6).sum()), "HCABILITY = 1 (no health condition)": int((r.HCABILITY == 1).sum())})

    print("\n== sample accounting against the published counts")
    print(f"published completed topical interviews for ages 6-17: 33,638; rows in file: {len(r)} ({len(r) / 33638:.1%})")
    print(f"published unweighted share meeting all 3 DRC flourishing items: 59.7%; file target (4 items): {r[TARGET].mean():.1%}")


if __name__ == "__main__":
    main()
