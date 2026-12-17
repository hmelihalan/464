"""R2-R4. Per-feature profile: measurement type, form coverage, code structure, redundancy.

Output research/out/02_feature_profile.csv has one row per draft feature (619)
and is the proposed starting point for a reviewed type map. Types marked
`needs_codebook` come from derived indicators whose value labels are not in
the Census variable lists.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

from common import OUT, ROOT, load_raw, status_frames, team_feature_set

MEASUREMENT = {"HEIGHT", "WEIGHT", "A1_AGE", "A2_AGE", "BIRTHWT_OZ_S", "SC_AGE_YEARS", "BIRTH_YR",
               *{f"FPL_I{i}" for i in range(1, 7)}}
ORDINAL_WORDS = re.compile(
    r"always|usually|sometimes|never|rarely|excellent|very good|fair|poor|agree|"
    r"all of the time|none of the time|mild|moderate|severe|very well|not well|"
    r"\bdays?\b|\bhours?\b|times|visits?|percentile|very much|not at all|a great deal|"
    r"difficulty|satisfied|less than|more than|up to|minutes|\$|mostly|often|generation|"
    r"low birth weight|afford|insured all", re.I)
OFF_SCALE = re.compile(r"don't know|does not need|did not need|does not have any|not enrolled|"
                       r"does not give grades|did not see|cannot|only one primary", re.I)
COUNT_NAME = re.compile(r"(ct|cnt|count|num\d?)(_23)?$|^cntdiff$|^TOTKIDS|^ACE\d?ct|domains_23$", re.I)


def infer_type(name: str, n_levels: int, labels: list[str], evidence: str, numeric_range: bool) -> tuple[str, str]:
    if name in MEASUREMENT:
        return "continuous", ""
    if numeric_range:
        return "count", "official numeric range; team draft one-hot encodes it"
    if n_levels <= 1:
        return "constant", "single valid level after code removal"
    if n_levels == 2:
        return "binary", ""
    text = " | ".join(labels)
    if evidence == "official_answer_option":
        if ORDINAL_WORDS.search(text):
            note = "has an off-scale level" if OFF_SCALE.search(text) else ""
            return "ordinal", note
        return "nominal", ""
    if COUNT_NAME.search(name):
        return "ordinal", "needs_codebook; typed as count by name"
    return "nominal", "needs_codebook"


def main() -> None:
    raw = load_raw()
    features, y, _ = team_feature_set(raw)
    values, structural, missing = status_frames(raw, features)
    form = raw["FORMTYPE"]
    meanings = pd.read_csv(ROOT / "data/interim/observed_value_meanings.csv")
    meanings = meanings[meanings.cleaning_action.isin(["keep", "review", "keep_valid_numeric"])]
    numeric_fields = set(pd.read_csv(ROOT / "data/interim/numeric_field_meanings.csv")
                         .query("kind == 'numeric range'").column)
    inventory = pd.read_csv(ROOT / "data/interim/column_inventory_641.csv").set_index("column")

    rows = []
    for name in features:
        part = meanings[meanings.column == name]
        labels = [str(m) if isinstance(m, str) else "" for m in part.meaning.tolist()]
        evidence = part.evidence.mode().iat[0] if len(part) else "none"
        n_levels = int(values[name].nunique())
        kind, note = infer_type(name, n_levels, labels, evidence, name in numeric_fields)
        asked = [f"T{code}" for code in (1, 2, 3)
                 if not structural.loc[form == code, name].all()]
        rows.append({
            "column": name, "domain": inventory.domain.get(name, ""),
            "description": inventory.description.get(name, ""),
            "label_source": evidence, "proposed_type": kind, "type_note": note,
            "team_role": "continuous" if kind == "continuous" or name in {"BREASTFEDEND_MO_S"} else "categorical",
            "valid_levels": n_levels, "asked_forms": " ".join(asked),
            "pct_structural": round(100 * structural[name].mean(), 2),
            "pct_nonresponse": round(100 * missing[name].mean(), 2),
            "pct_valid": round(100 * values[name].notna().mean(), 2),
            "labels": " | ".join(f"{int(v)}={m}" for v, m in zip(part.observed_value, labels))[:300]
            if len(part) <= 12 else f"<{len(part)} values>",
        })
    profile = pd.DataFrame(rows)

    # Redundancy: B is a function of A when every raw level of A maps to one level of B.
    # Raw codes are used (special codes included) so "not asked" patterns count as information.
    codes = {name: pd.factorize(raw[name].astype("string").str.strip())[0] for name in features}
    n_levels_raw = {name: int(codes[name].max()) + 1 for name in features}
    small = [name for name in features if 2 <= n_levels_raw[name] <= 20]
    determined_by: dict[str, list[str]] = {name: [] for name in features}
    equivalent: dict[str, set[str]] = {name: set() for name in features}
    for a in small:
        ca = codes[a].astype(np.int64) * 1000
        for b in small:
            if a == b or n_levels_raw[b] > n_levels_raw[a]:
                continue
            if len(np.unique(ca + codes[b])) == n_levels_raw[a]:
                if n_levels_raw[a] == n_levels_raw[b]:
                    equivalent[a].add(b); equivalent[b].add(a)
                else:
                    determined_by[b].append(a)
    profile["recoded_copy_of"] = profile.column.map(lambda c: " ".join(sorted(equivalent[c])))
    profile["function_of"] = profile.column.map(lambda c: " ".join(determined_by[c][:6]))
    profile.to_csv(OUT / "02_feature_profile.csv", index=False, encoding="utf-8-sig")

    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 80)
    print("== proposed type x label source"); print(pd.crosstab(profile.proposed_type, profile.label_source))
    print("\n== type notes"); print(profile.type_note.value_counts().to_string())
    print("\n== asked_forms"); print(profile.asked_forms.value_counts().to_string())
    print("\n== structural share buckets (features)")
    print(pd.cut(profile.pct_structural, [-1, 0, 10, 30, 50, 70, 90, 100]).value_counts().sort_index().to_string())
    print("\n== nonresponse share buckets (features)")
    print(pd.cut(profile.pct_nonresponse, [-1, 0, 1, 2, 5, 10, 100]).value_counts().sort_index().to_string())
    cells = values.size
    print(f"\ncells: structural {structural.to_numpy().sum()/cells:.3%}, nonresponse {missing.to_numpy().sum()/cells:.3%}")
    eq = profile[profile.recoded_copy_of != ""]
    print(f"\n== recoded copies: {len(eq)} features in equivalence pairs/groups")
    print(eq[["column", "recoded_copy_of", "valid_levels"]].to_string(index=False))
    fn = profile[profile.function_of != ""]
    print(f"\n== features that are a deterministic coarsening of another feature: {len(fn)}")
    print(fn[["column", "function_of"]].head(80).to_string(index=False))
    print("\n== constant after code removal"); print(profile[profile.proposed_type == "constant"][["column", "pct_structural", "pct_nonresponse"]].to_string(index=False))
    print("\n== count-typed (numeric range) columns that the team draft one-hot encodes")
    print(profile[profile.proposed_type == "count"][["column", "description", "valid_levels", "pct_structural"]].to_string(index=False))


if __name__ == "__main__":
    main()
