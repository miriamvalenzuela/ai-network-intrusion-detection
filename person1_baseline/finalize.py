"""Check Person 1's real-data outputs and write the final project summaries.

Run from the repository root after analyze.py and train.py:
    python person1_baseline/finalize.py --train-rows-used 30000

This script does not train a model or change prediction CSV files.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
PERSON_DIR = ROOT / "person1_baseline"
RAW_DIR = ROOT / "data" / "raw"
RESULTS_PATH = ROOT / "results" / "p1.csv"
METRICS_PATH = PERSON_DIR / "metrics.json"
EXPECTED_TRAIN_ROWS = 175_341
EXPECTED_TEST_ROWS = 82_332
OUTPUT_COLUMNS = ["row_id", "y_true", "y_pred"]


def check_prediction_file(test_labels: pd.Series) -> pd.DataFrame:
    """Verify the output format, row order, and ground truth before reporting scores."""
    predictions = pd.read_csv(RESULTS_PATH)
    if predictions.columns.tolist() != OUTPUT_COLUMNS:
        raise ValueError(f"p1.csv must have exactly these columns: {OUTPUT_COLUMNS}")
    if len(predictions) != len(test_labels):
        raise ValueError("p1.csv must have one prediction for every official test record")
    if not predictions["row_id"].equals(pd.Series(range(len(predictions)), name="row_id")):
        raise ValueError("p1.csv row_id values must run from 0 to N-1 in test order")
    if predictions[["y_true", "y_pred"]].isna().any().any():
        raise ValueError("p1.csv contains missing prediction labels")
    if not all(predictions[col].isin([0, 1]).all() for col in ("y_true", "y_pred")):
        raise ValueError("p1.csv must contain only binary labels, 0 and 1")
    if not predictions["y_true"].reset_index(drop=True).equals(test_labels.reset_index(drop=True)):
        raise ValueError("p1.csv ground-truth labels do not match the official test CSV")
    return predictions


def compute_metrics(predictions: pd.DataFrame) -> dict:
    y_true, y_pred = predictions["y_true"], predictions["y_pred"]
    tn, fp, fn, tp = (int(x) for x in confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel())
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "true_normal": tn,
        "false_alarms": fp,
        "missed_attacks": fn,
        "detected_attacks": tp,
    }


def check_saved_metrics(actual: dict) -> None:
    """Guard against accidentally reporting numbers from a different training run."""
    saved = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    if saved.get("training_data") != "UNSW_NB15":
        raise ValueError("metrics.json is not marked as a real UNSW-NB15 run")
    if saved.get("test_rows") != EXPECTED_TEST_ROWS:
        raise ValueError("metrics.json has the wrong number of test records")
    for key in ("accuracy", "precision", "recall", "f1"):
        if key not in saved or abs(float(saved[key]) - actual[key]) > 0.000051:
            raise ValueError(f"{key} in metrics.json does not match p1.csv. Rerun train.py")


def write_summaries(train: pd.DataFrame, test: pd.DataFrame, actual: dict, used: int) -> None:
    train_counts = train["label"].value_counts().reindex([0, 1], fill_value=0)
    test_counts = test["label"].value_counts().reindex([0, 1], fill_value=0)
    feature_cols = [column for column in train if column not in {"id", "label", "attack_cat"}]
    missing = train.isna().sum().sort_values(ascending=False)
    missing = missing[missing > 0]
    missing_text = (
        ", ".join(f"`{col}` ({int(count):,})" for col, count in missing.head(5).items())
        if not missing.empty else "No blank values were detected by pandas in the training CSV."
    )

    attack_types = "Not available in the CSV."
    if "attack_cat" in train.columns:
        kinds = train.loc[train["label"] == 1, "attack_cat"].fillna("Unspecified")
        attack_types = ", ".join(
            f"{name} ({int(count):,})" for name, count in kinds.value_counts().items()
        )

    dataset_summary = f"""# UNSW-NB15 dataset summary

We used the prepared UNSW-NB15 CSV files rather than collecting live network traffic. Each row describes one network connection using features such as protocol, service, state, duration, packets, and byte counts. The dataset provides a binary label: 0 means normal traffic and 1 means an attack.

## Data checked

| Split | Total records | Normal | Attack |
| --- | ---: | ---: | ---: |
| Training | {len(train):,} | {int(train_counts[0]):,} | {int(train_counts[1]):,} |
| Testing | {len(test):,} | {int(test_counts[0]):,} | {int(test_counts[1]):,} |

- Raw training columns: **{len(train.columns)}**
- Input features after removing `id`, `label`, and `attack_cat`: **{len(feature_cols)}**
- Columns with the most missing values: {missing_text}
- Attack categories present in labeled attack records: {attack_types}

We kept the provided training and testing split so the models could be compared on the same test records. Results from this controlled historical dataset do not establish how a model would perform on live traffic.
"""
    (PERSON_DIR / "dataset_summary.md").write_text(dataset_summary, encoding="utf-8")

    model_summary = f"""# Logistic Regression baseline: final results

## Method

