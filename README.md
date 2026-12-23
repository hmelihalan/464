# CENG 464 · NSCH 2023 flourishing project

This repository contains the team's exploratory data audit and preprocessing code for the CENG 464 project. The working question is **RQ2**, with **E3** (profiling cases misclassified by all compared strategies). Modeling and E3 analysis have not yet been completed.

## Dataset status

The files currently tracked under `data/` describe the original `nsch_2023_ml_ready_full.csv` extract: **1,978 rows and 811 columns**. Its exact duplicate column audit produced 641 retained columns. The interim special code conversion is a separate copy; the original CSV is preserved. These are now historical audits.

The team now uses `nsch_2023_ml_ready_strict.csv` for new work. Put the supplied strict CSV at `data/raw/nsch_2023_ml_ready_strict.csv` locally. It is excluded from Git. Run `python map_strict_values.py` to create a fresh observed-value mapping under `data/strict_2023/`. Do not combine results from the two extracts. The target calculation in the strict file needs source confirmation.

## Where to start

| File | Purpose |
| --- | --- |
| [DATASET_GUIDE.md](DATASET_GUIDE.md) | Original extract, column groups, question codes, and known caveats |
| [FORM_SKIP_INTEGRITY.md](FORM_SKIP_INTEGRITY.md) | Age, form, and skip consistency checks on the original extract |
| [PREPROCESSING.md](PREPROCESSING.md) | Agreed special value policy and draft RQ2 preprocessing design |
| `data/interim/README.md` | Provenance of the original extract's interim CSV files |
| `data/interim/observed_value_meanings.csv` | Observed value meanings and verification status for the original extract |
| `outputs/value_meanings/NSCH_2023_kod_anlamlari.xlsx` | Human readable value code workbook for the original extract |
| `map_strict_values.py` | New extract's code-to-answer mapping from the official 2023 question lists |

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
3. Treat `90`, `95`, `995`, and `9990` as structural codes and `96`, `99`, `999`, and `9999` as missing codes only after checking column meaning. `special_code_policy.py` preserves legitimate numeric values in specified measurement fields. The new extract needs its own column-level audit.
4. Make preprocessing, feature selection, and model fitting reproducible within the same folds for every RQ2 strategy. E3 should use held-out predictions for the same records across strategies.
5. Open a branch and pull request for changes. Update documentation when the canonical dataset or a preprocessing decision changes.

The [2023 NSCH topical variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf) and [screener variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf) are reference material for source variable meanings. Files in `references/` are copies used by the audit scripts.
