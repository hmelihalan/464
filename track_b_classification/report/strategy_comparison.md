## Effect of the preprocessing strategy on classification

Rank correlation of the 12 classifiers by mean CA:

| Strategies | Spearman | Kendall | Best classifier | Shared in top five |
| --- | ---: | ---: | --- | ---: |
| S0, S1 | 0.748 | 0.606 | HistGB, LogReg | 3 |
| S0, S2 | 0.783 | 0.636 | HistGB, LogReg | 3 |
| S0, S3 | 0.783 | 0.636 | HistGB, LogReg | 3 |
| S1, S2 | 0.993 | 0.970 | LogReg, LogReg | 5 |
| S1, S3 | 0.972 | 0.909 | LogReg, LogReg | 4 |
| S2, S3 | 0.965 | 0.879 | LogReg, LogReg | 4 |

LogReg on the same children, second strategy minus first:

| Strategies | CA difference | 95% interval | Right only under first / second | McNemar p (Holm) |
| --- | ---: | --- | ---: | ---: |
| S0 to S1 | +0.0068 | +0.0044 to +0.0092 | 702 / 926 | <0.001 |
| S0 to S2 | +0.0066 | +0.0041 to +0.0091 | 747 / 966 | <0.001 |
| S0 to S3 | +0.0064 | +0.0039 to +0.0089 | 757 / 967 | <0.001 |
| S1 to S2 | -0.0002 | -0.0015 to +0.0012 | 280 / 275 | 1.000 |
| S1 to S3 | -0.0004 | -0.0020 to +0.0011 | 334 / 320 | 1.000 |
| S2 to S3 | -0.0003 | -0.0019 to +0.0014 | 388 / 379 | 1.000 |

The intervals come from 10,000 paired bootstrap samples of children (seed 464). The p-values come from the exact McNemar test with Holm correction for six comparisons. Both cover LogReg only and take the fitted models, the folds and the S3 fill values as given. They do not use the survey weights. Differences between folds are in `results/fold_differences.csv` and are descriptive, because five folds with shared training data do not support a significance claim.

The CA difference from S0 to S1 is +0.0068 here because this table uses the contract folds of seed 464. Section 5.1 reports +0.0052 for LogReg, the mean over five fold seeds (464 to 468). Seed 464 gives the largest of the five differences. Both values are correct and point in the same direction.

From S1 to S2 the sign depends on the folds: the difference is -0.0002 here and +0.0010 in the mean over the five seeds. The bootstrap interval describes one set of folds. Three of the five seeds give a difference outside it, so it is too narrow for the variation between fold splits.
