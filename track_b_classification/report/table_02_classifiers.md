## Table 2. Classifier configurations and rationale

The same classifier settings are used for all four preprocessing strategies. The positive class is `flourishing_all4 = 1`. Unlisted parameters use the defaults of scikit-learn 1.9.1.

| Name | Classifier | Settings | Rationale |
| --- | --- | --- | --- |
| `LogReg` | Logistic regression | `C=0.05`, `max_iter=2000` | Provides a regularized linear baseline and serves as the shared classifier for E3. |
| `LDA` | Linear discriminant analysis | `solver="lsqr"`, `shrinkage="auto"` | Provides a linear alternative with a regularized covariance estimate for correlated predictors. |
| `GaussianNB` | Gaussian naive Bayes | Default parameters | Provides a simple probabilistic baseline based on class-conditional feature distributions. |
| `kNN` | K-nearest neighbors | `n_neighbors=25` | Measures how well local similarity predicts the outcome under each preprocessing strategy. |
| `DecisionTree` | Decision tree | `min_samples_leaf=50`, `random_state=464` | Captures nonlinear splits and interactions in a single tree while limiting small leaves. |
| `RandomForest` | Random forest | `n_estimators=300`, `min_samples_leaf=5`, `random_state=464` | Tests whether averaging decorrelated trees improves on the single tree. |
| `ExtraTrees` | Extremely randomized trees | `n_estimators=300`, `min_samples_leaf=5`, `random_state=464` | Provides a tree ensemble with randomized split thresholds for comparison with random forests. |
| `Bagging` | Bagging classifier | `n_estimators=50`, `random_state=464`, default decision tree base estimator | Measures the effect of averaging trees trained on bootstrap samples. |
| `AdaBoost` | AdaBoost classifier | `n_estimators=200`, `random_state=464` | Represents sequential boosting that gives more weight to previously misclassified examples. |
| `HistGB` | Histogram gradient boosting | `max_iter=150`, `learning_rate=0.08`, `random_state=464` | Represents gradient boosted trees that can model nonlinear interactions. |
| `MLP` | Multilayer perceptron | `hidden_layer_sizes=(64,)`, `alpha=0.001`, `early_stopping=True`, `random_state=464` | Tests a compact nonlinear neural network with regularization and early stopping. |
| `SVM-RBF` | Support vector machine with an RBF kernel | `C=1`, `kernel="rbf"`, `gamma="scale"`, `probability=False` | Tests a nonlinear margin-based classifier. Decision scores are used for ROC and AUC. |
