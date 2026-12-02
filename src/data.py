from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
TARGET = "label"        # 0 = normal, 1 = attack
ATTACK_CAT = "attack_cat"  # attack family (analysis only, never a feature)


def load_data():
    """Load the official UNSW-NB15 training and testing sets."""
    train = pd.read_csv(DATA_DIR / "UNSW_NB15_training-set.csv")
    test = pd.read_csv(DATA_DIR / "UNSW_NB15_testing-set.csv")
    train = train.drop(columns=["id"], errors="ignore")
    test = test.drop(columns=["id"], errors="ignore")
    return train, test


def split_xy(df):
    """Return features X, binary target y and attack categories."""
    X = df.drop(columns=[TARGET, ATTACK_CAT])
    y = df[TARGET]
    cats = df[ATTACK_CAT]
    return X, y, cats