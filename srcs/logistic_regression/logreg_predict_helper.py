"""Prediction utilities for the Hogwarts houses classifier.

The trained model is loaded from the JSON file written by logreg_train.py.
The test set is normalized with the training statistics stored in that file.
"""

import csv
import json
import math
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

#helper for load_weights
def float_list(values: object, name: str) -> list[float]:
    """Validate a JSON list of numbers and return it as a list of floats."""
    if (not isinstance(values, list)):
        raise ValueError(f"invalid weights file: '{name}' must be a list")

    numbers: list[float] = []
    for value in values:
        if (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise ValueError(
                f"invalid weights file: '{name}' must contain numbers"
            )
        number = float(value)
        if (not math.isfinite(number)):
            raise ValueError(
                f"invalid weights file: '{name}' contains a non-finite number"
            )
        numbers.append(number)
    return (numbers)

#load, validate and normalize json struct of a trained model
def load_weights(path: str) -> dict:
    """Load the weights file and check that it has the expected structure."""
    try:
        with open(path) as file:
            payload = json.load(file)
    except OSError as error:
        raise ValueError(
            f"cannot open {path}: {error.strerror or error}. "
            "Run logreg_train.py first"
        ) from error
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path} is not a valid weights file: {error.msg}"
        ) from error

    if (not isinstance(payload, dict)):
        raise ValueError(f"{path} is not a valid weights file")

    features = payload.get("features")
    houses = payload.get("houses")
    normalization = payload.get("normalization")
    thetas = payload.get("thetas")

    if (not isinstance(features, list) or not features
            or not all(isinstance(name, str) for name in features)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'features' field"
        )
    if (not isinstance(houses, list) or not houses
            or not all(isinstance(house, str) for house in houses)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'houses' field"
        )
    if (len(set(houses)) != len(houses)):
        raise ValueError(
            f"{path} is not a valid weights file: duplicate house names"
        )
    if (not isinstance(normalization, dict)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'normalization' field"
        )
    if (not isinstance(thetas, dict)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'thetas' field"
        )

    means = float_list(normalization.get("means"), "normalization.means")
    stds = float_list(normalization.get("stds"), "normalization.stds")
    if (len(means) != len(features) or len(stds) != len(features)):
        raise ValueError(
            f"{path} is not a valid weights file: normalization size mismatch"
        )
    if (any(std <= 0.0 for std in stds)):
        raise ValueError(
            f"{path} is not a valid weights file: non-positive standard "
            "deviation"
        )
    if (set(thetas) != set(houses)):
        raise ValueError(
            f"{path} is not a valid weights file: theta/house mismatch"
        )

    models: dict[str, list[float]] = {}
    for house in houses:
        theta = float_list(thetas[house], f"thetas.{house}")
        if (len(theta) != len(features) + 1):
            raise ValueError(
                f"{path} is not a valid weights file: bad theta size "
                f"for {house}"
            )
        models[house] = theta

    return ({
        "features": features,
        "houses": houses,
        "means": means,
        "stds": stds,
        "thetas": models,
    })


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
