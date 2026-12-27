# Changes for the track B slides

Compared with the presentation in the package of 26 December (`origin/deliverables`, commit 5e72c76). Slides that are not listed need no change from track B.

| Slide | Now | Change to | Why |
| --- | --- | --- | --- |
| 3 | "Most ML studies mention imputation in one line" | "Studies often mention these choices in one sentence" | We have no source for "most" |
| 4 | "HRSA Guide vs Sperrin: Indicators hurt effect estimation, may aid prediction." | "HRSA guide: for unanswered questions, indicators can bias effect estimates. Sperrin et al.: prediction is a different task." | The warning is not about skipped questions |
| 4 | "No prior NSCH flourishing study tests ..." | "In our search we found no NSCH flourishing study that tests ..." | The search was targeted, not systematic |
| 4, notes | "25 verified sources" | "25 sources" | Some were read only as an abstract |
| 4, notes | "prior studies either dropped missing rows (losing >50% of records) or tested a single strategy" | "Tawiah et al. dropped incomplete records and kept 47.8% of the sample. Arcos-Argudo et al. tested one way of preparing the data." | The loss of more than half holds for one study only |
| 11 | "Rule D8: Best model = highest mean CA across 5 folds." | Add: "Strategies within 0.001 CA count as equal; the first one is used." | New tie rule |
| 11, notes | "hyperparameters were fixed beforehand" | Add: "after pilot runs on the same data" | Same limit as in Sect. 3.3 |
| 12, title | "Best Model: LogReg Under Strategy S1" | "Best Classifier: LogReg (S1, S2 and S3 Practically Equal)" | The gap is at most 0.0004 CA |
| 12, table | Four decimals | Three decimals, as in `table_06_results.md` | The fourth decimal can change between computers |
| 12, notes | "LogReg with S1 achieves the highest mean CA (0.7806 ± 0.0057) across all 48 pairs" | "LogReg has the highest mean CA, 0.781 ± 0.006 under S1. S1, S2 and S3 are practically equal, and we report S1." | Same reason |
| 13, Fig. 5 | "Pooled ROC curves for the top five models under S1." | "ROC curves of the top five classifiers under S1, averaged over five folds." | The curves are fold averages, not pooled |
| 13, image | Old wide Fig. 5 | The upper panel of the new `fig05_roc.png` | The new figure is tall, and one panel fits the slide |
| 13, notes | "S0 visually separates linear models, kNN, and tree ensembles" | "From S0 to S1, CA rises in 7 of 12 classifiers and falls in 5. It falls in all five folds for kNN (-0.0064) and random forest (-0.0032)." | Gives the direction and the numbers |
| 14 | Lower table without a limit | Add below it: "One fold split (seed 464). Over five seeds, S0 to S1 is +0.0052 and S1 to S2 is +0.0010." | The sign from S1 to S2 depends on the folds |
| 14, notes | "only S0 vs one-hot is statistically distinguishable" | "For this fold split, only S0 differs clearly from the one-hot strategies. Three of five seeds lie outside the S1 to S2 interval, so it is too narrow for the variation between splits." | Same reason |
| 15 | "Health conditions & care (40 cols: 0.0384) and parenting strain & arguing (7 cols: 0.0383)" | "0.0385" and "0.0382" | Values in `predictor_importance.csv` |
| 15 | "Top single feature: School grades" | Add: "Flourishing: 75.5% with mostly A's, 6.6% with mostly D's or lower" | Shows the direction |
| 15 | "Strategy overlap: ..." | Add: "Under S0, `bother_23` is first (0.0161) and grades second (0.0134)" | The top feature depends on the strategy |
| 15, image | Old wide Fig. 7 | New `fig07_predictor_importance.png`, or its upper panel | Readable labels |
| 16, notes | "prediction confidence calibrates cleanly" | "In each band, CA is within 0.015 of the mean confidence" | States what was measured |

Slide 22 is not a track B slide, but it uses our result. "School grades is the #1 single predictor across all strategies" is wrong, because `bother_23` is first under S0. It should read "under the three one-hot strategies". Section 7 of the report has the same sentence.

In the report, the new texts of Sects. 1, 2, 3.3, 5.2 and 5.3 replace the old ones. Captions are in `captions.md`.
