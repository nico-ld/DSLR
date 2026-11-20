"""Model and data utilities for the one-vs-all logistic regression."""

import csv
import json
import math
from operator import mul
from pathlib import Path

# Only the features that carry information about the houses are kept:
# - "Defense Against the Dark Arts" is an exact copy of "Astronomy"
#   (Defense = -Astronomy / 100 in the dataset);
# - "Arithmancy" and "Care of Magical Creatures" do not separate the houses.
# You cheeky dataset creators, i'll find where you live
FEATURES: tuple[str, ...] = (
    "Astronomy",
    "Herbology",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Charms",
    "Flying",
)

HOUSES: tuple[str, ...] = (
    "Gryffindor",
    "Hufflepuff",
    "Ravenclaw",
    "Slytherin",
)

LABEL_COLUMN: str = "Hogwarts House"
INDEX_COLUMN: str = "Index"

DEFAULT_WEIGHTS: str = "models/weights.json"
DEFAULT_LEARNING_RATE: float = 0.1
DEFAULT_EPOCHS: int = 1000

# Global to keep log(0) out of the loss computation.
# epsilon is used to clip probability in the interval [1e-12, 1 - 1e-12]
EPSILON: float = 1e-12


def load_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file and return its header and its rows."""
    try:
        with open(path, newline="") as file:
            #restval adds a blank line if a line as less fields than the header
            reader = csv.DictReader(file, restval="")
            # the [] also means None in python,
            # needed so we check if there's no header without crashing
            header = list(reader.fieldnames or [])
            rows: list[dict[str, str]] = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"{path}:{line_number}: too many fields")
                rows.append(row)
    except OSError as error:
        raise ValueError(
            f"cannot open {path}: {error.strerror or error}"
        ) from error
    except csv.Error as error:
        raise ValueError(f"{path}: {error}") from error

    if (not header):
        raise ValueError(f"{path}: empty file")
    if (not rows):
        raise ValueError(f"{path}: no data row")
    return (header, rows)


def check_columns(header: list[str], columns: list[str], path: str) -> None:
    """Raise error when a required column is missing from a CSV."""
    missing = [name for name in columns if name not in header]
    if (missing):
        raise ValueError(
            f"{path}: missing column(s): {', '.join(missing)}"
        )


def to_float(raw: str | None) -> float | None:
    """Convert a CSV cell to float, or return None if it is missing."""
    if (raw is None):
        return (None)
    text = raw.strip()
    if (not text or text.lower() == "nan"):
        return (None)
    try:
        value = float(text)
    except ValueError:
        return (None)
    return (value if math.isfinite(value) else None)

#yeah, awful signature, but it works ?
def compute_normalization(
    rows: list[dict[str, str]], features: tuple[str, ...]
) -> tuple[list[float], list[float]]:
    """Compute mean and standard deviation (stds) of each feature.

    The stats are saved with the weights,
    so the test set can be normalized exactly like the training set.
    """
    means: list[float] = []
    stds: list[float] = []

    for feature in features:
        values: list[float] = []
        for row in rows:
            value = to_float(row.get(feature, ""))
            #ignoring missing values
            if (value is not None):
                values.append(value)

        if (not values):
            raise ValueError(f"feature '{feature}' has no numeric value")

        mean = sum(values) / len(values)
        variance = sum((value - mean) ** 2 for value in values) / len(values)
        std = math.sqrt(variance)

        means.append(mean)
        stds.append(std if std > 0.0 else 1.0)
    return (means, stds)

#Normalizing is more than needed here, otherwise the gradient descent will freak out
#when we'll give it Ancients runes next to Herbology, considering the difference in ranges
def build_matrix(
    rows: list[dict[str, str]],
    features: tuple[str, ...],
    means: list[float],
    stds: list[float],
) -> list[list[float]]:
    """Build the normalized feature matrix.

    A missing value is replaced by the feature mean (becomes 0 after
    standardization).
    """
    if (len(features) != len(means) or len(features) != len(stds)):
        raise ValueError("features, means and stds must have the same length")

    matrix: list[list[float]] = []
    for row in rows:
        values: list[float] = []
        for index, feature in enumerate(features):
            value = to_float(row.get(feature, ""))
            if (value is None):
                value = means[index]
            values.append((value - means[index]) / stds[index])
        matrix.append(values)
    return (matrix)


def extract_labels(
    rows: list[dict[str, str]], houses: tuple[str, ...]
) -> list[int]:
    """Turn house column into one integer per student."""
    labels: list[int] = []
    for line_number, row in enumerate(rows, start=2):
        house = (row.get(LABEL_COLUMN) or "").strip()
        if (house not in houses):
            raise ValueError(
                f"row {line_number}: unknown or missing house '{house}'"
            )
        labels.append(houses.index(house))
    return (labels)


#of course, sigmoid is needed for going from a linear to a logistic regression
def sigmoid(value: float) -> float:
    """Logistic function g(z) = 1 / (1 + e^-z), with overflow protection."""
    if (value < -35.0):
        return (0.0)
    if (value > 35.0):
        return (1.0)
    return (1.0 / (1.0 + math.exp(-value)))

#linear regression calculus
def linear_score(theta: list[float], features: list[float]) -> float:
    """Compute theta^T x, where theta[0] is the intercept."""
    return (theta[0] + sum(map(mul, theta[1:], features)))

#calculate the probabilistic error on a set of exemples
#it's called on each epoch to check that the cost function diminish and we're not overfiting
#using log to harshly penalized how confident the model is on prediction
def logistic_loss(
    theta: list[float], matrix: list[list[float]], targets: list[float]
) -> float:
    """Binary cross-entropy loss for one house (the subject's J(theta))."""
    if (not matrix):
        return (0.0)

    total = 0.0
    for features, target in zip(matrix, targets):
        probability = sigmoid(linear_score(theta, features))
        probability = min(max(probability, EPSILON), 1.0 - EPSILON)
        total -= (
            target * math.log(probability)
            + (1.0 - target) * math.log(1.0 - probability)
        )
    return (total / len(matrix))

#apply the gradient descent on batches to adjust a binary model
#that's what we call a batch gradient descent
#this is the learning function, giving the theta, answer the question "does this weird kid belong to this house ?"
def train_binary_classifier(
    matrix: list[list[float]],
    targets: list[float],
    learning_rate: float = DEFAULT_LEARNING_RATE,
    epochs: int = DEFAULT_EPOCHS,
) -> list[float]:
    """Fit one logistic model with batch gradient descent.

    The update is the partial derivative given in the subject:
        theta_j -= learning_rate * (1 / m) * sum((h(x_i) - y_i) * x_ij)
    """
    if (not matrix):
        raise ValueError("cannot train on an empty dataset")

    samples = len(matrix)
    dimensions = len(matrix[0])
    theta = [0.0] * (dimensions + 1)

    # Transposing once makes the gradient computation faster.
    columns = list(zip(*matrix))

    for _ in range(epochs):
        errors = [
            sigmoid(linear_score(theta, features)) - target
            for features, target in zip(matrix, targets)
        ]
        gradient = [sum(errors)]
        gradient.extend(sum(map(mul, errors, column)) for column in columns)

        for index, value in enumerate(gradient):
            theta[index] -= learning_rate * value / samples
    return (theta)

#create an independant binary model for each house
#it gives a score between 0 and 1 to each house, and create an array
#so that predict_labels can then see which house have the biggest score
def train_one_vs_all(
    matrix: list[list[float]],
    labels: list[int],
    houses: tuple[str, ...],
    learning_rate: float = DEFAULT_LEARNING_RATE,
    epochs: int = DEFAULT_EPOCHS,
) -> list[list[float]]:
    """Train one binary model per house (one-vs-rest)."""
    models: list[list[float]] = []
    for house_index in range(len(houses)):
        targets = [
            1.0 if label == house_index else 0.0
            for label in labels
        ]
        models.append(
            train_binary_classifier(matrix, targets, learning_rate, epochs)
        )
    return (models)

#check which house have the biggest theta vector, aka the house the weird kid should belong to
def predict_labels(
    matrix: list[list[float]], models: list[list[float]]
) -> list[int]:
    """Return the index of the most likely house for each student."""
    predictions: list[int] = []
    for features in matrix:
        scores = [linear_score(theta, features) for theta in models]
        predictions.append(max(range(len(scores)), key=scores.__getitem__))
    return (predictions)

#gives the global accuracy score, so how many weird kids we gave the correct house to
def accuracy(predictions: list[int], labels: list[int]) -> float:
    """Return the ratio of correctly classified students."""
    if (not labels):
        return (0.0)
    correct = sum(
        1 for prediction, label in zip(predictions, labels)
        if prediction == label
    )
    return (correct / len(labels))


def save_weights(
    path: str,
    features: tuple[str, ...],
    houses: tuple[str, ...],
    means: list[float],
    stds: list[float],
    models: list[list[float]],
    learning_rate: float,
    epochs: int,
    samples: int,
) -> None:
    """Write the trained weights and preprocessing data as JSON."""
    payload = {
        "features": list(features),
        "houses": list(houses),
        "normalization": {
            "means": means,
            "stds": stds,
        },
        "thetas": {
            house: theta
            for house, theta in zip(houses, models)
        },
        "training": {
            "algorithm": "batch gradient descent",
            "learning_rate": learning_rate,
            "epochs": epochs,
            "samples": samples,
        },
    }

    try:
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w") as file:
            json.dump(payload, file, indent=2, allow_nan=False)
            file.write("\n")
    except OSError as error:
        raise ValueError(
            f"cannot write {path}: {error.strerror or error}"
        ) from error
