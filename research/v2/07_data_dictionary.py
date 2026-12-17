"""V2-7. Data dictionary for the 155 columns of the revised dataset.

Labels come from two places and the source is recorded per row:
  drc_codebook_2023  - research/v2/web/codebook_2023_notes.md (CAHMI/DRC 2023 SPSS codebook v1.1,
                       read on 2026-12-17; derived indicators)
  census_variable_list - data/interim/column_inventory_641.csv and observed_value_meanings.csv
                       (team inventory built from the Census 2023 topical / screener variable lists)
Writes research/v2/out/07_data_dictionary.csv.
"""

from __future__ import annotations

import re

import pandas as pd

from data import DESIGN, IDENTIFIER, OUT, RESEARCH, ROOT, TARGET, load_raw

ROLE_NOTE = {
    IDENTIFIER: ("identifier", "Row identifier assigned by the dataset authors", ""),
    TARGET: ("target", "1 if K6Q71_R, K7Q84_R, K7Q85_R and K7Q82_R are all Always or Usually; else 0", "0 Not flourishing; 1 Flourishing"),
    "FWC": ("excluded_design", "Child survey weight", ""),
    "STRATUM": ("excluded_design", "Sampling stratum", ""),
    "FIPSST": ("excluded_design", "State FIPS code", ""),
}


def codebook_rows() -> dict[str, dict[str, str]]:
    rows = {}
    text = (RESEARCH / "v2" / "web" / "codebook_2023_notes.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        match = re.match(r"\| `([A-Za-z0-9_]+)` \|", line)
        if not match:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) < 6:
            continue
        rows[match.group(1)] = {"label": cells[1].strip('"'), "derivation": cells[2], "codes": cells[3]}
    return rows


def main() -> None:
    raw = load_raw()
    profile = pd.read_csv(OUT / "01_feature_profile.csv").set_index("column")
    inventory = pd.read_csv(ROOT / "data/interim/column_inventory_641.csv").set_index("column")
    meanings = pd.read_csv(ROOT / "data/interim/observed_value_meanings.csv")
    meanings = meanings[~meanings.observed_value.isin([90, 95, 96, 99]) & meanings.meaning.notna()]
    book = codebook_rows()
    blocks = pd.read_csv(OUT / "05_feature_blocks.csv")
    block_of = {m: row.best_feature for row in blocks.itertuples() for m in row.members.split()}

    records = []
    for name in raw.columns:
        record = {"column": name, "file_position": raw.columns.get_loc(name)}
        if name in ROLE_NOTE:
            role, label, codes = ROLE_NOTE[name]
            record.update(role=role, label=label, value_codes=codes, label_source="assignment brief / dataset README")
        else:
            record["role"] = "candidate_predictor"
            if name in book:
                record.update(label=book[name]["label"], derivation=book[name]["derivation"],
                              value_codes=book[name]["codes"], label_source="drc_codebook_2023")
            else:
                part = meanings[meanings.column == name]
                description = inventory.description.get(name, "")
                record.update(label=description if isinstance(description, str) else "",
                              value_codes="; ".join(f"{int(v)} {m}" for v, m in zip(part.observed_value, part.meaning)),
                              label_source="census_variable_list" if len(part) else "not_found")
            p = profile.loc[name]
            record.update(proposed_type=p.proposed_type, valid_levels=p.valid_levels, pct_skip=p.pct_skip,
                          pct_nonresponse=p.pct_nonresponse, single_feature_auc=p.single_feature_auc,
                          identical_to=p.identical_to if isinstance(p.identical_to, str) else "",
                          coarsening_of=p.coarsening_of if isinstance(p.coarsening_of, str) else "",
                          block_leader=block_of.get(name, block_of.get(p.identical_to, "")))
        record["observed_values"] = " ".join(map(str, sorted(raw[name].unique().tolist()))) if raw[name].nunique() <= 25 else f"{raw[name].nunique()} distinct"
        records.append(record)
    table = pd.DataFrame(records)
    table.to_csv(OUT / "07_data_dictionary.csv", index=False, encoding="utf-8-sig")
    print(table.label_source.value_counts().to_string())
    missing = table[(table.role == "candidate_predictor") & ((table.label.fillna("") == "") | (table.value_codes.fillna("") == ""))]
    print(f"\npredictors without a label or without value codes: {len(missing)}")
    print(missing[["column", "label", "value_codes", "label_source"]].to_string(index=False))


if __name__ == "__main__":
    main()
