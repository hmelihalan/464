## Table 6. Classification results under S1

| Algorithm | CA | F1 | Precision | Recall | GPS | AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| LogReg | 0.7806 ± 0.0057 | 0.8198 ± 0.0039 | 0.7785 ± 0.0071 | 0.8659 ± 0.0046 | 0.7663 ± 0.0070 | 0.8539 ± 0.0032 |
| LDA | 0.7786 ± 0.0051 | 0.8201 ± 0.0036 | 0.7717 ± 0.0064 | 0.8750 ± 0.0054 | 0.7624 ± 0.0065 | 0.8525 ± 0.0030 |
| MLP | 0.7785 ± 0.0044 | 0.8170 ± 0.0026 | 0.7802 ± 0.0072 | 0.8576 ± 0.0056 | 0.7651 ± 0.0058 | 0.8515 ± 0.0031 |
| HistGB | 0.7776 ± 0.0073 | 0.8156 ± 0.0053 | 0.7813 ± 0.0086 | 0.8532 ± 0.0065 | 0.7646 ± 0.0087 | 0.8523 ± 0.0036 |
| AdaBoost | 0.7773 ± 0.0042 | 0.8167 ± 0.0028 | 0.7771 ± 0.0057 | 0.8606 ± 0.0039 | 0.7631 ± 0.0053 | 0.8513 ± 0.0033 |
| SVM-RBF | 0.7766 ± 0.0056 | 0.8197 ± 0.0044 | 0.7666 ± 0.0056 | 0.8807 ± 0.0070 | 0.7588 ± 0.0066 | 0.8420 ± 0.0028 |
| ExtraTrees | 0.7698 ± 0.0043 | 0.8110 ± 0.0033 | 0.7703 ± 0.0048 | 0.8563 ± 0.0048 | 0.7547 ± 0.0051 | 0.8439 ± 0.0026 |
| RandomForest | 0.7697 ± 0.0036 | 0.8110 ± 0.0029 | 0.7697 ± 0.0042 | 0.8570 ± 0.0060 | 0.7545 ± 0.0042 | 0.8436 ± 0.0032 |
| Bagging | 0.7633 ± 0.0064 | 0.7983 ± 0.0058 | 0.7847 ± 0.0052 | 0.8124 ± 0.0080 | 0.7536 ± 0.0067 | 0.8337 ± 0.0035 |
| DecisionTree | 0.7514 ± 0.0054 | 0.7924 ± 0.0046 | 0.7642 ± 0.0068 | 0.8227 ± 0.0098 | 0.7377 ± 0.0064 | 0.8183 ± 0.0043 |
| GaussianNB | 0.7389 ± 0.0041 | 0.7911 ± 0.0029 | 0.7343 ± 0.0044 | 0.8576 ± 0.0041 | 0.7147 ± 0.0054 | 0.7435 ± 0.0040 |
| kNN | 0.7358 ± 0.0028 | 0.8023 ± 0.0019 | 0.7056 ± 0.0023 | 0.9298 ± 0.0024 | 0.6877 ± 0.0041 | 0.8130 ± 0.0035 |

Values are the mean ± standard deviation over the five contract folds (seed 464). The positive class is `flourishing_all4 = 1`. GPS is the harmonic mean of precision, recall, specificity and negative predictive value (De Diego et al. 2022). This definition is a working assumption until the instructor confirms it.

LogReg has the highest mean CA of the 12 classifiers, so it is the best one (D8). Its CA under S1, S2 and S3 is practically equal: the values differ by at most 0.0004, less than the tolerance of 0.001 between computers. We use S1, the first of them, as the main strategy. The table and the ROC chart use S1 for all classifiers. The best pair was chosen and reported on the same folds, so its score is slightly optimistic.