We trained a Logistic Regression classifier on **{used:,}** of the {len(train):,} official training records. The existing team pipeline removes `id`, `label`, and `attack_cat` from model inputs, imputes and scales numeric features, and one-hot encodes categorical features (`proto`, `service`, and `state`). Preprocessing is fitted using training data only. Logistic Regression uses `max_iter=1000` and `class_weight='balanced'`.

The held-out evaluation uses all **{len(test):,}** records in the official test CSV, with `1` as the attack class.

## Test-set performance

| Metric | Result |
| --- | ---: |
| Accuracy | {actual['accuracy']:.2%} |
| Precision (attack class) | {actual['precision']:.2%} |
| Recall (attack class) | {actual['recall']:.2%} |
| F1-score (attack class) | {actual['f1']:.2%} |
| Correct normal | {actual['true_normal']:,} |
| Detected attacks | {actual['detected_attacks']:,} |
| False alarms | {actual['false_alarms']:,} |
| Missed attacks | {actual['missed_attacks']:,} |

## Interpretation

Logistic Regression gives the team a simpler supervised baseline to compare with Random Forest, Linear SVM, and Isolation Forest. On this test set it flagged **{actual['false_alarms']:,}** normal records as attacks and missed **{actual['missed_attacks']:,}** attack records. Both error types matter: false alarms create unnecessary work, while missed attacks leave suspicious behavior undetected. We should compare these error counts alongside accuracy, precision, recall, and F1 rather than choosing a model from accuracy alone.

These results are from historical, labeled UNSW-NB15 records. We did not test live network monitoring or real-time attack prevention.

## Reproduction

From the repository root:

```powershell
.\\.venv\\Scripts\\python.exe person1_baseline/analyze.py
.\\.venv\\Scripts\\python.exe person1_baseline/train.py --max-train-rows {used if used != len(train) else 0}
.\\.venv\\Scripts\\python.exe person1_baseline/finalize.py --train-rows-used {used}
```

Outputs: `results/p1.csv`, `person1_baseline/metrics.json`, `person1_baseline/figures/`, and the Markdown summaries.
"""
    (PERSON_DIR / "model_summary.md").write_text(model_summary, encoding="utf-8")

    readme_path = PERSON_DIR / "README.md"
    if readme_path.exists():
        content = readme_path.read_text(encoding="utf-8")
        original = (
            "## Your notes (fill these in)\n\n"
            "Training rows used: TODO\n\n"
            "Accuracy: TODO | Precision: TODO | Recall: TODO | F1: TODO\n\n"
            "What I learned: TODO"
        )
        updated = (
            "## Completed run\n\n"
            f"Training rows used: {used:,}\n\n"
            f"Accuracy: {actual['accuracy']:.2%} | Precision: {actual['precision']:.2%} "
            f"| Recall: {actual['recall']:.2%} | F1: {actual['f1']:.2%}\n\n"
            f"There were {actual['false_alarms']:,} false alarms and "
            f"{actual['missed_attacks']:,} missed attacks on the held-out test set. "
            "See `model_summary.md` and `dataset_summary.md` for details."
        )
        if original in content:
            readme_path.write_text(content.replace(original, updated), encoding="utf-8")
        else:
            print("README.md has custom notes; left it unchanged.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--train-rows-used", type=int, default=30_000,
        help="Number of rows used in the most recent train.py run (default: 30000).",
    )
    args = parser.parse_args()
    if not 1 <= args.train_rows_used <= EXPECTED_TRAIN_ROWS:
        parser.error(f"--train-rows-used must be 1..{EXPECTED_TRAIN_ROWS}")

    train_path = RAW_DIR / "UNSW_NB15_training-set.csv"
    test_path = RAW_DIR / "UNSW_NB15_testing-set.csv"
    for required in (train_path, test_path, RESULTS_PATH, METRICS_PATH):
        if not required.is_file():
            raise FileNotFoundError(f"Missing {required}. Run the dataset download, analyze.py, and train.py first.")

    train = pd.read_csv(train_path, low_memory=False)
    test = pd.read_csv(test_path, low_memory=False)
    if len(train) != EXPECTED_TRAIN_ROWS or len(test) != EXPECTED_TEST_ROWS:
        raise ValueError("Expected the official prepared training (175341) and testing (82332) split")
    if "label" not in train or "label" not in test:
        raise ValueError("Both prepared CSVs must have a label column")
    test_labels = pd.to_numeric(test["label"], errors="raise").astype("int64")
    predictions = check_prediction_file(test_labels)
    actual = compute_metrics(predictions)
    check_saved_metrics(actual)

    for name in ("class_counts.png", "missing_values.png"):
        if not (PERSON_DIR / "figures" / name).is_file():
            raise FileNotFoundError(f"Missing figures/{name}. Run analyze.py first.")

    write_summaries(train, test, actual, args.train_rows_used)
    print("Verified the official 82,332-row prediction file and saved metrics.")
    print("Wrote dataset_summary.md and model_summary.md using actual results.")
    print("Accuracy: {accuracy:.2%} | Precision: {precision:.2%} | "
          "Recall: {recall:.2%} | F1: {f1:.2%}".format(**actual))
    print(f"False alarms: {actual['false_alarms']:,} | Missed attacks: {actual['missed_attacks']:,}")


if __name__ == "__main__":
    main()
