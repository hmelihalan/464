# CENG 464: Melih's deliverables

This branch holds the report, presentation, and the work on classification (Track B) and on clustering and extension E3 (Track C). It was taken from `main` at `ffa3b4f`. `Data.xlsx`, Track A, and the full `Python Files.zip` are not on this branch.

| Folder | Content |
| --- | --- |
| `report/` | `5_CorpusOre - CENG464 Project - Report.docx` and `5_CorpusOre - CENG464 Project - Report.pdf` with the completed AI Usage Declaration, ready for submission |
| `presentation/` | `5_CorpusOre - CENG464 Project - Presentation.pptx` and `5_CorpusOre - CENG464 Project - Presentation.pdf` (revised 25-slide presentation following the course presentation guide, using the required submission filenames) |
| `track_b_classification/` | Classification: code, results, figures and report sections |
| `track_c_clustering/` | Clustering and E3: code, results, figures and report sections |

The other files are shared by the team. They are here only because the code of the two tracks needs them:

- `contract/` and `flourish/`: fixed decisions, folds, preprocessing strategies, metrics and the validator
- `build_strict_feature_manifest.py`, `special_code_policy.py`, `map_strict_values.py`, `build_value_meanings.py`, `audit_k_questions.py` and `references/`: feature list and answer texts

## How to run

Use Python 3.11 and put `nsch_2023_ml_ready_strict.csv` in `data/raw/`. The file is not in Git.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe -m flourish.validate --track b
.venv\Scripts\python.exe -m flourish.validate --track c
```

The README in each track folder explains how to repeat the runs. Some links in these files lead to documents that are only on `main`.
