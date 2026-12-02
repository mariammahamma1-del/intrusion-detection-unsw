from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CATEGORICAL = ["proto", "service", "state"]


def build_preprocessor(X):
    """One-hot encode categorical columns, scale numeric ones."""
    numeric = [c for c in X.columns if c not in CATEGORICAL]
    return ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
            ("num", StandardScaler(), numeric),
        ],
        sparse_threshold=0,  # always return a dense array (needed by some models)
    )


