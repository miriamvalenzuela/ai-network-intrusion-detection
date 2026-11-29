# Logistic Regression baseline: final results

## Method

We trained a Logistic Regression classifier on **175,341** of the 175,341 official training records. The existing team pipeline removes `id`, `label`, and `attack_cat` from model inputs, imputes and scales numeric features, and one-hot encodes categorical features (`proto`, `service`, and `state`). Preprocessing is fitted using training data only. Logistic Regression uses `max_iter=1000` and `class_weight='balanced'`.

The held-out evaluation uses all **82,332** records in the official test CSV, with `1` as the attack class.

## Test-set performance

| Metric | Result |
| --- | ---: |
| Accuracy | 83.53% |
| Precision (attack class) | 80.20% |
| Recall (attack class) | 93.06% |
| F1-score (attack class) | 86.15% |
| Correct normal | 26,588 |
| Detected attacks | 42,184 |
| False alarms | 10,412 |
| Missed attacks | 3,148 |

## Interpretation

Logistic Regression gives the team a simpler supervised baseline to compare with Random Forest, Linear SVM, and Isolation Forest. On this test set it flagged **10,412** normal records as attacks and missed **3,148** attack records. Both error types matter: false alarms create unnecessary work, while missed attacks leave suspicious behavior undetected. We should compare these error counts alongside accuracy, precision, recall, and F1 rather than choosing a model from accuracy alone.

These results are from historical, labeled UNSW-NB15 records. We did not test live network monitoring or real-time attack prevention.

## Reproduction

From the repository root:

```powershell
.\.venv\Scripts\python.exe person1_baseline/analyze.py
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 0
.\.venv\Scripts\python.exe person1_baseline/finalize.py --train-rows-used 175341
```

Outputs: `results/p1.csv`, `person1_baseline/metrics.json`, `person1_baseline/figures/`, and the Markdown summaries.
