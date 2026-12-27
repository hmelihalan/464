"""Classifier configurations for the Kol B experiment grid."""

from sklearn.base import BaseEstimator
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import (
    AdaBoostClassifier,
    BaggingClassifier,
    ExtraTreesClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier


RANDOM_STATE = 464


def build_classifiers() -> dict[str, BaseEstimator]:
    """Return fresh estimators keyed by the names required in fold_metrics.csv."""
    return {
        "LogReg": LogisticRegression(C=0.05, max_iter=2000),
        "LDA": LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"),
        "GaussianNB": GaussianNB(),
        "kNN": KNeighborsClassifier(n_neighbors=25),
        "DecisionTree": DecisionTreeClassifier(
            min_samples_leaf=50, random_state=RANDOM_STATE
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=300, min_samples_leaf=5, random_state=RANDOM_STATE
        ),
        "ExtraTrees": ExtraTreesClassifier(
            n_estimators=300, min_samples_leaf=5, random_state=RANDOM_STATE
        ),
        "Bagging": BaggingClassifier(n_estimators=50, random_state=RANDOM_STATE),
        "AdaBoost": AdaBoostClassifier(n_estimators=200, random_state=RANDOM_STATE),
        "HistGB": HistGradientBoostingClassifier(
            max_iter=150, learning_rate=0.08, random_state=RANDOM_STATE
        ),
        "MLP": MLPClassifier(
            hidden_layer_sizes=(64,),
            alpha=1e-3,
            early_stopping=True,
            random_state=RANDOM_STATE,
        ),
        "SVM-RBF": SVC(C=1, kernel="rbf", gamma="scale", probability=False),
    }
