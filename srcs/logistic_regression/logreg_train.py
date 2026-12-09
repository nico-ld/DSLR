"""Train the Hogwarts houses classifier.

Usage:
    python -m srcs.logistic_regression.logreg_train \
        dataset_train.csv [weights.json] \
        [-a {batch,stochastic,mini-batch}] [-e EPOCHS] [-l LEARNING_RATE] \
        [-b BATCH_SIZE]

The program performs a one-vs-all logistic regression trained with gradient
descent and writes the weights to models/weights.json by default.
The default algorithm is batch gradient descent (mandatory part);
stochastic and mini-batch gradient descent are the bonus optimizers.
"""

import argparse
import sys

import srcs.helper.csv_reader as csv
from srcs.helper.hogwarts_constants import HOUSES, OPTIMIZED_FEATURES
from srcs.logistic_regression.logreg_helper import DEFAULT_WEIGHTS, build_matrix
from srcs.logistic_regression.logreg_train_helper import *
from srcs.model.model import save_weights


#create an independant binary model for each house
#it gives a score between 0 and 1 to each house, and create an array
#so that predict_labels can then see which house have the biggest score
def train_one_vs_all(
    matrix: list[list[float]],
    labels: list[int],
    houses: tuple[str, ...],
    learning_rate: float = DEFAULT_LEARNING_RATE,
    epochs: int = DEFAULT_EPOCHS,
    algorithm: str = DEFAULT_ALGORITHM,
    batch_size: int = DEFAULT_BATCH_SIZE,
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
            train_binary_classifier(
                matrix, targets, learning_rate, epochs, algorithm, batch_size
            )
        )
        print()

    # Clear Training log
    while (house_index >= 0):
        print("\r\033[0K\033[A", end="")
        house_index -= 1
    return (models)


def train(
    dataset_path: str,
    weights_path: str = DEFAULT_WEIGHTS,
    algorithm: str = DEFAULT_ALGORITHM,
    epochs: int = DEFAULT_EPOCHS,
    learning_rate: float = DEFAULT_LEARNING_RATE,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> int:
    """Load the dataset, train the models and save the weights."""

    if (algorithm not in ALGORITHMS):
        print(f"Error: unknown algorithm '{algorithm}'", file=sys.stderr)
        return (1)
    if (epochs <= 0 or learning_rate <= 0.0 or batch_size <= 0):
        print(
            "Error: epochs, learning rate and batch size must be positive",
            file=sys.stderr
        )
        return (1)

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

    details = f"{epochs} epochs, learning rate {learning_rate}"
    if (algorithm == "mini-batch"):
        details += f", batch size {batch_size}"

    print(f"Loaded {len(rows)} students from {dataset_path}")
    print(
        f"Training {len(HOUSES)} one-vs-all models with {algorithm} "
        f"gradient descent ({details})...\n"
    )

    models = train_one_vs_all(
        matrix, labels, HOUSES, learning_rate, epochs, algorithm, batch_size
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
            learning_rate=learning_rate,
            epochs=epochs,
            algorithm=algorithm,
            batch_size=batch_size if algorithm == "mini-batch" else None,
        )
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    print(f"Training accuracy: {train_accuracy * 100:.2f}%")
    print(f"Weights saved to {weights_path}")
    return (0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="logreg_train.py",
        description="Train a one-vs-all logistic regression on Hogwarts data.",
    )
    parser.add_argument("dataset", help="training dataset (csv)")
    parser.add_argument(
        "weights", nargs="?", default=DEFAULT_WEIGHTS,
        help=f"output weights file (default: {DEFAULT_WEIGHTS})",
    )
    parser.add_argument(
        "-a", "--algorithm", choices=ALGORITHMS, default=DEFAULT_ALGORITHM,
        help=f"gradient descent variant (default: {DEFAULT_ALGORITHM})",
    )
    parser.add_argument(
        "-e", "--epochs", type=int, default=DEFAULT_EPOCHS,
        help=f"number of epochs (default: {DEFAULT_EPOCHS})",
    )
    parser.add_argument(
        "-l", "--learning-rate", type=float, default=DEFAULT_LEARNING_RATE,
        help=f"learning rate (default: {DEFAULT_LEARNING_RATE})",
    )
    parser.add_argument(
        "-b", "--batch-size", type=int, default=DEFAULT_BATCH_SIZE,
        help=f"mini-batch size (default: {DEFAULT_BATCH_SIZE})",
    )
    return (parser.parse_args())


if (__name__ == "__main__"):
    args = parse_args()
    sys.exit(train(
        args.dataset,
        args.weights,
        args.algorithm,
        args.epochs,
        args.learning_rate,
        args.batch_size,
    ))
