# Person 1 — Reproducing the Logistic Regression Results

The completed baseline uses the prepared UNSW-NB15 dataset. The **final committed predictions were produced using all 175,341 training rows**, with evaluation on the official 82,332-row test split. The 30,000-row configuration was an earlier experiment, not the final run.

## Requirements

From the repository root, install the packages in `requirements.txt` in the project's Python virtual environment. The prepared files belong at:

```text
data/raw/UNSW_NB15_training-set.csv
data/raw/UNSW_NB15_testing-set.csv
```

If either file is missing, run:

```powershell
.\.venv\Scripts\python.exe scripts/download_dataset.py
```

Do not commit the raw dataset files.

## Reproduce the final full-data run

Run these commands from the repository root:

```powershell
.\.venv\Scripts\python.exe person1_baseline/analyze.py
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 0
.\.venv\Scripts\python.exe person1_baseline/finalize.py --train-rows-used 175341
.\.venv\Scripts\python.exe scripts/validate_results.py
```

The `--max-train-rows 0` argument matters: it selects the entire training split. Without that flag, the starter script defaults to 30,000 rows. Both configurations evaluate the same 82,332 test records, but they produce different predictions and scores.

## Verified final results

| Item | Value |
| --- | ---: |
| Training rows | 175,341 |
| Test rows | 82,332 |
| Accuracy | 83.53% |
| Precision | 80.20% |
| Recall | 93.06% |
| F1-score | 86.15% |
| Correct normal | 26,588 |
| Detected attacks | 42,184 |
| False alarms | 10,412 |
| Missed attacks | 3,148 |

For the earlier **30,000-row** experiment, the scores were accuracy **83.99%**, precision **80.62%**, recall **93.37%**, and F1 **86.53%**. This earlier experiment is included in the README for comparison; it is not the current exported result.

## Output files and checks

- `results/p1.csv` — all 82,332 test predictions in `row_id,y_true,y_pred` format.
- `person1_baseline/metrics.json` — summary scores for the final predictions.
- `person1_baseline/figures/class_counts.png` and `missing_values.png` — dataset exploration charts.
- `person1_baseline/dataset_summary.md` — dataset statistics, including counts by attack category.
- `person1_baseline/model_summary.md` — method, confusion-matrix counts, and limitations.

`finalize.py` verifies the prediction file against the prepared test labels and checks the reported metrics. `scripts/validate_results.py` checks the shared CSV format and any other available team model results.

**Note on editing documentation:** `finalize.py` regenerates `dataset_summary.md` and `model_summary.md`. It preserves a README that already has custom notes, so the README's explanation of both experiments should be maintained manually.

## Using the results in the dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run person5_dashboard/app.py
```

Choose **Team results** in the sidebar and open **Logistic Regression** in Model Details. The dashboard calculates model scores and the confusion matrix from `results/p1.csv`.

These are offline results on historical UNSW-NB15 records. They should not be described as real-time detection performance. Avoid committing raw data, virtual environments, temporary outputs, or unexpected VS Code configuration files.
