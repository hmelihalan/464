# CENG 464 · NSCH 2023 flourishing project

This repository contains the team's exploratory data audit and preprocessing code for the CENG 464 project. The working question is **RQ2**, with **E3** (profiling cases misclassified by all compared strategies). Modeling and E3 analysis have not yet been completed. The work is split into three tracks that share the frozen decisions in [contract/DECISIONS.md](contract/DECISIONS.md) and the code in `flourish/`; the team plan is [docs/EKIP_CALISMA_PLANI.md](docs/EKIP_CALISMA_PLANI.md).

## Dataset status

All work uses `nsch_2023_ml_ready_strict.csv`: **32,934 rows and 155 columns**. Put the supplied strict CSV at `data/raw/nsch_2023_ml_ready_strict.csv` locally. It is excluded from Git. Run `python map_strict_values.py` to create a fresh observed-value mapping under `data/strict_2023/`.

The original extract, `data/raw/nsch_2023_ml_ready_full.csv` (1,978 rows and 811 columns), is kept for traceability only. Its audit outputs under `data/interim/` and `outputs/` are no longer tracked; `git show ff259e3:<path>` still reads them. Do not combine results from the two extracts. A `child_id` value is an extract-specific row index; it cannot be used to join the two files.

The strict file is the final, deliberately reduced dataset. Work only with the columns it contains; do not add removed columns back from the original extract. It is byte-identical to the published [NSCH-CuratedDataSet](https://github.com/miguelarcosa/NSCH-CuratedDataSet) file (SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`).

- **Rows:** 32,934 children aged 6–17 with valid answers to all four target items. The 0–5 age group is therefore absent. Form code `90` does not occur, because no column limited to one age form was kept.
- **Target:** `flourishing_all4` is 1 when `K6Q71_R`, `K7Q84_R`, `K7Q85_R`, and `K7Q82_R` are all Always or Usually, otherwise 0. This is the rule in the dataset authors' `01_prepare_dataset.py`. The four items were removed from the file, so `check_strict_extract.py` tests the rule on the 1,415 rows that also occur in the original extract; all of them follow it.
- **Codes:** `map_strict_values.py` gives every observed code a meaning with a source: the Census question lists for raw questions, and `references/strict_2023_code_meanings.csv` for derived indicators, technical fields, and the special codes `95` and `99`.

Three points that the mapping left open are settled in [contract/DECISIONS.md](contract/DECISIONS.md):

1. **Strategies.** `flourish/strategies.py` defines S0–S3. They replace the three strategies in `nsch_preprocess.py`: the strict file has no column from its `CONTINUOUS` list, so `median_mode` and `knn_mode` produce identical output (0 differing cells over five folds).
2. **`ASDDrType_23`.** It is excluded because 95.5% of its values are NA. Code `96` means "Never told that child has ASD" (31,242 rows) and counts as NA. The earlier leakage reason holds only for the original extract, where codes 3, 4, 5, and 99 occurred only with target 0; in the strict file 10.5–48.2% of the rows with each of these codes have target 1.
3. **"Not applicable" zeros.** Ten derived indicators use `0` for "not applicable" and the codebook declares that value missing; `CareCoor_23` is an exact copy of two of them. The zero becomes NA in the nine of these eleven columns that are features. `CSHCNtype_23` also uses `0` for children without special health care needs, but the codebook treats it as a regular category, so it stays.

## Where to start

| File | Purpose |
| --- | --- |
| [docs/EKIP_CALISMA_PLANI.md](docs/EKIP_CALISMA_PLANI.md) | Team plan: tracks, tasks, output tables, and acceptance criteria (Turkish) |
| [contract/DECISIONS.md](contract/DECISIONS.md) | Frozen decisions, setup, and usage notes for the tracks (Turkish) |
| `contract/*.csv` | Frozen feature manifest, fold assignment, and English column labels |
| `flourish/` | Shared code: data loading, strategies S0–S3, metrics, out-of-fold predictions, validator, and plot style |
| `build_strict_feature_manifest.py`, `prepare_strict_selected.py` | Build the feature manifest and a local copy of the selected columns; see [the review](data/strict_2023/FEATURE_MANIFEST_REVIEW_TR.md) (Turkish) |
| `map_strict_values.py` | Strict extract's code-to-answer mapping from the official 2023 question lists and codebook |
| `references/strict_2023_column_descriptions.csv` | Column descriptions read by `map_strict_values.py`, taken from the original extract's column inventory |
| `references/strict_2023_code_meanings.csv` | Meanings of strict-extract codes that `map_strict_values.py` does not read from the Census question lists, with source document and PDF page |
| `check_strict_extract.py` | Reproduces the target rule check, the strategy comparison, and the `ASDDrType_23` figures on the strict extract |
| [DATASET_GUIDE.md](DATASET_GUIDE.md), [FORM_SKIP_INTEGRITY.md](FORM_SKIP_INTEGRITY.md), [PREPROCESSING.md](PREPROCESSING.md) | Archive: audits and draft preprocessing of the original extract |

## Local setup

Use Python 3.11. `requirements-lock.txt` pins the library versions of the contract. From the repository root:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m flourish.validate --contract
```

Tests that need the strict CSV are skipped when it is absent. Use `python -m pytest`; plain `pytest` does not find the modules in the repository root.

To reproduce the two transformations of the **original** extract:

```powershell
.venv\Scripts\python.exe deduplicate_columns.py
.venv\Scripts\python.exe special_code_policy.py
```

`nsch_preprocess.py` contains a draft feature policy and three imputation strategies for the original 811-column extract. Do not use it for new experiments; use `flourish/`, which fits imputation, encoding, and scaling inside each cross-validation training fold.

## Working rules for contributors

1. Keep each dataset version and its derived outputs separate. Record the source filename, hash, row count, column count, and target distribution in every experiment.
2. Do not use `child_id`, survey weight `FWC`, `STRATUM`, or `FIPSST` as model features. Exclude target components and their exact copies. The assignment and [DATASET_GUIDE.md](DATASET_GUIDE.md) list the named target components for the original extract.
3. Treat `90`, `95`, `995`, and `9990` as structural codes and `96`, `99`, `999`, and `9999` as missing codes only after checking column meaning. `special_code_policy.py` preserves legitimate numeric values in specified measurement fields. For the strict extract, use the meanings produced by `map_strict_values.py`.
4. Make preprocessing, feature selection, and model fitting reproducible within the same folds for every RQ2 strategy. E3 should use held-out predictions for the same records across strategies. `flourish.oof.oof_predict` does this with the folds in `contract/folds_seed464.csv`.
5. Open a branch and pull request for changes. Update documentation when the canonical dataset or a preprocessing decision changes.

The [2023 NSCH topical variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf) and [screener variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf) are reference material for source variable meanings. Derived indicators (`_23` suffix) are defined in the 2023 SPSS codebook, version 1.1, on the [DRC codebooks page](https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks). Use the SPSS edition: the Stata edition numbers some indicators differently (for example, `MedRisk2more_23` is reversed), and the data follow the SPSS codes. The PDF files in `references/` are copies used by the audit scripts.
