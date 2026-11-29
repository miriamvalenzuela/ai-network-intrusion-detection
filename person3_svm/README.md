# Person 3 - Linear Support Vector Machine (SVM)

**Your job in plain English:** Train a model that separates normal and attack traffic using a decision boundary. We use scikit-learn's `LinearSVC` because a full kernel SVM may be too slow on this dataset.

## Start here

```powershell
python scripts/generate_sample_data.py
python person3_svm/train.py --data-dir data/sample
```

With the two official prepared CSV files in `data/raw/`:

```powershell
python person3_svm/train.py
```

The real run saves `results/p3.csv` and `person3_svm/metrics.json`. It starts on a reproducible subset of 30,000 training rows and always predicts the full real test set. Try `--max-train-rows 0` after the starter works if your computer has enough resources.

## Week 1 - Get set up

- [x] Run the sample version and read `train.py`.
- [x] Find where the script scales numeric columns and converts categorical columns into numbers.
- [x] Try a real-data run.

## Week 2 - Train SVM

- [x] Make `results/p3.csv` with the required three columns.
- [x] Change the `C` value in `LinearSVC(C=0.5, ...)` and observe the metrics.
- [x] If you see a convergence warning, mention it and consider a larger `max_iter`.

## Week 3 - Explain and submit

- [x] Record accuracy, precision, recall, F1 and the training-row count.
- [x] Write 3-5 sentences on the method, results and training speed.
- [x] Commit your code, notes and `results/p3.csv`.

## Your notes

Training rows used: 175,341 (all training rows) | Training time: about 5 seconds

Accuracy: 0.8298 | Precision: 0.7938 | Recall: 0.9334 | F1: 0.8579

C values tried (all rows):

| C | Accuracy | F1 |
|---|---|---|
| 0.01 | 0.8255 | 0.8552 |
| 0.1 | 0.8289 | 0.8573 |
| 0.5 (final) | 0.8298 | 0.8579 |
| 2 | 0.8299 | 0.8580 |
| 10 | 0.8301 | 0.8581 |

No convergence warnings at any C value.

What I learned: The linear SVM caught about 93% of attacks and trained on all 175,341 rows in about 5 seconds. Its weakness is false alarms: about 30% of normal traffic was flagged as an attack, so precision is 0.79. Changing C barely changed the results, which suggests the limit is the straight-line boundary itself. Normal and attack traffic are not cleanly separated by a straight line, which is likely why Random Forest scores higher.

Do not copy anything from the test set into training, including feature-scaling statistics.
