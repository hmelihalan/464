## Are the same children misclassified? (part of sections 3.5 and 6, extension E3)

We compared the out-of-fold predictions of one fixed logistic regression (C = 0.05) under the four strategies. The target, folds and 131 features are the same, so only the preprocessing differs. The errors match those of the main classification results child by child.

Each strategy misclassifies 7,227 to 7,451 children, and 6,244 children (19.0%) are misclassified under all four (Table 9). That is 84% to 86% of the errors of each strategy. If the errors were unrelated, only 79 children would be expected in this group (Fig. 11). This comparison is a reference point, not a realistic alternative: the four models learn from the same children and features, so a large overlap is expected. The useful result is how little the choice of strategy can repair. Only 2,204 children (6.7%) change between correct and incorrect.

The two groups differ in how sure the model is. The predicted probability of the shared errors lies a median of 0.21 from the 0.5 threshold. For children misclassified under one, two or three strategies it is 0.03 to 0.06. Changing the strategy mainly moves borderline children across the threshold, while the shared errors are often confident errors.

Of the shared errors, 4,154 are false positives (not flourishing, predicted flourishing) and 2,090 are false negatives. They are 29.8% of all children who do not flourish and 11.0% of those who do.
