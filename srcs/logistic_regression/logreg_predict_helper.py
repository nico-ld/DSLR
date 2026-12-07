"""Prediction utilities for the Hogwarts houses classifier.

The trained model is loaded from the JSON file written by logreg_train.py.
The test set is normalized with the training statistics stored in that file.
"""

import csv
from pathlib import Path

from srcs.helper.hogwarts_constants import HOUSES
from srcs.logistic_regression.logreg_helper import (
    build_matrix,
    linear_score,
)
from srcs.logistic_regression.visualizer import predict_visualizer

INDEX_COLUMN: str = "Index"

DEFAULT_OUTPUT: str = "houses.csv"
PREDICTION_HEADER: tuple[str, str] = ("Index", "Hogwarts House")


def predict_houses(rows: list[dict[str, str]], model: dict) -> list[str]:
    """Predict the house for each student

    rows: data for each student {feature: value}
    model: model weights

    Returns: a list of house (the house index corresponds to student index)
    """
    matrix = build_matrix(
        rows,
        tuple(model["features"]),
        model["means"],
        model["stds"],
    )

    # Get thetas corresponding to each house
    models: list[list[float]] = [model["thetas"][house] for house in model["houses"]]

    predictions: list[str] = []
    distribution: dict[str, int] = {house: 0 for house in HOUSES}

    for counter, features in enumerate(matrix):
        # The sigmoid is monotonic: its argmax is the argmax of theta^T x.
        scores = [
            linear_score(theta, features)
            for theta in models
        ]

        # Get the prediction
        predicted: str = model["houses"][scores.index(max(scores))]

        # Append the predicted house to the list of predictions
        predictions.append(predicted)

        # Visualizer
        distribution[predicted] += 1
        predict_visualizer(distribution, counter + 1)
    return (predictions)


def write_predictions(
    rows: list[dict[str, str]],
    predictions: list[str],
    path: str,
) -> None:
    """Write houses.csv with the format required.

    rows: data for each student from the original dataset
    prediction: list of house predicted
    path: path to output file
    """

    # Check if every student get a prediction
    if (len(rows) != len(predictions)):
        raise ValueError("one prediction is required per student")

    try:
        # Get the path to the output file, create dir if needed
        output: Path = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)

        with open(output, "w", newline="") as file:
            # Write header
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(PREDICTION_HEADER)

            # Write each prediction
            for position, (row, house) in enumerate(zip(rows, predictions)):
                index = (row.get(INDEX_COLUMN) or "").strip()
                writer.writerow([index if index else str(position), house])

    except OSError as error:
        raise ValueError(
            f"cannot write {path}: {error.strerror or error}"
        ) from error
