# NSCH preprocessing for RQ2 + E3 (draft)

> **Archive, 25 December 2026.** This document describes the draft preprocessing of the original extract (1,978 × 811). The project now uses `nsch_2023_ml_ready_strict.csv`; see [README.md](README.md) and [contract/DECISIONS.md](contract/DECISIONS.md). `flourish/` and `contract/` replace the feature set, folds, and strategies below. Do not use `data/processed/folds.csv` for new work: it covers the 1,978 rows of the original extract.

**Current agreed steps:** exact duplicate columns have been removed, and the
special-code conversion below has been applied to a separate interim copy.
Use `data/interim/nsch_2023_unique_columns.csv` for the unchanged joint review
and `data/interim/nsch_2023_special_codes_na.csv` for code-normalised input.
The 619-feature exclusion list and three strategy implementations remain an
earlier working draft; the team has not approved them as the final analysis policy.

The raw source is `data/raw/nsch_2023_ml_ready_full.csv` (SHA-256
`2d8de6763029f053e8625bbd7770e3d8a5f389bd0a58de0b87e836b1cb838448`).
The script does not alter `flourishing_all4` or the raw CSV.

## Run

```powershell
uv venv .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe special_code_policy.py
# The next command additionally applies the draft feature-selection policy:
.venv\Scripts\python.exe nsch_preprocess.py
```

This creates `data/processed/column_decisions.csv`, `prepared_with_missing.csv`,
`folds.csv`, and `audit.json`. The prepared CSV contains missing markers **before**
imputation. Do not fit imputation on the whole CSV before cross-validation.

## Fixed feature policy

- Exclude the target, `child_id`, the eight named exclusions in the assignment,
  the 14 listed target-proximal derived fields, constant `YEAR`, and exact
  value duplicates in this extract. The first eligible column in source order
  represents each exact duplicate group.
- Quarantine `ASDDrType_23`: in the supplied data, its categories 3, 4, 5
  and 99 occur only with target 0. This is inconsistent with its stated role
  as a doctor-type indicator and requires source review.
- The current candidate set has 619 features. It is frozen across all three
  strategies. `column_decisions.csv` records every choice.

## Special values

The user-selected policy maps `9990`, `995`, `90`, and `95` to NA as
**structural/non-applicable codes**, and `999`, `9999`, `99`, and `96` to NA as
**missing codes**. The code also maps pre-existing blank text to NA. Both
groups are absent as literal values from model input; separate counts remain
in `data/interim/special_code_decisions.csv`. There is no global numeric
replacement: genuine measurement values in the official ranges for `HEIGHT`,
`WEIGHT`, `BIRTHWT_OZ_S`, and `FPL_I1`–`FPL_I6` are kept. `child_id` is
preserved as an identifier and `FWC` as a numeric survey weight; neither is
a model feature.

Run `.venv\Scripts\python.exe special_code_policy.py` to reproduce the
separate 641-column interim extract and audit. It uses only the project CSV
and the official question-list ranges; no auxiliary Stata file is read.
`prepare_dataset(raw)` now uses the same column-aware conversion before any
fold-specific imputation. The three strategies handle the resulting NA values
inside training folds. The status of a converted cell (structural or missing)
is documented in the audit, but no code value or status indicator is passed
as a predictor by this policy.

## RQ2 strategies and E3

Call `prepare_dataset(raw)` once for the fixed features, then build a **new**
`make_preprocessor(X, strategy, missing_indicators=False)` inside each model
pipeline and each training fold. Strategies:

| Name | Continuous missing values | Categorical missing values | Encoding and scaling |
| --- | --- | --- | --- |
| `median_mode` | Median | Most frequent | One-hot; standard scale |
| `mean_constant` | Mean | Explicit `MISSING` category | One-hot; standard scale |
| `knn_mode` | KNN, five neighbours | Most frequent | One-hot; standard scale |

Use the same five folds from `folds.csv` for every strategy. For E3, keep
`child_id` only as a row key, collect held-out predictions for the same
classifier under all three strategies, and identify children misclassified
under all three. Cluster those shared errors and describe their profiles.
Do not fit clustering on the target or use held-out labels in preprocessing.
The optional `missing_indicators` argument remains in the draft code from
the previous E1 plan; it is not part of the selected E3 comparison.

Example:

```python
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from nsch_preprocess import prepare_dataset, make_preprocessor

raw = pd.read_csv("data/raw/nsch_2023_ml_ready_full.csv", low_memory=False)
X, y, decisions = prepare_dataset(raw)
model = Pipeline([
    ("preprocess", make_preprocessor(X, "median_mode", missing_indicators=False)),
    ("classifier", LogisticRegression(max_iter=2000)),
])
# Fit `model` only on the training rows of a fold.
```

The 2023 [Census variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf)
describes source variables and response options. The
[DRC codebooks page](https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks)
documents its derived indicators. The course brief takes precedence for the
target and required exclusions.
