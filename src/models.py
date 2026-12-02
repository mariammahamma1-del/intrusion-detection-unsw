from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.data import RANDOM_STATE
from src.preprocessing import build_preprocessor


def get_models(X_train):
    """Return a dict of full pipelines (preprocessing + classifier)."""
    classifiers = {
        "Baseline (majority class)": DummyClassifier(strategy="most_frequent"),
        "Logistic regression": LogisticRegression(max_iter=1000, random_state=RANDOM_STATE),
        "Random forest": RandomForestClassifier(
            n_estimators=200, n_jobs=-1, random_state=RANDOM_STATE
        ),
        "Gradient boosting": HistGradientBoostingClassifier(random_state=RANDOM_STATE),
    }
    return {
        name: Pipeline([("prep", build_preprocessor(X_train)), ("clf", clf)])
        for name, clf in classifiers.items()
    }