"""Prediction utilities for the Hogwarts houses classifier.

The trained model is loaded from the JSON file written by logreg_train.py.
The test set is normalized with the training statistics stored in that file.
"""

import csv
from pathlib import Path

try:
    from srcs.logistic_regression.logreg_train_helper import (
        INDEX_COLUMN,
        build_matrix,
        linear_score,
    )
except ModuleNotFoundError:
    # Allows running the file directly: python srcs/.../logreg_predict.py ...
    from logreg_train_helper import (
        INDEX_COLUMN,
        build_matrix,
        linear_score,
    )

DEFAULT_OUTPUT: str = "houses.csv"
PREDICTION_HEADER: tuple[str, str] = ("Index", "Hogwarts House")


def predict_houses(rows: list[dict[str, str]], model: dict) -> list[str]:
    """Return the most likely house for every row of the test set."""
    matrix = build_matrix(
        rows,
        tuple(model["features"]),
        model["means"],
        model["stds"],
    )
    models = [model["thetas"][house] for house in model["houses"]]

    predictions: list[str] = []
    for features in matrix:
        # The sigmoid is monotonic: its argmax is the argmax of theta^T x.
        scores = [
            linear_score(theta, features)
            for theta in models
        ]
        predictions.append(model["houses"][scores.index(max(scores))])
    return (predictions)


def write_predictions(
    rows: list[dict[str, str]],
    predictions: list[str],
    path: str,
) -> None:
    """Write houses.csv with the format required."""
    if (len(rows) != len(predictions)):
        raise ValueError("one prediction is required per student")

    try:
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(PREDICTION_HEADER)
            for position, (row, house) in enumerate(zip(rows, predictions)):
                index = (row.get(INDEX_COLUMN) or "").strip()
                writer.writerow([index if index else str(position), house])
    except OSError as error:
        raise ValueError(
            f"cannot write {path}: {error.strerror or error}"
        ) from error
