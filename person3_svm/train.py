"""Person 3: linear Support Vector Machine intrusion classifier."""
from pathlib import Path
import sys
import argparse
import time
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_utils.core import load_data, preprocess_for, select_training_rows, save_results


def main():
    parser = argparse.ArgumentParser(description="Person 3: linear SVM")
    parser.add_argument("--data-dir", default="data/raw")
    parser.add_argument("--max-train-rows", type=int, default=0,
                        help="Training subset size; 0=use all training rows")
    args = parser.parse_args()
    X_train, y_train, X_test, y_test, _, _ = load_data(args.data_dir)
    X_train, y_train = select_training_rows(X_train, y_train, args.max_train_rows)
    model = Pipeline([
        ("prepare", preprocess_for(X_train)),
        ("classifier", LinearSVC(C=0.5, class_weight="balanced", max_iter=5000, dual="auto")),
    ])
    print(f"Training linear SVM model on {len(X_train):,} rows...")
    start = time.perf_counter()
    model.fit(X_train, y_train)
    print(f"Training took {time.perf_counter() - start:.1f} seconds")
    predictions = model.predict(X_test)
    save_results(y_test, predictions, args.data_dir, 3, "person3_svm")
    # Tried C = 0.01, 0.1, 0.5, 2 and 10; results barely changed, so C=0.5 is kept (see README).


if __name__ == "__main__":
    main()
