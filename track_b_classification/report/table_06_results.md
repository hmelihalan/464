## Table 6. Classification results under S1

| Algorithm | CA | F1 | Precision | Recall | GPS | AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LogReg | 0.781 ± 0.006 | 0.820 | 0.779 | 0.866 | 0.766 | 0.854 |
| LDA | 0.779 ± 0.005 | 0.820 | 0.772 | 0.875 | 0.762 | 0.853 |
| MLP | 0.779 ± 0.004 | 0.817 | 0.780 | 0.858 | 0.765 | 0.851 |
| HistGB | 0.778 ± 0.007 | 0.816 | 0.781 | 0.853 | 0.765 | 0.852 |
| AdaBoost | 0.777 ± 0.004 | 0.817 | 0.777 | 0.861 | 0.763 | 0.851 |
| SVM-RBF | 0.777 ± 0.006 | 0.820 | 0.767 | 0.881 | 0.759 | 0.842 |
| ExtraTrees | 0.770 ± 0.004 | 0.811 | 0.770 | 0.856 | 0.755 | 0.844 |
| RandomForest | 0.770 ± 0.004 | 0.811 | 0.770 | 0.857 | 0.754 | 0.844 |
| Bagging | 0.763 ± 0.006 | 0.798 | 0.785 | 0.812 | 0.754 | 0.834 |
| DecisionTree | 0.751 ± 0.005 | 0.792 | 0.764 | 0.823 | 0.738 | 0.818 |
| GaussianNB | 0.739 ± 0.004 | 0.791 | 0.734 | 0.858 | 0.715 | 0.744 |
| kNN | 0.736 ± 0.003 | 0.802 | 0.706 | 0.930 | 0.688 | 0.813 |

Values are means over the five contract folds (seed 464), with the standard deviation for CA. The appendix gives four decimals and all standard deviations. The positive class is `flourishing_all4 = 1`. GPS is the harmonic mean of precision, recall, specificity and negative predictive value (De Diego et al. 2022). This definition is a working assumption until the instructor confirms it.

LogReg has the highest mean CA of the 12 classifiers, so it is the best one (D8). Its CA under S1, S2 and S3 is practically equal: the values differ by at most 0.0004, less than the tolerance of 0.001 between computers. We use S1, the first of them, as the main strategy. The table and the ROC chart use S1 for all classifiers. The best pair was chosen and reported on the same folds, so its score is slightly optimistic.
