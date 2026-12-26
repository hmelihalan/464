# Track C: clustering and extension E3

This folder answers two questions with the 131 contract features:

- **RQ2, clustering:** do the preprocessing strategies S0 to S3 change the clusters?
- **E3:** are the same children misclassified under all four strategies, and who are they?

The methods are fixed in `contract/DECISIONS.md` (D9 and D10) and section 8 of `docs/EKIP_CALISMA_PLANI.md`. The target is not used to build any cluster of all children. It is read afterwards to describe them. E3 uses it to find the errors.

## Status

| Step | Content | State |
| --- | --- | --- |
| C1 | PCA representation and cluster tendency | done |
| C2 | 60 clusterings and the choice of k | done |
| C3 | Agreement between strategies | done |
| C4 | Cluster profiles and flourishing rates | done |
| C5 | Errors shared by the four strategies | done |
| C6 | Clusters and profiles of the shared errors | done |
| C7 | Bootstrap stability (optional) | not started |
| C8 | Report sections 3.4, 3.5, 5.4 and 6, captions | revised after the review on pull request 4 |
| C8 | Slides 1, 2, 17-21 and 24 | made in the team package; changes in `report/slide_changes.md` |

`report/ai_log.md` is a draft. The team fills in what it changed and confirms the checks.

## Main results

- All three internal metrics choose **k = 2** for every strategy and algorithm. The separation is modest (k-means silhouette 0.29 to 0.40), so the clusters summarise a continuous range.
- With k-means and k = 2, S1, S2 and S3 give almost the same clusters (ARI 0.95 to 0.98). S0 differs more (0.73 to 0.77), because of its encoding together with the scaling: with equal feature weights, S0 and S1 agree at 0.93. With k = 3 the strategy decides which groups appear (S1 and S2: ARI 0.34). This holds for k-means and approximate Ward; GMM and k-means agree at only 0.17 to 0.30.
- The k-means clusters of S2 follow special health care needs: 91.1% against 5.7% of the children. The flourishing rates are 28.0% and 70.1%.
- **6,244 children** (19.0%) are misclassified under all four strategies: 4,154 false positives and 2,090 false negatives.
- The shared errors form two groups. In the one with few health needs 77.0% are false positives. In the one with special health care needs 58.4% are false negatives.
- At the threshold 0.5, 46.8% of the children without special health care needs who do not flourish are missed under all four strategies. At 0.6 it is 34.7%, but more flourishing children are flagged.

These are associations in unweighted data, not causes.

## How to run

Set up Python and the data file as described in section 4 of `contract/DECISIONS.md`. Then run from the repository root:

```powershell
python -m track_c_clustering.code.run_all
python -m flourish.validate --track c
```

The full run takes about three minutes on a computer with 12 logical processors. It rewrites `results/`, `figures/` and the three `table_*.md` files. The other texts in `report/` are written by hand, so check their numbers if a result changes.

Each step can also run alone, for example `python -m track_c_clustering.code.cluster_profiles`. C3 and C4 need the labels of C2. C6 needs C2 and C5, and it must run again after C5, because C5 empties the column `e3_cluster`.

`MAIN_K` and `DETAIL_K` in `code/__init__.py` set the reported numbers of clusters. After a change, also write new names in `CLUSTER_NAMES` in `code/cluster_profiles.py`.

## Code

| File | Step |
| --- | --- |
| `code/representation.py` | C1 |
| `code/cluster_grid.py` | C2 |
| `code/strategy_stability.py` | C3 |
| `code/cluster_profiles.py` | C4 |
| `code/shared_errors.py` | C5 |
| `code/error_profiles.py` | C6 |
| `code/run_all.py` | all steps in this order |
| `code/screenshots.ps1` | pictures of the runs in a console window; Windows only |
| `code/feature_blocks.csv` | groups of features that repeat the same information, copied from `research/v2/out/05_feature_blocks.csv` on the branch `feature/preprocess-research-goktug` |

## Results

Files marked \* are checked by the validator.

