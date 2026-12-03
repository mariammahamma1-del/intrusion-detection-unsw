# Data
This folder is not tracked by Git. Download the UNSW-NB15 partition
(UNSW_NB15_training-set.csv and UNSW_NB15_testing-set.csv) from
https://research.unsw.edu.au/projects/unsw-nb15-dataset
and place both files here.
# Network Intrusion Detection with False-Alarm Control

Supervised machine learning on the UNSW-NB15 dataset to detect network
attacks while keeping the false-alarm rate under control.

## Goal
In security monitoring, a detector that raises too many false alarms is
hard to use. This project compares classifiers and tunes the decision
threshold on a validation set so that false alarms stay under a 5% budget,
then checks whether this threshold holds on the official test set.

## Dataset
UNSW-NB15 official training/testing partition (175,341 and 82,332 flows).
Download: https://research.unsw.edu.au/projects/unsw-nb15-dataset
Place `UNSW_NB15_training-set.csv` and `UNSW_NB15_testing-set.csv` in `data/`.

## Method
- Preprocessing: one-hot encoding of `proto`, `service`, `state`; standard
  scaling of numeric features (fitted on training data only).
- The `attack_cat` column is excluded from the features (it would leak the label).
- 80/20 stratified train/validation split (random_state=42).
- Models (default settings): majority-class baseline, logistic regression,
  random forest (200 trees), gradient boosting (HistGradientBoosting).
- Two decision rules: the standard 0.5 threshold, and a threshold chosen on
  the validation set to keep false alarms at or below 5%.
- Final evaluation on the official test set, used only once at the end.

## Results (test set)
False-alarm rate = share of normal flows wrongly flagged as attacks.

| Model | Threshold | Precision | Recall | False-alarm rate | F1 | PR-AUC |
|---|---|---|---|---|---|---|
| Baseline (majority class) | 0.5 | 55.06% | 100.00% | 100.00% | 71.02% | 0.5506 |
| Logistic regression | 0.5 | 75.35% | 97.19% | 38.95% | 84.89% | 0.9660 |
| Logistic regression | tuned (0.7738) | 88.48% | 88.06% | 14.04% | 88.27% | 0.9660 |
| Random forest | 0.5 | 81.56% | 98.60% | 27.31% | 89.27% | 0.9827 |
| Random forest | tuned (0.6275) | 86.71% | 96.44% | 18.11% | 91.31% | 0.9827 |
| Gradient boosting | 0.5 | 82.25% | 98.40% | 26.01% | 89.60% | 0.9888 |
| **Gradient boosting** | **tuned (0.6417)** | **87.33%** | **96.81%** | **17.21%** | **91.82%** | **0.9888** |

Key findings:
- Gradient boosting has the highest test PR-AUC (0.9888), but the random
  forest (0.9827) was the model selected on validation, so it is used for the
  error analysis. Both perform very similarly.
- Tuning the threshold reduces false alarms for every model, for example
  from 26.01% to 17.21% for gradient boosting, at a small cost in recall
  (98.40% to 96.81%).
- The 5% false-alarm budget set on validation is **not** met on the test set
  (14% to 18% depending on the model): see Limitations.
- The majority-class baseline flags everything as an attack (100% recall
  and 100% false alarms), which shows why recall alone is misleading.

![Detection vs false alarms](results/figures/detection_vs_false_alarms.png)

## Error analysis
Analysis of the random forest (the model with the best validation PR-AUC)
using the tuned threshold, on the test set. For the "Normal" row, the value
is the false-alarm rate; for attack families it is the detection rate.

| Family | Flows | Rate (threshold 0.5) | Rate (tuned threshold) |
|---|---|---|---|
| Normal (false alarms) | 37,000 | 27.3% | 18.1% |
| Fuzzers | 6,062 | 90.4% | 75.7% |
| Shellcode | 378 | 99.2% | 98.1% |
| Exploits | 11,132 | 99.6% | 99.0% |
| Analysis | 677 | 100.0% | 99.7% |
| DoS | 4,089 | 99.9% | 99.7% |
| Reconnaissance | 3,496 | 99.9% | 99.7% |
| Generic | 18,871 | 100.0% | 100.0% |
| Backdoor | 583 | 100.0% | 100.0% |
| Worms | 44 | 100.0% | 100.0% |

- Almost all attack families are detected at 98% or more, even with the
  tuned threshold. Fuzzers is the exception (90.4% to 75.7%): lowering
  false alarms from 27.3% to 18.1% costs mostly Fuzzers detection.
- The minority families (Analysis, Backdoor, Shellcode, Worms) are detected
  well. The Worms result rests on only 44 flows and is not reliable.
- Fuzzers traffic may resemble normal traffic more than other attacks do,
  but I did not test this explanation.
- Even after tuning, 18.1% of normal flows are flagged as attacks.

![Detection rate by attack family](results/figures/recall_by_attack_family.png)
![Top features](results/figures/feature_importance.png)

![Detection rate by attack family](results/figures/recall_by_attack_family.png)

## Limitations
- The false-alarm rate on the test set (14% to 18%) is well above the 5%
  budget used to choose the threshold on validation. The attack share differs
  between the training partition (about 68%) and the test partition (about
  55%), so a distribution shift is a likely cause, but I did not investigate
  it further.
- Models use default hyperparameters and a single random split, with no
  cross-validation or repeated seeds.
- Traffic was synthetically generated in 2015 and does not represent
  current real networks.
- Binary detection only (normal vs attack).

## Repository structure
```
data/        dataset location (not tracked by Git)
notebooks/   01_exploration, 02_error_analysis
src/         data loading, preprocessing, models, evaluation, experiment
results/     metrics, predictions, figures
```

## How to reproduce
```bash
pip install -r requirements.txt
python -m src.run_experiment
```
Then run the notebooks in `notebooks/`.

## References
Moustafa, N. and Slay, J. (2015). UNSW-NB15: a comprehensive data set for
network intrusion detection systems. MilCIS 2015, IEEE.

Moustafa, N. and Slay, J. (2016). The evaluation of network anomaly detection
systems: statistical analysis of the UNSW-NB15 dataset and the comparison
with the KDD99 dataset. Information Security Journal: A Global Perspective.

## License
MIT