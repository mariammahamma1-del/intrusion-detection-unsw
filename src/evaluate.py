import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_curve,
)


def choose_threshold(y_val, scores_val, max_far=0.05):
    """Threshold with the highest recall whose false-alarm rate
    on the validation set stays <= max_far."""
    fpr, tpr, thresholds = roc_curve(y_val, scores_val)
    idx = np.where(fpr <= max_far)[0][-1]
    return thresholds[idx]


def compute_metrics(y_true, scores, threshold):
    """Metrics for predictions 'attack if score >= threshold'."""
    y_pred = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "false_alarm_rate": fp / (fp + tn),
        "pr_auc": average_precision_score(y_true, scores),
    }
