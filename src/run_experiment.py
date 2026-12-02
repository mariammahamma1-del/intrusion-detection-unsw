from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # figures saved to files, no window
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import average_precision_score, roc_curve

from src.data import load_data, make_splits
from src.evaluate import choose_threshold, compute_metrics
from src.models import get_models

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
MAX_FAR = 0.05  # false-alarm budget used to choose the threshold


def main():
    (RESULTS_DIR / "figures").mkdir(parents=True, exist_ok=True)

    train, test = load_data()
    X_train, X_val, X_test, y_train, y_val, y_test, cats_test = make_splits(train, test)

    rows, test_scores, val_pr_auc, thresholds = [], {}, {}, {}

    for name, model in get_models(X_train).items():
        print(f"Training {name}...")
        model.fit(X_train, y_train)

        s_val = model.predict_proba(X_val)[:, 1]
        s_test = model.predict_proba(X_test)[:, 1]
        test_scores[name] = s_test
        val_pr_auc[name] = average_precision_score(y_val, s_val)
        thr = choose_threshold(y_val, s_val, MAX_FAR)
        thresholds[name] = thr

        settings = [
            ("threshold 0.5", 0.5),
            (f"threshold chosen on validation (false alarms <= {MAX_FAR:.0%})", thr),
        ]
        for setting, t in settings:
            metrics = compute_metrics(y_test, s_test, t)
            rows.append({"model": name, "setting": setting, "threshold": float(t), **metrics})

        if name == "Random forest":
            prep, clf = model.named_steps["prep"], model.named_steps["clf"]
            importances = pd.DataFrame(
                {"feature": prep.get_feature_names_out(), "importance": clf.feature_importances_}
            ).sort_values("importance", ascending=False)
            importances.head(20).to_csv(RESULTS_DIR / "feature_importance.csv", index=False)

    results = pd.DataFrame(rows).round(4)
    results.to_csv(RESULTS_DIR / "metrics.csv", index=False)
    print(results.to_string(index=False))

    # Best model chosen on VALIDATION data only (never on the test set)
    best = max(val_pr_auc, key=val_pr_auc.get)
    print("\nBest model according to validation PR-AUC:", best)
    (RESULTS_DIR / "best_model.txt").write_text(best)

    s_best, thr_best = test_scores[best], thresholds[best]
    pd.DataFrame(
        {
            "label": y_test.values,
            "attack_cat": cats_test.values,
            "score": s_best,
            "pred_default": (s_best >= 0.5).astype(int),
            "pred_capped": (s_best >= thr_best).astype(int),
        }
    ).to_csv(RESULTS_DIR / "test_predictions.csv", index=False)

    # Figure: detection rate vs false-alarm rate (zoom on low false-alarm rates)
    plt.figure(figsize=(5.5, 4))
    for name, scores in test_scores.items():
        if name.startswith("Baseline"):
            continue
        fpr, tpr, _ = roc_curve(y_test, scores)
        plt.plot(fpr, tpr, label=name)
    plt.xlim(0, 0.2)
    plt.ylim(0, 1)
    plt.xlabel("False-alarm rate")
    plt.ylabel("Detection rate (recall)")
    plt.title("Detection vs false alarms (test set)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(RESULTS_DIR / "figures" / "detection_vs_false_alarms.png", dpi=150)


if __name__ == "__main__":
    main()
    