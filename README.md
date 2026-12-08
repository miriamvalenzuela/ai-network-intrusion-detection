<p align="center">
  <img src="assets/header.svg" alt="AI Network Intrusion Detection System" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="assets/scikit-learn.svg" alt="Scikit-learn" height="28">
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Dataset-UNSW--NB15-0891B2?style=for-the-badge" alt="UNSW-NB15">
</p>

<p align="center">
  <img src="assets/statistics.svg" alt="Project statistics" width="100%">
</p>

A five-person AI class project comparing four machine learning approaches to detecting potentially malicious network traffic. We use the prepared [UNSW-NB15 dataset](https://research.unsw.edu.au/projects/unsw-nb15-dataset) to classify each test record as **normal (`0`)** or **attack (`1`)**, then bring the results together in a Streamlit dashboard.

This is an **offline evaluation of historical network records**, not a live network monitor or attack-prevention system. A prediction of `1` means the model flagged a record as suspicious; it is not proof of a real-world incident.

## Project at a glance

| Component | Code folder | Purpose |
| --- | --- | --- |
| Logistic Regression | `person1_baseline/` | Supervised baseline and dataset exploration |
| Random Forest | `person2_random_forest/` | Decision-tree ensemble; experiments with tree count and depth |
| Linear SVM | `person3_svm/` | Supervised linear decision boundary (`LinearSVC`) |
| Isolation Forest | `person4_isolation_forest/` | Anomaly detection trained on normal traffic only |
| Network Insights dashboard | `person5_dashboard/` | Compare predictions, inspect errors, filter and export records |

The models share dataset-loading, preprocessing, and export helpers in `project_utils/core.py`. Each model writes `results/p1.csv` through `results/p4.csv`, respectively, using the same test-row order. The dashboard reads those outputs; it does not train models or collect live network traffic.

## System architecture

<p align="center">
  <img src="assets/architecture.svg" alt="Machine learning system architecture" width="100%">
</p>

The system processes the prepared UNSW-NB15 dataset
through four independent machine learning approaches.
Each model exports aligned predictions for evaluation
and visualization in the Network Insights dashboard.

## Requirements and setup

- Python 3.11 or 3.12, Git, and the packages in `requirements.txt`.
- The two **prepared** UNSW-NB15 CSVs (download separately; they are not bundled with this code-only submission).
- Commands below are for Windows PowerShell, run from the repository root.

```powershell
# Clone the finished integration branch if starting from a new machine.
git clone --branch setup-starter https://github.com/miriamvalenzuela/ai-network-intrusion-detection.git
cd ai-network-intrusion-detection

# Create a virtual environment and install dependencies.
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/check_setup.py
```

Using `.venv\Scripts\python.exe` directly avoids changing PowerShell's execution policy. On macOS/Linux, create an environment with `python3 -m venv .venv`, then use `.venv/bin/python` in the commands below.

## Obtain the dataset

Try the project downloader:

```powershell
.\.venv\Scripts\python.exe scripts/download_dataset.py
```

If the download is unavailable, get the prepared training/testing CSVs from the [official dataset page](https://research.unsw.edu.au/projects/unsw-nb15-dataset) and save them using these exact paths:

```text
data/raw/UNSW_NB15_training-set.csv    # 175,341 records
data/raw/UNSW_NB15_testing-set.csv     # 82,332 records
```

The training data contains 56,000 normal and 119,341 attack records. The test data contains 37,000 normal and 45,332 attack records. The label is binary; the project does **not** predict specific attack categories. See `data/README.md` for dataset background and attribution.

## Reproduce the final model predictions

Run the scripts from the repository root after installing dependencies and downloading the prepared data. The commands below match the reported final experiments; do **not** omit the explicit full-data flag for Logistic Regression or Random Forest, since their script defaults select only 30,000 rows.

```powershell
# Optional dataset exploration and charts.
.\.venv\Scripts\python.exe person1_baseline/analyze.py

# Supervised models trained on all 175,341 training records.
.\.venv\Scripts\python.exe person1_baseline/train.py --max-train-rows 0
.\.venv\Scripts\python.exe person2_random_forest/train.py --max-train-rows 0
.\.venv\Scripts\python.exe person3_svm/train.py --max-train-rows 0

# Anomaly detector trained on 30,000 normal-only training records.
.\.venv\Scripts\python.exe person4_isolation_forest/train.py --max-train-rows 30000

# Check that all four exports have aligned test rows and labels.
.\.venv\Scripts\python.exe scripts/validate_results.py
```

Preprocessing is fitted on training records, then applied to the held-out test records. The shared helper removes `id`, `label`, and `attack_cat` from inputs; imputes and scales numeric features; and, for the supervised methods, imputes and one-hot encodes categorical features. Isolation Forest deliberately uses numeric features only. Individual model READMEs document the specific algorithms, hyperparameters, experiments, and limitations.

### Prediction file contract

All four model exports must contain exactly **82,332 rows** and three columns in unchanged test-row order:

```csv
row_id,y_true,y_pred
0,0,0
1,1,1
2,1,0
```

`row_id` is the original zero-based test position; `y_true` is the official label; `y_pred` is the model prediction. The validator checks labels and alignment across models. Training creates the `results/` directory automatically if needed.

## Launch and explore the dashboard

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s person5_dashboard/tests -v
.\.venv\Scripts\python.exe -m streamlit run person5_dashboard/app.py
```

Open `http://localhost:8501`. Select **Team results** to compare any valid `results/p*.csv` files; after generating all four files, Overview shows four models. **Model Details** includes confusion matrices, missed attacks, false alarms, filtered records, and CSV exports. The sidebar also provides light and dark themes. The dashboard can show a **Guided demo** only when its separate fabricated demonstration CSVs are present; demo results are never research findings. See `person5_dashboard/README.md` for details.

## Final evaluation on the prepared test set

These scores come from the team's recorded runs on the same 82,332-row official test split, **not** from the synthetic demo. Values are rounded to two decimals.

| Model | Accuracy | Precision | Attack recall | F1-score |
| --- | ---: | ---: | ---: | ---: |
| Logistic Regression | 83.53% | 80.20% | 93.06% | 86.15% |
| **Random Forest** | **91.12%** | **88.19%** | **96.83%** | **92.31%** |
| Linear SVM | 82.98% | 79.38% | 93.34% | 85.79% |
| Isolation Forest | 49.36% | 88.16% | 9.26% | 16.77% |

### Visual model comparison

<p align="center">
  <img src="assets/performance.svg" alt="Model F1-score comparison" width="100%">
</p>

Random Forest achieved the strongest reported balance of precision and attack recall. Isolation Forest produced comparatively few false alarms but missed many labeled attacks under the chosen numeric-only, normal-training setup. Its poor recall in this experiment does not imply that anomaly detection never works; it illustrates that different methods and settings can make very different mistakes.

**Limitations:** This is a controlled historical benchmark, not evidence that the models will work unchanged on current networks. Some exploratory parameter comparisons used the available test scores, which can make the selected result optimistic; independent validation and newer test data would be appropriate before any deployment. We also evaluated binary attack labels, not individual attack families.

## Repository structure

```text
README.md                      Project overview and reproduction instructions
requirements.txt               Python dependencies
QUICKSTART_WINDOWS.md          Additional setup notes (original team guide)
data/README.md                 Dataset sources and expected locations
project_utils/core.py          Shared loading, preprocessing, exports, metrics
scripts/                       Data download, environment check, validation
person1_baseline/              Logistic Regression and dataset analysis
person2_random_forest/         Random Forest and tuning notes
person3_svm/                   Linear SVM and parameter comparison
person4_isolation_forest/      Isolation Forest and anomaly experiments
person5_dashboard/             Streamlit application, CSS, tests, docs
results/                       Generated predictions (not in code-only ZIP)
docs/                          Team and project documentation
```

## Code-only assignment submission

The course requires **source code and documentation only**. Do not upload the raw/prepared dataset CSVs, `results/p*.csv`, `metrics.json`, synthetic demo CSVs, model weights, virtual environments, or caches in the submission ZIP. Although some generated results are available in the GitHub repository for team integration, the **assignment ZIP intentionally excludes them**. The included scripts regenerate the results after the dataset is downloaded.

After committing your final documentation, use `scripts/package_submission.py` to create the filtered ZIP from tracked repository files:

```powershell
.\.venv\Scripts\python.exe scripts/package_submission.py
```

The ZIP is written in your repository's parent directory by default. Review the printed file list before submitting it. The packaging script does not modify the repository. For Git workflows see `CONTRIBUTING.md`; for troubleshooting see `docs/TROUBLESHOOTING.md`.

## External tools and references

- [UNSW-NB15 dataset (UNSW Canberra)](https://research.unsw.edu.au/projects/unsw-nb15-dataset): prepared benchmark data, labels, and dataset background.
- [scikit-learn](https://scikit-learn.org/stable/): model estimators, preprocessing pipelines, and metrics.
- [pandas](https://pandas.pydata.org/docs/): tabular CSV loading and handling.
- [NumPy](https://numpy.org/doc/): array operations.
- [Matplotlib](https://matplotlib.org/stable/): dataset exploration charts.
- [Streamlit](https://docs.streamlit.io/): interactive model-results dashboard.
