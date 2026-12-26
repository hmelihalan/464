# Track B: classification, predictors and reliability

This folder compares 12 classifiers under the four preprocessing strategies S0-S3 (RQ2) and checks the best model by predictor, subgroup and prediction confidence. It uses the 131 features, the five folds and the strategies fixed in [contract/DECISIONS.md](../contract/DECISIONS.md). Tasks B1-B8 are described in [the team plan](../docs/EKIP_CALISMA_PLANI.md) (Turkish).

## Main results

All values come from held-out predictions. The positive class is `flourishing_all4 = 1`, which holds for 57.7% of the 32,934 children.

- **Best model:** logistic regression. Its CA under S1, S2 and S3 is practically equal, so we report S1, the first of them. CA 0.7806 ± 0.0057, F1 0.8198, precision 0.7785, recall 0.8659, GPS 0.7663, AUC 0.8539 (means over five folds). Always predicting the larger class gives a CA of 0.577.
- **Strategies:** S0 differs from the others. S1, S2 and S3 rank the classifiers almost the same way (Spearman 0.97-0.99), while S0 gives 0.75-0.78 against each of them. For logistic regression, S1 raises CA over S0 by 0.0068 (95% interval 0.0044 to 0.0092). S1, S2 and S3 differ by at most 0.0004.
- **Predictors:** school grades are the most important single feature (AUC drop 0.0268). The largest blocks are health conditions and care needs (0.0385) and parenting strain and arguing (0.0382). These are associations, not causes.
- **Subgroups:** for children with current autism, CA is 0.894, but always predicting the larger class already gives 0.863, and recall is 0.419. For children with no risk domain, specificity is 0.309.
- **Confidence:** CA is 0.898 for the 52.1% of children with a confidence of at least 0.80. This is a subset result, not the accuracy of the model.

GPS is the harmonic mean of precision, recall, specificity and negative predictive value. This definition is an assumption until the instructor confirms it.

## How to run

Set up Python 3.11 and place the strict CSV in `data/raw/` as described in the [main README](../README.md). Run the commands from the repository root:

```powershell
.venv\Scripts\python.exe -m track_b_classification.code.run_all --skip-grid
.venv\Scripts\python.exe -m flourish.validate --track b
```

| Option | Effect |
| --- | --- |
| `--skip-grid` | Keeps the finished grid and makes only the tables and figures. Takes less than a minute if `results/oof_parts/` exists. A fresh clone reads the predictions of the top five classifiers from `results/oof_top5.csv.gz`, so no model of the grid is fitted again. |
| no option | Runs all 48 pairs of strategy and classifier again and replaces the results. This is slow: SVM-RBF alone took 17-20 minutes for each one-hot strategy. |
| `--resume` | Continues an interrupted grid. Use it only if the classifiers and the contract did not change. |
| `--workers N` | Number of parallel processes for the grid (default 2). |

A run with `--skip-grid` in a clean copy of this branch gave files identical to the ones in Git, on the same computer. Another computer can change a few predictions (see section 2 of the decisions).

## Code

| File | Task | Purpose |
| --- | --- | --- |
| `code/run_all.py` | B2 | Runs the grid, then all steps below |
| `code/classifiers.py` | B1 | The 12 classifiers and their fixed settings |
| `code/table_02.py` | B1 | Image of Table 2 |
| `code/main_results.py` | B3 | Selects the best model; Table 6, Fig. 5, Fig. 6, appendix table |
| `code/strategy_comparison.py` | B4 | Rank correlation and paired tests; Fig. 4 |
| `code/predictor_importance.py` | B5 | Permutation importance; Fig. 7 |
| `code/subgroup_reliability.py` | B6 | Subgroup metrics; Table 7 |
| `code/confidence.py` | B8 | CA by prediction confidence |
| `code/feature_blocks.csv` | B5 | Input: the block of each feature |
| `code/answer_labels.csv` | B5 | Input: the answer texts of the most important features |

## Results

| File in `results/` | Rows | Content |
| --- | ---: | --- |
| `fold_metrics.csv` | 240 | Confusion counts, metrics and fit time per strategy, classifier and fold |
| `oof_logreg.csv.gz` | 131,736 | Held-out predictions of logistic regression for S0-S3 |
| `run_info.json` | - | Data hash, commit, seed and library versions of the grid |
| `metrics_summary.csv` | 48 | Mean and standard deviation over the folds |
| `selected_model.json` | - | Best model, top five and confusion matrix |
| `oof_top5.csv.gz` | 164,670 | Held-out predictions of the top five classifiers under the best strategy |
| `rank_stability.csv` | 6 | Rank correlation of the classifiers between two strategies |
| `fold_differences.csv` | 72 | CA difference between two strategies per classifier and fold |
| `strategy_tests_logreg.csv` | 6 | Bootstrap intervals and McNemar tests for logistic regression |
| `predictor_importance.csv` | 624 | Importance of features and blocks for S0-S3 |
| `answer_rates.csv` | 46 | Share of flourishing children per answer to the most important features |
| `importance_overlap.csv` | 6 | Shared top features and blocks between two strategies |
| `subgroup_metrics.csv` | 12 | Metrics per subgroup |
| `subgroup_intervals.csv` | 12 | The same groups with confusion counts and 95% intervals |
| `confidence_accuracy.csv` | 5 | CA by confidence band and above each limit |

Git ignores `results/oof_parts/` (predictions per pair), `grid_progress.csv` and `grid.log`, which a run creates locally.

## Report material

The sections use the table numbers of the team's report. `captions.md` maps them to the numbers here.

| File in `report/` | Section | Status |
| --- | --- | --- |
| `section_1_introduction.md` | 1 | **Draft**, waiting for Melih's review |
| `section_2_related_work.md` | 2 | **Draft**, waiting for Melih's review |
| `section_3_3_classification_setup.md` | 3.3 | **Draft**, waiting for Melih's review |
| `section_5_2_classification_results.md` | 5.2 | **Draft**, waiting for Melih's review |
| `section_5_3_predictors_reliability.md` | 5.3 | **Draft**, waiting for Melih's review |
| `captions.md` | - | Captions and table numbers |
| `slide_changes.md` | Slides 3, 4, 11-16 | Changes to apply to the presentation |
| `ai_log.md` | AI declaration | **Draft**, the team fills in the marked lines |
| `references.csv` | References | 25 sources with the page opened, how much was read and the claim checked. Three of them are cited only by track A |
| `literature_search_log.md` | - | Search terms, dates and how the sources were checked |
| `table_02_classifiers.md` | 3.3 | Final |
| `table_06_results.md`, `strategy_comparison.md` | 5.2 | Final tables |
| `predictor_importance.md`, `table_07_subgroups.md`, `confidence_accuracy.md` | 5.3 | Final tables |
| `appendix_metrics.md`, `appendix_subgroup_intervals.md` | Appendix | Final |

`figures/` holds Fig. 4-7, images of Tables 2, 6 and 7, and `run_all.png`, a screenshot of a run.

## Still open

- Melih's review of the five drafts.
- Applying `report/slide_changes.md` to the presentation.
- The lines marked "To fill in" in `report/ai_log.md`.
- The instructor's confirmation of the GPS definition.
- Optional B7 (Friedman test and weighted metrics), only if time allows.
