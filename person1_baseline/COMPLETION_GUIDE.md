# Person 1: Logistic Regression completion

The repository already contains `analyze.py`, `train.py`, and the team's shared `project_utils/core.py`. This addition verifies the final CSV and fills in Person 1's written results using the model's actual output. It does not replace or modify the team's other models or dashboard.

## Run from the repository root

Use Python from the existing virtual environment; no PowerShell activation is needed.

```powershell
# Dataset: data/raw/UNSW_NB15_training-set.csv and UNSW_NB15_testing-set.csv
.\.venv\Scripts\python.exe scripts/download_dataset.py

# Explore the official training records and create two figures.
.\.venv\Scripts\python.exe person1_baseline/analyze.py

# Train using the same 30,000-row starter configuration as the other models.
# All 82,332 official test rows are still evaluated.
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 30000

# Check the results and write the summaries from the actual labels and predictions.
.\.venv\Scripts\python.exe person1_baseline/finalize.py --train-rows-used 30000

# Check the CSV format and compatibility with other available model files.
.\.venv\Scripts\python.exe scripts/validate_results.py
```

If the data files are already present and valid, the downloader skips downloading them. If the mirror is inaccessible, get the prepared training/testing CSVs from the UNSW-NB15 dataset page and place them in `data/raw/` with the expected filenames. Do not commit them.

## Optional: full training data

For a full-data run, replace the two model-related commands with:

```powershell
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 0
.\.venv\Scripts\python.exe person1_baseline/finalize.py --train-rows-used 175341
```

The completion script checks that the metric values in `metrics.json` are consistent with every row of `results/p1.csv`. It also checks that the prediction ground truth exactly matches the prepared official test CSV and that the EDA charts were generated.

## Files that should be committed

- `results/p1.csv` — real, 82,332-row prediction export with `row_id,y_true,y_pred`
- `person1_baseline/metrics.json` — actual test scores
- `person1_baseline/figures/class_counts.png` — real-data class distribution
- `person1_baseline/figures/missing_values.png` — real-data missing-value chart
- `person1_baseline/dataset_summary.md` — observed dataset statistics and limitations
- `person1_baseline/model_summary.md` — model method and observed test metrics
- `person1_baseline/README.md` — starter TODO fields filled when still untouched
- `person1_baseline/finalize.py` and this guide — reproducibility

The existing tracked `train.py` and `analyze.py` remain unchanged. Review the generated summaries and figures before submitting. If `README.md` already contains custom edits, `finalize.py` leaves it untouched; update its results section yourself using `model_summary.md`.

Do not commit `data/raw/`, `.venv/`, `scratch/`, or unexpected `.vscode/` files. Do not confuse synthetic sample metrics with official results.
