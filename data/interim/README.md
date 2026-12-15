# Stage 1: exact duplicate columns

`nsch_2023_unique_columns.csv` contains the same 1,978 children and the same
cell values as the raw CSV for every retained column. Of 811 original columns,
170 were removed because another earlier column had exactly the same value
in every row. The first column in source order was kept. No target, missing
code, type, leakage, or feature-selection decision was applied at this stage.

`exact_duplicate_columns.csv` maps every removed column to the column kept.
`deduplication_summary.json` contains the source and output hashes. Run
`python deduplicate_columns.py` from the project root to reproduce the files.

Identical values in this extract do not prove two fields always have the same
meaning. Review the mapping before using the reduced file in the final paper.

## Stage 2: special codes as NA, with numeric exceptions

`nsch_2023_special_codes_na.csv` keeps the same 1,978 children and 641 columns.
The user-selected policy converts structural codes `90`, `95`, `995`, `9990`
and missing codes `96`, `99`, `999`, `9999` to blank/NA. The code group is
retained in `special_code_decisions.csv` as a per-column audit. Genuine
measurements within the official ranges of `HEIGHT`, `WEIGHT`,
`BIRTHWT_OZ_S`, and `FPL_I1`–`FPL_I6` remain numeric; `child_id` is not
recoded. The target is unchanged. Neither the original CSV nor the stage-1
file is overwritten.

This stage has 241,819 structural-code cells and 16,179 missing-code cells
converted to NA, plus 74 original blank-text cells. It preserves 148
special-looking but valid numeric measurements. `special_code_policy_summary.json`
records these counts. Run `python special_code_policy.py` from the project root
to reproduce the result. This stage does not fit imputation or train a model.
