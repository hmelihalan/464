# CENG 464 · NSCH 2023 flourishing project

This repository contains the team's exploratory data audit and preprocessing code for the CENG 464 project. The working question is **RQ2**, with **E3** (profiling cases misclassified by all compared strategies). Modeling and E3 analysis have not yet been completed.

## Dataset status

The files currently tracked under `data/` describe the original `nsch_2023_ml_ready_full.csv` extract: **1,978 rows and 811 columns**. Its exact duplicate column audit produced 641 retained columns. The interim special code conversion is a separate copy; the original CSV is preserved. These are now historical audits.

The team now uses `nsch_2023_ml_ready_strict.csv` for new work. Put the supplied strict CSV at `data/raw/nsch_2023_ml_ready_strict.csv` locally. It is excluded from Git. Run `python map_strict_values.py` to create a fresh observed-value mapping under `data/strict_2023/`. Do not combine results from the two extracts.

The strict file is the final, deliberately reduced dataset. Work only with the columns it contains; do not add removed columns back from the original extract. It is byte-identical to the published [NSCH-CuratedDataSet](https://github.com/miguelarcosa/NSCH-CuratedDataSet) file (SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`).

- **Rows:** 32,934 children aged 6–17 with valid answers to all four target items. The 0–5 age group is therefore absent. Form code `90` does not occur, because no column limited to one age form was kept.
- **Target:** `flourishing_all4` is 1 when `K6Q71_R`, `K7Q84_R`, `K7Q85_R`, and `K7Q82_R` are all Always or Usually, otherwise 0. This is the rule in the dataset authors' `01_prepare_dataset.py`. The four items were removed from the file, so `check_strict_extract.py` tests the rule on the 1,415 rows that also occur in the original extract; all of them follow it.
- **Codes:** `map_strict_values.py` gives every observed code a meaning with a source: the Census question lists for raw questions, and `references/strict_2023_code_meanings.csv` for derived indicators, technical fields, and the special codes `95` and `99`.

The following points are open and need a team decision. The mapping and preprocessing code does not settle them:

1. **Strategies.** The strict file has no column from the `CONTINUOUS` list, so `median_mode` and `knn_mode` in `nsch_preprocess.py` produce identical output (0 differing cells over five folds).
2. **`ASDDrType_23`.** It was quarantined because codes 3, 4, 5, and 99 occurred only with target 0 in the original extract. In the strict file 10.5–48.2% of the rows with each of these codes have target 1. Code `96` means "Never told that child has ASD" (31,242 rows), while the special-code policy treats `96` as missing.
3. **"Not applicable" zeros.** Ten derived indicators use `0` for "not applicable" and the codebook declares that value missing; `CareCoor_23` is an exact copy of two of them. The mapping marks these eleven `review`. Preprocessing currently keeps the zero as an ordinary category, while the skip code `95` becomes NA. `CSHCNtype_23` also uses `0` for children without special health care needs, but the codebook treats it as a regular category.

## Where to start

| File | Purpose |
| --- | --- |
| [DATASET_GUIDE.md](DATASET_GUIDE.md) | Original extract, column groups, question codes, and known caveats |
| [FORM_SKIP_INTEGRITY.md](FORM_SKIP_INTEGRITY.md) | Age, form, and skip consistency checks on the original extract |
| [PREPROCESSING.md](PREPROCESSING.md) | Agreed special value policy and draft RQ2 preprocessing design |
| `data/interim/README.md` | Provenance of the original extract's interim CSV files |
| `data/interim/observed_value_meanings.csv` | Observed value meanings and verification status for the original extract |
| `outputs/value_meanings/NSCH_2023_kod_anlamlari.xlsx` | Human readable value code workbook for the original extract |
| `map_strict_values.py` | New extract's code-to-answer mapping from the official 2023 question lists and codebook |
| `references/strict_2023_code_meanings.csv` | Meanings of strict-extract codes that `map_strict_values.py` does not read from the Census question lists, with source document and PDF page |
| `check_strict_extract.py` | Reproduces the target rule check, the strategy comparison, and the `ASDDrType_23` figures on the strict extract |

The original extract's source is `data/raw/nsch_2023_ml_ready_full.csv`. Its SHA-256 hash is recorded in [PREPROCESSING.md](PREPROCESSING.md). A `child_id` value is an extract-specific row index; it cannot be used to join the two files.

## Local setup

Python 3.11 or newer is recommended. From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest tests
```

`pytest` is needed only for the last command and can be installed separately with `python -m pip install pytest` if it is not already available. The committed interim data and audit tables can be inspected without rerunning scripts.

To reproduce the two agreed transformations for the **original** extract:

```powershell
.venv\Scripts\python.exe deduplicate_columns.py
.venv\Scripts\python.exe special_code_policy.py
```

`nsch_preprocess.py` contains a draft feature policy and three imputation strategies. Its feature list and exclusions were designed against the original 811-column extract. Review and update them before training on the strict extract. Fit imputation and encoding inside each cross-validation training fold.

## Working rules for contributors

1. Keep each dataset version and its derived outputs separate. Record the source filename, hash, row count, column count, and target distribution in every experiment.
2. Do not use `child_id`, survey weight `FWC`, `STRATUM`, or `FIPSST` as model features. Exclude target components and their exact copies. The assignment and [DATASET_GUIDE.md](DATASET_GUIDE.md) list the named target components for the original extract.
3. Treat `90`, `95`, `995`, and `9990` as structural codes and `96`, `99`, `999`, and `9999` as missing codes only after checking column meaning. `special_code_policy.py` preserves legitimate numeric values in specified measurement fields. For the strict extract, use the meanings produced by `map_strict_values.py`.
4. Make preprocessing, feature selection, and model fitting reproducible within the same folds for every RQ2 strategy. E3 should use held-out predictions for the same records across strategies.
5. Open a branch and pull request for changes. Update documentation when the canonical dataset or a preprocessing decision changes.

The [2023 NSCH topical variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf) and [screener variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf) are reference material for source variable meanings. Derived indicators (`_23` suffix) are defined in the 2023 SPSS codebook, version 1.1, on the [DRC codebooks page](https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks). Use the SPSS edition: the Stata edition numbers some indicators differently (for example, `MedRisk2more_23` is reversed), and the data follow the SPSS codes. The PDF files in `references/` are copies used by the audit scripts.
