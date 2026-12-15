"""Audit project CSV against 2023 NSCH form and explicit skip rules.

Uses only the supplied project CSV and the Census variable-list PDFs. No DTA.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pandas as pd

from audit_k_questions import SCREENER, TOPICAL, pdf_text, section_for


RAW = Path("data/raw/nsch_2023_ml_ready_full.csv")
UNIQUE = Path("data/interim/nsch_2023_unique_columns.csv")
INVENTORY = Path("data/interim/column_inventory_641.csv")
OUT = Path("data/interim")
FORM_SCOPE = {"T1": {1}, "T2 T3": {2, 3}, "T3": {3}}
MISSING_LITERAL = {".L": 95, ".M": 99, ".N": 90, ".D": 96}


def source_name(name: str) -> str:
    if name.startswith("C_"):
        return "SC_" + name[2:]
    return name


def evaluate_atom(raw: pd.DataFrame, atom: str) -> pd.Series:
    atom = atom.strip()
    match = re.fullmatch(r"([A-Z][A-Z0-9_]+)\s+in\s*\(([^)]+)\)", atom)
    if match:
        field = source_name(match.group(1))
        if field not in raw:
            raise KeyError(field)
        values = []
        for value in match.group(2).split(","):
            value = value.strip().upper()
            values.append(MISSING_LITERAL[value] if value in MISSING_LITERAL else float(value))
        return pd.to_numeric(raw[field], errors="coerce").isin(values)
    match = re.fullmatch(r"([A-Z][A-Z0-9_]+)\s*(=|>=|<=|>|<)\s*(\d+|\.[A-Z])", atom)
    if not match:
        raise ValueError(f"Unsupported skip atom: {atom}")
    field, operator, value = match.groups()
    field = source_name(field)
    if field not in raw:
        raise KeyError(field)
    right = MISSING_LITERAL[value.upper()] if value.upper() in MISSING_LITERAL else float(value)
    left = pd.to_numeric(raw[field], errors="coerce")
    return {"=": left.eq, ">=": left.ge, "<=": left.le,
            ">": left.gt, "<": left.lt}[operator](right).fillna(False)


def evaluate_rule(raw: pd.DataFrame, expression: str) -> pd.Series:
    result = pd.Series(False, index=raw.index)
    for clause in re.split(r"\s+or\s+", expression, flags=re.IGNORECASE):
        result |= evaluate_atom(raw, clause)
    return result


def main() -> None:
    raw = pd.read_csv(RAW, low_memory=False)
    data = pd.read_csv(UNIQUE, low_memory=False)
    inventory = pd.read_csv(INVENTORY).fillna({"questionnaire_form": "", "source_variable": ""})
    topical_text, topical_pages = pdf_text(TOPICAL)
    screener_text, screener_pages = pdf_text(SCREENER)
    age = raw.SC_AGE_YEARS
    expected_form = pd.Series(1, index=raw.index).mask(age.between(6, 11), 2).mask(age.ge(12), 3)
    age_form_errors = int(raw.FORMTYPE.ne(expected_form).sum())
    form_rows = []
    skip_rows = []
    derived_rows = []
    for item in inventory.itertuples():
        name, form = item.column, item.questionnaire_form
        if item.description_source not in {"Census topical", "Census screener"}:
            if name not in {"child_id", "flourishing_all4", "FWC", "STRATUM", "FIPSST", "YEAR"}:
                for code in (90, 95, 96):
                    mask = pd.to_numeric(data[name], errors="coerce").eq(code)
                    if not mask.any():
                        continue
                    complete_ages = [age for age in range(18)
                                     if mask[raw.SC_AGE_YEARS.eq(age)].all()]
                    mixed_ages = [age for age in range(18)
                                  if mask[raw.SC_AGE_YEARS.eq(age)].any()
                                  and not mask[raw.SC_AGE_YEARS.eq(age)].all()]
                    derived_rows.append({"column": name, "code": code,
                                         "count": int(mask.sum()),
                                         "complete_ages": ",".join(map(str, complete_ages)),
                                         "mixed_ages": ",".join(map(str, mixed_ages)),
                                         "pure_age_pattern": not mixed_ages})
            continue
        if form in FORM_SCOPE:
            expected_90 = ~raw.FORMTYPE.isin(FORM_SCOPE[form])
            actual_90 = data[name].eq(90)
            # Height and weight encode the T1 exclusion as 9990 instead.
            if name in {"HEIGHT", "WEIGHT"}:
                actual_90 = data[name].eq(9990)
            form_rows.append({
                "column": name, "form_scope": form,
                "outside_form_rows": int(expected_90.sum()),
                "90_or_9990_rows": int(actual_90.sum()),
                "false_ineligible_code": int((actual_90 & ~expected_90).sum()),
                "missing_ineligible_code": int((expected_90 & ~actual_90).sum()),
                "95_outside_form": int((data[name].eq(95) & expected_90).sum()),
                "99_outside_form": int((data[name].eq(99) & expected_90).sum()),
                "96_outside_form": int((data[name].eq(96) & expected_90).sum()),
            })
        if name in {"BIRTHWT_OZ_S"} or name.startswith("FPL_I"):
            continue
        if form == "S1":
            section, page = section_for(screener_text, item.source_variable, screener_pages)
        else:
            section, page = section_for(topical_text, item.source_variable, topical_pages)
        lines = re.findall(r"(?m)^.*?Skip if\s+([^\r\n]+)", section)
        if not lines:
            if name == "ENGAGECONCERN":
                fields = ["ENGAGE_FAST", "ENGAGE_INTEREST", "ENGAGE_PICKY",
                          "ENGAGE_BINGE", "ENGAGE_PURG", "ENGAGE_PILLS",
                          "ENGAGE_EXERCISE", "ENGAGE_NOEAT"]
                predicted = raw.FORMTYPE.isin([2, 3]) & ~raw[fields].eq(1).any(axis=1)
                rule = "Asked if any ENGAGE_* parent = 1; otherwise skipped"
                status = "Evaluated contextual questionnaire condition"
            elif name == "A2_EMPLOYED_R":
                predicted = raw.A2_RELATION.eq(8)
                rule = "A2_RELATION=8 (no Adult 2); inferred from related A2 fields"
                status = "Evaluated inferred family relation"
            else:
                if item.value_95 > 0:
                    skip_rows.append({"column": name, "form_scope": form, "rule": "",
                                      "status": "No explicit skip rule", "expected_skip": "",
                                      "skip_code": 95, "observed_skip": int(data[name].eq(95).sum()),
                                      "expected_not_skip": "", "skip_without_rule": "", "pdf_page": page})
                continue
            observed = data[name].eq(95)
            skip_rows.append({"column": name, "form_scope": form, "rule": rule,
                              "status": status, "expected_skip": int(predicted.sum()),
                              "skip_code": 95, "observed_skip": int(observed.sum()),
                              "expected_not_skip": int((predicted & ~observed).sum()),
                              "skip_without_rule": int((observed & ~predicted).sum()),
                              "pdf_page": page})
            continue
        expression = lines[-1].strip()
        try:
            predicted = evaluate_rule(raw, expression)
            if form in FORM_SCOPE:
                predicted &= raw.FORMTYPE.isin(FORM_SCOPE[form])
            skip_code = 995 if name == "A2_AGE" else 95
            observed = data[name].eq(skip_code)
            row = {"column": name, "form_scope": form, "rule": expression,
                   "status": "Evaluated", "expected_skip": int(predicted.sum()),
                   "skip_code": skip_code, "observed_skip": int(observed.sum()),
                   "expected_not_skip": int((predicted & ~observed).sum()),
                   "skip_without_rule": int((observed & ~predicted).sum()),
                   "pdf_page": page}
        except (KeyError, ValueError) as error:
            row = {"column": name, "form_scope": form, "rule": expression,
                   "status": f"Cannot evaluate: {error}", "expected_skip": "",
                   "skip_code": 95, "observed_skip": int(data[name].eq(95).sum()),
                   "expected_not_skip": "", "skip_without_rule": "", "pdf_page": page}
        skip_rows.append(row)
    for filename, rows in [("form_90_integrity.csv", form_rows),
                           ("skip_95_integrity.csv", skip_rows),
                           ("derived_age_code_integrity.csv", derived_rows)]:
        with (OUT / filename).open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    evaluated = [row for row in skip_rows if row["status"].startswith("Evaluated")]
    summary = {"rows": len(data), "age_form_errors": age_form_errors,
               "form_fields": len(form_rows),
               "form_cells_outside": sum(row["outside_form_rows"] for row in form_rows),
               "form_false_code": sum(row["false_ineligible_code"] for row in form_rows),
               "form_missing_code": sum(row["missing_ineligible_code"] for row in form_rows),
               "95_outside_form": sum(row["95_outside_form"] for row in form_rows),
               "99_outside_form": sum(row["99_outside_form"] for row in form_rows),
               "96_outside_form": sum(row["96_outside_form"] for row in form_rows),
               "skip_fields_with_95": sum(row["skip_code"] == 95 and row["observed_skip"] > 0 for row in skip_rows),
               "skip_fields_checked": len(skip_rows),
               "skip_rules_evaluated": len(evaluated),
               "skip_rules_explicit": sum(row["status"] == "Evaluated" for row in evaluated),
               "skip_rules_contextual_or_inferred": sum(row["status"] != "Evaluated" for row in evaluated),
               "skip_expected_not_code": sum(row["expected_not_skip"] for row in evaluated),
               "skip_code_without_rule": sum(row["skip_without_rule"] for row in evaluated),
               "skip_rules_no_explicit_rule": sum(row["status"] == "No explicit skip rule" for row in skip_rows),
               "skip_rules_cannot_evaluate": sum(row["status"].startswith("Cannot") for row in skip_rows),
               "derived_90_fields": sum(row["code"] == 90 for row in derived_rows),
               "derived_90_pure_age_fields": sum(row["code"] == 90 and row["pure_age_pattern"] for row in derived_rows),
               "derived_95_fields": sum(row["code"] == 95 for row in derived_rows),
               "derived_95_pure_age_fields": sum(row["code"] == 95 and row["pure_age_pattern"] for row in derived_rows)}
    (OUT / "form_skip_integrity_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print("Skip mismatches:", [row for row in evaluated if row["expected_not_skip"] or row["skip_without_rule"]][:25])
    print("Unevaluated:", [row for row in skip_rows if row["status"] != "Evaluated"])


if __name__ == "__main__":
    main()
