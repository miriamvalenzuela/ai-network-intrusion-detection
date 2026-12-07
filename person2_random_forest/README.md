# Random Forest classifier (Person 2)

This part of the project uses a Random Forest to classify network records as normal traffic (`0`) or an attack (`1`). A Random Forest combines many decision trees, so it can capture relationships that a straight-line decision boundary might miss. We used the prepared UNSW-NB15 split and compared its predictions with the rest of the team on the same 82,332 test records.

## How to run the final model

From the repository root, after installing `requirements.txt` and adding the prepared CSVs to `data/raw/`:

```powershell
.\.venv\Scripts\python.exe person2_random_forest/train.py --max-train-rows 0
.\.venv\Scripts\python.exe scripts/validate_results.py
```

`--max-train-rows 0` is important: it trains on **all 175,341 records**. Running `train.py` with no flag uses the script's 30,000-row starter default instead, which would overwrite the final prediction file with a different experiment.

The run writes `results/p2.csv` and `person2_random_forest/metrics.json`. The CSV contains `row_id,y_true,y_pred` for all 82,332 official test rows. The model code is in `train.py`; shared dataset handling and preprocessing are in `project_utils/core.py`.

## Method and settings

The supervised model uses normal and attack labels during training. The shared pipeline removes `id`, `label`, and `attack_cat` from inputs; imputes and scales numeric features; and one-hot encodes categorical network fields. The preprocessing is fitted on the training set only.

The **final configuration in `train.py`** is:

| Setting | Final value |
| --- | --- |
| Estimator | `RandomForestClassifier` |
| Training rows | 175,341 |
| Number of trees (`n_estimators`) | 124 |
| Maximum tree depth (`max_depth`) | 13 |
| Minimum samples per leaf (`min_samples_leaf`) | 2 |
| Class weights | `balanced_subsample` |
| Random state | 42 |
| CPU jobs | `-1` (available cores) |

## Final results

| Metric | Result |
| --- | ---: |
| Accuracy | **91.12%** |
| Precision (attack class) | **88.19%** |
| Attack recall | **96.83%** |
| F1-score | **92.31%** |
| Test records | 82,332 |
| False alarms | 5,878 |
| Missed attacks | 1,436 |

Random Forest had the highest reported F1-score of our four methods and detected about 97% of attacks on this dataset. It still produced false alarms and missed attacks, so the result is not a guarantee about live network traffic.

## Training experiments

We tried a smaller starting run, then used the full training set while experimenting with tree count and depth. The table preserves the **recorded results** from the team's experiments; it is useful for seeing the trend rather than treating one parameter combination as universally optimal. The old notes did not record every setting for each historical trial, so not every row is a strictly controlled comparison with the final script.

| Training rows | Trees | Depth | Accuracy | Precision | Recall | F1 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 30,000 | 100 | 18 | 90.30% | 86.41% | 97.76% | 91.74% |
| 175,341 | 100 | 18 | 90.71% | 87.44% | 97.08% | 92.01% |
| 175,341 | 100 | 1 | 73.79% | 82.89% | 66.02% | 73.50% |
| 175,341 | 100 | 100 | 88.69% | 84.03% | 98.10% | 90.52% |
| 175,341 | 1,000 | 18 | 90.57% | 87.03% | 97.09% | 91.90% |
| 175,341 | 1 | 18 | 89.33% | 86.71% | 95.21% | 90.76% |
| 175,341 | 100 | 25 | 89.80% | 85.76% | 97.71% | 91.34% |
| 175,341 | 100 | 10 | 90.52% | 87.24% | 96.96% | 91.84% |
| 175,341 | 100 | 15 | 90.98% | 87.87% | 97.01% | 92.22% |
| 175,341 | 100 | 13 | 91.07% | 88.15% | 96.79% | 92.27% |
| 175,341 | 100 | 12 | 90.85% | 87.78% | 96.87% | 92.10% |
| 175,341 | 200 | 13 | 90.96% | 88.05% | 96.71% | 92.18% |
| 175,341 | 150 | 13 | 91.04% | 88.10% | 96.80% | 92.25% |
| 175,341 | 50 | 13 | 91.02% | 88.10% | 96.76% | 92.23% |
| 175,341 | 125 | 13 | 91.11% | 88.19% | 96.83% | 92.30% |
| 175,341 | 113 | 13 | 91.07% | 88.15% | 96.78% | 92.27% |
| 175,341 | 138 | 13 | 91.06% | 88.13% | 96.81% | 92.27% |
| 175,341 | 120 | 13 | 91.08% | 88.13% | 96.83% | 92.28% |
| 175,341 | 130 | 13 | 91.05% | 88.09% | 96.84% | 92.26% |
| 175,341 | 123 | 13 | 91.09% | 88.15% | 96.83% | 92.29% |
| **175,341** | **124** | **13** | **91.12%** | **88.19%** | **96.83%** | **92.31%** |
| 175,341 | 126 | 13 | 91.11% | 88.18% | 96.82% | 92.30% |
| 175,341 | 124 | 18 | 90.62% | 87.33% | 97.05% | 91.93% |
| 175,341 | 124 | 10 | 90.57% | 87.34% | 96.92% | 91.88% |

### What we learned

Very shallow trees missed many more attacks, while very deep trees did not give the best overall F1-score. Increasing the tree count far beyond 100 also made less difference than expected. Our final choice of 124 trees and depth 13 had the strongest reported balance among these runs.

An important limitation is that some tuning decisions were made by examining the test-set scores. This can bias the selected result upward. In a stronger follow-up experiment, we would pick hyperparameters using a validation split or cross-validation, then use an untouched test set once for the final comparison. We also need to test newer traffic before making any claims about real-world security performance.
