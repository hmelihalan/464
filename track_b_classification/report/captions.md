# Captions for the track B figures and tables

The first column is the name in this folder and in the team plan. The second column is the number in the report package of 26 December. Sections 5.2 and 5.3 use the numbers of the package.

| Here | Report | Caption |
| --- | --- | --- |
| Fig. 4 | Fig. 4 | Mean classification accuracy (CA) of the twelve classifiers under the four preprocessing strategies, over five folds. An asterisk marks the highest CA in each strategy. The colour scale starts at 0.735, so small differences look large. |
| Fig. 5 | Fig. 5 | ROC curves of the five classifiers with the highest CA under S1. Each curve is the average of the five fold curves. The lower panel enlarges the box in the upper panel. |
| Fig. 6 | Fig. 6 | Confusion matrix of the best classifier, logistic regression with S1. It uses the out-of-fold predictions for all 32,934 children. Percentages are shares of the true class. |
| Fig. 7 | Fig. 7 | Permutation importance for logistic regression with S1: the ten features (top) and the ten feature blocks (bottom) with the largest drop in held-out AUC. Bars show the mean over five folds and lines the standard deviation. The two panels have different scales. |
| Table 2 | Table 2 | The twelve classifiers, their fixed settings and the reason for including each one. |
| Table 6 | Table 7 | Classification results under S1, sorted by CA. Values are means over five folds, with the standard deviation for CA. |
| `strategy_comparison.md`, first table | Table 8 | Agreement between two strategies in how they rank the twelve classifiers by mean CA. |
| `strategy_comparison.md`, second table | Table 9 | Difference in CA between two strategies for logistic regression on the same 32,934 children (second strategy minus first). |
| Table 7 | Table 10 | Reliability of logistic regression with S1 in subgroups of children, from pooled out-of-fold predictions. |
| `confidence_accuracy.md` | Table 11 | Accuracy of logistic regression with S1 by prediction confidence. |
| `appendix_metrics.md` | Table A3 | Results of all 48 combinations of classifier and strategy, mean ± standard deviation over five folds. |
| `appendix_subgroup_intervals.md` | New, appendix | The subgroup results of Table 10 with 95% bootstrap intervals. |
| `run_all.png` | Fig. A9 | Track B execution: tables and figures made from the stored results, and the validator output. |
