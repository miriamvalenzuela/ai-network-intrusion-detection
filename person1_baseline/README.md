# Person 1 — Dataset Exploration and Logistic Regression

This part of the project explores the UNSW-NB15 network traffic dataset and builds a Logistic Regression baseline. The goal is to give the team a straightforward supervised model to compare with Random Forest, Linear SVM, and Isolation Forest.

## Dataset

We used the **prepared UNSW-NB15 training and testing CSV files**, rather than capturing live network traffic. Each row describes a network connection, including information such as its protocol, connection state, duration, packet counts, and bytes transferred.

| Prepared split | Records | Normal traffic | Attack traffic |
| --- | ---: | ---: | ---: |
| Training | 175,341 | 56,000 | 119,341 |
| Testing | 82,332 | 37,000 | 45,332 |

The dataset labels normal traffic as `0` and attack traffic as `1`. It also contains attack categories such as DoS, Exploits, Reconnaissance, Fuzzers, and Generic attacks. Our model predicts the **binary label**, not the specific attack category.

The prepared split was useful because we could work with the same fixed test records as the rest of the team. We did not need to collect packets or build a live network monitoring system.

## What the model does

The shared preprocessing pipeline removes `id`, `label`, and `attack_cat` from the inputs so the model cannot use the answers as features. Numeric columns use median imputation and standard scaling; categorical columns such as `proto`, `service`, and `state` are imputed and one-hot encoded. Preprocessing is fitted on the training data, then applied to the test data.

The baseline uses scikit-learn's Logistic Regression with `max_iter=1000` and `class_weight="balanced"`. All results below were calculated on the **same 82,332 held-out test records**.

## Final run — all training rows

We first tried the starter configuration with 30,000 training rows, then reran the model with **all 175,341 training rows**. The full-data run is the one currently saved in `results/p1.csv` and `metrics.json`.

| Metric | Final result |
| --- | ---: |
| Training records used | **175,341** |
| Test records evaluated | **82,332** |
| Accuracy | **83.53%** |
| Precision (attack class) | **80.20%** |
| Recall (attack class) | **93.06%** |
| F1-score (attack class) | **86.15%** |
| Correct normal predictions | 26,588 |
| Detected attacks | 42,184 |
| False alarms | 10,412 |
| Missed attacks | 3,148 |

### What we noticed

The model detected most of the attacks in this test set, which is reflected in its 93.06% recall. However, it also marked 10,412 normal connections as attacks. That is a noticeable number of false alarms, so a high recall score does not tell the whole story. We need to look at both missed attacks and false alarms when comparing it with the other models.

We also compared the two training sizes:

| Test metric | 30,000 training rows | 175,341 training rows |
| --- | ---: | ---: |
| Accuracy | 83.99% | 83.53% |
| Precision | 80.62% | 80.20% |
| Recall | 93.37% | 93.06% |
| F1-score | 86.53% | 86.15% |
| False alarms | 10,174 | 10,412 |
| Missed attacks | 3,005 | 3,148 |

The larger training run actually scored slightly lower on this particular test set. That was interesting because we expected the extra records might help. It shows that **more training data does not automatically guarantee a better test score** with the same model settings. These are two runs, not a full hyperparameter search, so we should not draw a bigger conclusion from the difference alone.

## Reproduce the final results

Run these commands in PowerShell **from the repository root**. Using `.venv` directly avoids changing PowerShell's script execution policy.

```powershell
# Only needed if the prepared data files are missing.
.\.venv\Scripts\python.exe scripts/download_dataset.py

# Dataset figures and summary.
.\.venv\Scripts\python.exe person1_baseline/analyze.py

# IMPORTANT: 0 means use all 175,341 training rows.
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 0

# Validate predictions and write the generated summaries.
.\.venv\Scripts\python.exe person1_baseline/finalize.py --train-rows-used 175341

# Check compatibility with the dashboard and other model exports.
.\.venv\Scripts\python.exe scripts/validate_results.py
```

**Important:** Running `train.py` without `--max-train-rows 0` uses its default **30,000-row** subset and replaces `results/p1.csv` and `metrics.json`. Use the explicit full-data command above to reproduce the final committed result.

## Deliverables

| File | What it contains |
| --- | --- |
| `results/p1.csv` | Predictions in the shared `row_id,y_true,y_pred` format, one row per test record |
| `person1_baseline/metrics.json` | The final full-data performance scores |
| `person1_baseline/figures/class_counts.png` | Training-set class distribution |
| `person1_baseline/figures/missing_values.png` | Missing-value overview of training features |
| `person1_baseline/dataset_summary.md` | Dataset counts, features, and attack-category observations |
| `person1_baseline/model_summary.md` | Generated methodology and detailed results |
| `person1_baseline/COMPLETION_GUIDE.md` | Reproduction and validation instructions |

The dashboard reads `results/p1.csv` when **Team results** is selected. Because these are historical records collected in a controlled environment, the results do not establish that the model is ready for live attack detection.

Do not commit `data/raw/`, `.venv/`, `scratch/`, or unexpected `.vscode/` files. Demo predictions are examples, not official experiment results.
