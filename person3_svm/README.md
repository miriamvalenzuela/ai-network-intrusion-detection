# Linear Support Vector Machine (Person 3)

This part of the project uses scikit-learn's `LinearSVC` to separate normal and attack network traffic. Unlike a kernel SVM, the linear version scales more comfortably to the prepared UNSW-NB15 dataset. We trained on the complete training split and compared predictions on the same held-out test rows used by the other models.

## How to reproduce the final run

From the repository root, with dependencies installed and the prepared dataset in `data/raw/`:

```powershell
.\.venv\Scripts\python.exe person3_svm/train.py --max-train-rows 0
.\.venv\Scripts\python.exe scripts/validate_results.py
```

The current script defaults to the **full 175,341 training records** (`--max-train-rows 0`). The real run writes `results/p3.csv` and `person3_svm/metrics.json`; the prediction CSV covers all **82,332 test records** in the team's standard `row_id,y_true,y_pred` format. The script also reports elapsed training time, which depends on the computer.

For a quick synthetic smoke test instead, run:

```powershell
.\.venv\Scripts\python.exe scripts/generate_sample_data.py
.\.venv\Scripts\python.exe person3_svm/train.py --data-dir data/sample
```

Synthetic runs go to `scratch/sample_results/` and are **not** research results.

## Method and settings

| Setting | Final value |
| --- | --- |
| Estimator | `LinearSVC` |
| Training rows | 175,341 |
| Regularization parameter (`C`) | 0.5 |
| Class weights | `balanced` |
| Maximum iterations | 5,000 |
| `dual` parameter | `auto` |

The shared preprocessing code removes answer-related columns (`id`, `label`, and `attack_cat`), imputes missing values, scales numeric features, and one-hot encodes categorical fields. The transformer is fitted on training data only and then applied to the test records.

## Final results

| Metric | Result |
| --- | ---: |
| Accuracy | **82.98%** |
| Precision (attack class) | **79.38%** |
| Attack recall | **93.34%** |
| F1-score | **85.79%** |
| Training records | 175,341 |
| Test records | 82,332 |
| False alarms | 10,993 |
| Missed attacks | 3,020 |

The model detected over 93% of labeled attacks, but it also flagged a substantial number of normal records. That trade-off matters in cybersecurity: catching attacks is useful, but a high volume of false alarms can make alerts harder to investigate. The teammate's recorded run took about five seconds on their machine; timings will vary by hardware and installed library versions.

## Regularization experiments

We tried several values of `C` on the full training set. The recorded results changed only slightly:

| `C` | Accuracy | F1-score |
| ---: | ---: | ---: |
| 0.01 | 82.55% | 85.52% |
| 0.1 | 82.89% | 85.73% |
| **0.5 (final)** | **82.98%** | **85.79%** |
| 2 | 82.99% | 85.80% |
| 10 | 83.01% | 85.81% |

The team did not observe convergence warnings in these runs. Keeping `C=0.5` gave almost the same performance as larger values while remaining a straightforward setting to explain. This suggests adjusting `C` alone did not address the main limitations of the linear boundary.

As with the other models, exploratory comparisons on the available test set are not a substitute for selecting settings on a separate validation set. Future work could include cross-validation, nonlinear models, or testing on newer traffic. No test labels or preprocessing statistics should be used during model fitting.