| File in `results/` | Content |
| --- | --- |
| `representation.csv` | C1: explained variance and Hopkins statistic per strategy, with a one-group reference |
| `representation_loadings.csv` | C1: the ten strongest features of the first two components |
| `cluster_metrics.csv` \* | C2: sizes and three internal metrics of the 60 solutions |
| `cluster_labels.csv.gz` \* | C2: cluster of every child for k = 2, 3 and 4; cluster 0 is the largest |
| `cluster_choice.csv` | C2: the k chosen by each metric |
| `cluster_fit_notes.csv` | C2: iterations, convergence, and agreement of approximate Ward with Ward |
| `cluster_one_blob.csv` | C2: metrics of k-means on two data sets without groups: one Gaussian group, and shuffled components |
| `cluster_stability.csv` | C3: ARI and moved children for the 54 comparisons |
| `cluster_seed_stability.csv` | C3: ARI when only the random seed changes |
| `cluster_equal_weights.csv` | C3: ARI of S0 and S1 before and after every feature of S1 gets the same variance |
| `algorithm_agreement.csv` | C3: ARI between two algorithms under the same strategy |
| `kmeans_borrowed_solutions.csv` | C3: fit of k-means when it starts from the clusters of another strategy |
| `cluster_profiles.csv` | C4: size, flourishing rate and special needs share of every cluster, k = 2 and 3 |
| `cluster_profile_features.csv` | C4: the features that separate the clusters most, with all answers |
| `cluster_profile_table.csv` | C4: the numbers of Table 8 and Fig. 9 |
| `e3_membership.csv` \* | C5 and C6: errors per strategy, error type and error cluster of every child |
| `e3_error_counts.csv` | C5: children by number of strategies that misclassify them |
| `e3_error_pairs.csv` | C5: shared errors for each pair of strategies |
| `e3_thresholds.csv` | C5: accuracy and shared errors for the thresholds 0.4, 0.5 and 0.6 |
| `e3_cluster_metrics.csv` | C6: internal metrics of the error clusters |
| `e3_cluster_choice.csv` | C6: the k chosen by each metric |
| `e3_cluster_agreement.csv` | C6: ARI of the error clusters with other spaces and algorithms |
| `e3_cluster_profiles.csv` | C6: the numbers of Table 10 and Fig. 12 |
| `e3_group_pattern.csv` | C6: share of always misclassified children by special needs and outcome |
| `e3_error_features.csv` | C6: the features that separate errors from correct children of the same class |
| `e3_feature_ranks.csv` | C6: Cramér's V and rank of all 131 features in the same comparison |
| `e3_adjusted_gaps.csv` | C6: gaps between errors and correct children after both groups get the same share of special needs |
| `run_info.json` \* | data hash, contract version, commit, seed and library versions |

## Report and figures

The section files are drafts for the final report. HTML comments after the paragraphs name the source of the numbers. Citation keys come from `track_b_classification/report/references.csv` on the branch `track-b` and from `report/references_track_c.csv`.

| File in `report/` | Figures and tables in `figures/` |
| --- | --- |
| `section_3_4_clustering_setup.md` | none |
| `section_3_5_e3_design.md` | none |
| `section_5_4_clustering_results.md` | `appendix_c1_representation.png`, `fig08_cluster_metrics.png`, `fig09_cluster_profiles.png`, `fig10_strategy_stability.png`, `table08_clusters.png` |
| `section_6_shared_errors.md` | `fig11_shared_errors.png`, `fig12_error_profiles.png`, `table09_shared_errors.png`, `table10_error_clusters.png` |
| `table_08_clusters.md`, `table_09_shared_errors.md`, `table_10_error_clusters.md` | written by the code |
| `captions.md` | captions of all figures and tables, and the short labels |
| `slide_changes.md` | changes for the slides and the report in the team package |
| `ai_log.md` | `run_c1_representation.png` to `run_c6_error_profiles.png`: screenshots of the runs, made by `code/screenshots.ps1` |
| `references_track_c.csv` | five method references to add to the shared list |
