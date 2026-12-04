from sklearn.model_selection import train_test_split
from pathlib import Path

import pandas as pd
RANDOM_STATE=42
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TARGET = "label"        # 0 = normal, 1 = attack
ATTACK_CAT = "attack_cat"  # attack family (analysis only, never a feature)


def load_data():
    """Load the official UNSW-NB15 training and testing sets."""
    train = pd.read_csv(DATA_DIR / "UNSW_NB15_training-set.csv")
    test = pd.read_csv(DATA_DIR / "UNSW_NB15_testing-set.csv")
    train = train.drop(columns=["id"], errors="ignore").drop_duplicates().reset_index(drop=True)
    test = test.drop(columns=["id"], errors="ignore").drop_duplicates().reset_index(drop=True)
    return train, test

def split_xy(df):
    """Return features X, binary target y and attack categories."""
    X = df.drop(columns=[TARGET, ATTACK_CAT])
    y = df[TARGET]
    cats = df[ATTACK_CAT]
    return X, y, cats

def make_splits(train, test, val_size=0.2, seed=RANDOM_STATE):
    """Train/validation split (stratified) + test set."""
    X_full, y_full, _ = split_xy(train)
    X_train, X_val, y_train, y_val = train_test_split(
        X_full, y_full,
        test_size=val_size,
        stratify=y_full,
        random_state=seed,
    )
    X_test, y_test, cats_test = split_xy(test)
    return X_train, X_val, X_test, y_train, y_val, y_test, cats_test