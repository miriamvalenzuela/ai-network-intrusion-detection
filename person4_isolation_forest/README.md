# Isolation Forest anomaly detector (Person 4)

Isolation Forest approaches intrusion detection differently from the three supervised models. We train it **only on records labeled normal** and ask it to flag observations that look unusual. During fitting it does not learn the attack labels. An unusual record can still be legitimate network traffic, and an actual attack may look ordinary to the model.

## Run the final configuration

With the prepared UNSW-NB15 training and test files under `data/raw/`, run from the repository root:

```powershell
.\.venv\Scripts\python.exe person4_isolation_forest/train.py --max-train-rows 30000
.\.venv\Scripts\python.exe scripts/validate_results.py
```

The model uses **30,000 normal-only training records** sampled reproducibly from the official training split. It tests on **all 82,332 records**, including both labeled attack and normal traffic. The run writes `results/p4.csv` and `person4_isolation_forest/metrics.json`. The output follows `row_id,y_true,y_pred` like the other models.

For a synthetic smoke test, use `scripts/generate_sample_data.py` and then `train.py --data-dir data/sample`. Synthetic scores must not be reported as UNSW-NB15 results.

## Model settings and preprocessing

| Setting | Final value |
| --- | --- |
| Estimator | `IsolationForest` |
| Training subset | 30,000 normal records (`label=0`) |
| Number of trees | 100 |
| Contamination | 0.02 |
| Random state | 42 |
| CPU jobs | `-1` (available cores) |
| Features | Numeric features only |

The shared helper drops `id`, `label`, and `attack_cat` as inputs, imputes missing numerical values, and scales numeric columns. It fits the transformer on normal training rows only. The estimator returns `+1` for an inlier and `-1` for an anomaly; `train.py` converts that to the team's common labels (`0=normal`, `1=suspicious/attack prediction`).

## Reported final results

| Metric | Result |
| --- | ---: |
| Accuracy | **49.36%** |
| Precision (flagged attack class) | **88.16%** |
| Attack recall | **9.26%** |
| F1-score | **16.77%** |
| Normal-only training records | 30,000 |
| Official test records | 82,332 |
| False alarms | 564 |
| Missed attacks | 41,132 |

The very low recall is the most important outcome to discuss: the model missed most of the labeled attacks, even though most of its relatively few suspicious alerts were correct. Its high precision alone does not mean that it performed well as an intrusion detector in this experiment. It is also not directly equivalent to the supervised models, which learned from examples of both classes.

## Recorded experiments

We explored **three normal-training subset sizes** and **three contamination values**. These observations are taken from the teammate's recorded experiments; the final selected configuration remains 30,000 rows with 0.02 contamination.

| Normal rows | Contamination | Accuracy | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| **30,000** | **0.02 (final)** | **49.36%** | **88.16%** | **9.26%** | **16.77%** |
| 30,000 | 0.01 | 45.88% | 79.39% | 2.29% | 4.46% |
| 30,000 | 0.05 | 55.92% | 84.68% | 24.35% | 37.83% |
| 50,000 | 0.02 | 49.35% | 88.41% | 9.22% | 16.70% |
| 50,000 | 0.01 | 45.16% | 65.04% | 0.85% | 1.69% |
| 50,000 | 0.05 | 56.23% | 84.81% | 24.98% | 38.60% |
| 10,000 | 0.02 | 51.27% | 91.01% | 12.75% | 22.36% |
| 10,000 | 0.01 | 46.32% | 86.66% | 2.97% | 5.74% |
| 10,000 | 0.05 | 56.76% | 85.34% | 25.93% | 39.78% |

### What we learned

Contamination controls how many training observations the model expects to consider anomalous. With contamination `0.01`, it flagged very few attacks and recall dropped sharply. At `0.05`, recall increased substantially but precision declined in the 30,000-row experiment, illustrating the trade-off between alerting more often and making false alarms.

The 10,000-row and 0.05-contamination experiment had the highest F1 among the trials recorded here. We **did not** replace the final baseline solely because of that score: those exploratory scores were computed on the available test labels, and tuning against those labels would weaken the claim that the test evaluation was independent. The original 30,000-row / 0.02-contamination configuration was retained for the shared comparison.

Isolation Forest is useful to study because it doesn't require labeled attack examples to fit the detector, but unusual normal behavior can still be flagged and familiar-looking attacks can be missed. Future work could explore other features, independent validation data for threshold selection, and newer traffic. The reported results are from a historical test dataset, not a live deployment.
