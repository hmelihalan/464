## 3.3 Classification setup

**Classifiers.** We compare twelve classifiers: logistic regression, linear discriminant analysis, Gaussian naive Bayes, k-nearest neighbours, a decision tree, random forest, extremely randomized trees, bagging, AdaBoost, histogram gradient boosting, a multilayer perceptron and a support vector machine with an RBF kernel. Table 2 lists their settings and the reason for including each one. All of them come from scikit-learn 1.9.1 [Pedregosa2011].

**Fixed settings.** Each classifier has the same settings under all four strategies. We fixed them before the main experiment and did not search for better values. A difference between strategies therefore does not come from different tuning. The cost is that some classifiers might score higher with other settings, so the ranking holds for the settings in Table 2. Pilot runs on the same data came before the main experiment and informed the choice of logistic regression as the shared classifier for E3. The folds are therefore not completely untouched data.

**Cross-validation.** We use five stratified folds with seed 464, and every strategy and classifier uses the same folds. In each round, the preprocessing and the classifier are fitted on four folds and applied to the fifth. Fill values, category levels and scaling never use the held-out children. Each child receives exactly one out-of-fold prediction per combination. Twelve classifiers, four strategies and five folds give 240 fitted models.

**Metrics.** The positive class is `flourishing_all4 = 1`. We report classification accuracy (CA), F1, precision, recall, the General Performance Score (GPS) and the area under the ROC curve (AUC), each as the mean and standard deviation over the five folds. GPS is the harmonic mean of a chosen set of metrics [DeDiego2022]. We use precision, recall, specificity and negative predictive value, a combination that the authors call the Unified Performance Measure:

GPS = 4·TP·TN / (4·TP·TN + (TP + TN)·(FP + FN))

This version uses all four cells of the confusion matrix, so a model cannot score well by predicting only the larger class. AUC is based on predicted probabilities, except for the support vector machine, where we use the decision score.

**Selecting the best classifier.** The best classifier is the one with the highest mean CA. The five classifiers with the highest CA appear in the ROC figure. The winner is chosen and evaluated on the same folds, so its score can be slightly optimistic.

**Comparing strategies.** We measure how much the ranking of the classifiers changes between strategies with Spearman and Kendall rank correlations. For the shared logistic regression, we compare the strategies on the same children. We report the difference in CA with a 95% interval from 10,000 paired bootstrap samples. We also use the exact McNemar test, which had a low rate of false positives in the study by Dietterich [Dietterich1998], with Holm correction for six comparisons. Both methods take the fitted models as given. Differences between the five folds are only described, because the folds share training data.

**Predictors and reliability.** For the best classifier, we shuffle one feature at a time in the held-out fold and record the drop in AUC, averaged over ten shuffles. We repeat this for blocks of related features, because related columns can stand in for each other. We also report the metrics for subgroups defined by special health care needs, autism and number of risk domains, and the CA at different levels of prediction confidence. The survey weights are not used in training or in these metrics.
