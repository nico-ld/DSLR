"""Train the Hogwarts houses classifier.

Usage:
    python -m srcs.logistic_regression.logreg_train \
        dataset_train.csv [weights.json]

The program performs a one-vs-all logistic regression trained with batch
gradient descent and writes the weights to models/weights.json by default.
"""

import sys

import srcs.helper.csv_reader as csv
from srcs.helper.hogwarts_constants import HOUSES, OPTIMIZED_FEATURES
from srcs.logistic_regression.logreg_helper import DEFAULT_WEIGHTS, build_matrix
from srcs.logistic_regression.logreg_train_helper import *
from srcs.model.model import save_weights

USAGE: str = (
    "Usage: logreg_train.py <dataset_train.csv> [weights.json]"
)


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

        print(
            f"\r\033[0K Training for {houses[house_index]}... ",
            end="", flush=True
        )

        models.append(
            train_binary_classifier(matrix, targets, learning_rate, epochs)
        )

    print("\r\033[0K", end="")
    return (models)


def train(dataset_path: str, weights_path: str = DEFAULT_WEIGHTS) -> int:
    """Parse the command line, train the models and save the weights."""

    try:
        # Load and parse the dataset
        header, rows = csv.load_csv(dataset_path)
        csv.check_columns(
            header, [LABEL_COLUMN, *OPTIMIZED_FEATURES], dataset_path
        )

        means, stds = compute_normalization(rows, OPTIMIZED_FEATURES)
        matrix = build_matrix(rows, OPTIMIZED_FEATURES, means, stds)
        labels = extract_labels(rows, HOUSES)
        print()

    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    print(f"Loaded {len(rows)} students from {dataset_path}")
    print(
        f"Training {len(HOUSES)} one-vs-all models with batch gradient "
        f"descent ({DEFAULT_EPOCHS} epochs, learning rate "
        f"{DEFAULT_LEARNING_RATE})...\n"
    )

    models = train_one_vs_all(
        matrix, labels, HOUSES, DEFAULT_LEARNING_RATE, DEFAULT_EPOCHS
    )

    print_losses(matrix, labels, models)
    print()

    predictions = predict_labels(matrix, models)
    train_accuracy = accuracy(predictions, labels)

    try:
        save_weights(
            weights_path,
            means,
            stds,
            models,
            len(rows),
        )
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    print(f"Training accuracy: {train_accuracy * 100:.2f}%")
    print(f"Weights saved to {weights_path}")
    return (0)


if (__name__ == "__main__"):
    if len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help"):
        print(USAGE)
        sys.exit(0)
    if len(sys.argv) not in (2, 3):
        print(USAGE, file=sys.stderr)
        sys.exit(2)

    train(
        sys.argv[1],
        sys.argv[2] if len(sys.argv) == 3 else DEFAULT_WEIGHTS
    )
