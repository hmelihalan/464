## 3.5 Design of the error analysis (E3)

**Predictions.** E3 uses one classifier, logistic regression with C = 0.05, which was fixed before the main experiment. The target, the 131 features and the five folds are the same under all four strategies. Only the preprocessing differs. Every child has one out-of-fold prediction per strategy, and they match the logistic regression results in Table 6.

**Shared errors.** A *shared error* is a child misclassified under all four strategies. A *false positive* does not flourish but is predicted to flourish, and a *false negative* is the reverse. We compare the number of shared errors with the number expected if the errors of the four strategies were unrelated. This is a reference point and not a realistic alternative, because the four models learn from the same children and features.

**Clusters of errors.** We cluster the shared errors with the three algorithms of Section 3.4 and choose k by the same rule. They keep the S2 representation of all children, because S2 shows a missing answer as its own level. Ward uses all shared errors here, so nothing is approximated. We also repeat k-means in the spaces of S0, S1 and S3.

**Comparison groups.** We compare false positives and false negatives separately, each with children whom all four strategies classify correctly. The main comparison is with the same true class: it shows how the missed children differ from others with the same outcome. The second is with the class that the model predicted.
