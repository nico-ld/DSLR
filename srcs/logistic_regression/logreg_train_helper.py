"""Model and data utilities for the one-vs-all logistic regression."""

import math
from operator import mul

import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft
from srcs.helper.hogwarts_constants import HOUSES
from srcs.logistic_regression.logreg_helper import linear_score

LABEL_COLUMN: str = "Hogwarts House"

DEFAULT_LEARNING_RATE: float = 0.1
DEFAULT_EPOCHS: int = 1000

# Global to keep log(0) out of the loss computation.
# epsilon is used to clip probability in the interval [1e-12, 1 - 1e-12]
EPSILON: float = 1e-12


def compute_normalization(
    rows: list[dict[str, str]], features: tuple[str, ...]
) -> tuple[list[float], list[float]]:
    """Compute mean and standard deviation (stds) of each feature.

    The stats are saved with the weights,
    so the test set can be normalized exactly like the training set.
    """
    means: list[float] = []
    stds: list[float] = []

    print("Normalization\033[s...", end="", flush=True)
    for feature in features:
        values: list[float] = []
        for row in rows:
            value = csv.to_float(row.get(feature, ""))
            #ignoring missing values
            if (value is not None):
                values.append(value)

        if (not values):
            raise ValueError(f"feature '{feature}' has no numeric value")

        means.append(ft.mean(values))

        std: float = ft.std(values)
        stds.append(std if std > 0.0 else 1.0)

    print("\033[u   \033[92m Done !\033[0m")
    return (means, stds)
#Normalizing is more than needed here, otherwise the gradient descent will freak out
#when we'll give it Ancients runes next to Herbology, considering the difference in ranges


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
        probability = ft.sigmoid(linear_score(theta, features))
        probability = min(max(probability, EPSILON), 1.0 - EPSILON)
        total -= (
            target * math.log(probability)
            + (1.0 - target) * math.log(1.0 - probability)
        )
    return (total / len(matrix))


def print_losses(
    matrix: list[list[float]],
    labels: list[int],
    models: list[list[float]],
) -> None:
    """Print the final binary loss of each house model."""
    for house_index, (house, theta) in enumerate(zip(HOUSES, models)):
        targets = [
            1.0 if label == house_index else 0.0
            for label in labels
        ]
        print(f"  {house:<12} loss={logistic_loss(theta, matrix, targets):.4f}")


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

    print(f"\033[s(0/{epochs})", end="")
    for epoch in range(epochs):
        errors = [
            ft.sigmoid(linear_score(theta, features)) - target
            for features, target in zip(matrix, targets)
        ]
        gradient = [sum(errors)]
        gradient.extend(sum(map(mul, errors, column)) for column in columns)

        for index, value in enumerate(gradient):
            theta[index] -= learning_rate * value / samples

        print(f"\033[u\033[0K({epoch}/{epochs})", end="", flush=True)
    return (theta)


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
