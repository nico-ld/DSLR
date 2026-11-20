"""Train the Hogwarts houses classifier.

Usage:
    python -m srcs.logistic_regression.logreg_train \
        dataset_train.csv [weights.json]

The program performs a one-vs-all logistic regression trained with batch
gradient descent and writes the weights to models/weights.json by default.
"""

import sys

try:
    from srcs.logistic_regression.logreg_train_helper import (
        DEFAULT_EPOCHS,
        DEFAULT_LEARNING_RATE,
        DEFAULT_WEIGHTS,
        FEATURES,
        HOUSES,
        LABEL_COLUMN,
        accuracy,
        build_matrix,
        check_columns,
        compute_normalization,
        extract_labels,
        load_csv,
        logistic_loss,
        predict_labels,
        save_weights,
        train_one_vs_all,
    )
except ModuleNotFoundError:
    # Allows running the file directly: python srcs/.../logreg_train.py ...
    from logreg_train_helper import (
        DEFAULT_EPOCHS,
        DEFAULT_LEARNING_RATE,
        DEFAULT_WEIGHTS,
        FEATURES,
        HOUSES,
        LABEL_COLUMN,
        accuracy,
        build_matrix,
        check_columns,
        compute_normalization,
        extract_labels,
        load_csv,
        logistic_loss,
        predict_labels,
        save_weights,
        train_one_vs_all,
    )

USAGE: str = (
    "Usage: logreg_train.py <dataset_train.csv> [weights.json]"
)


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


def main(argv: list[str]) -> int:
    """Parse the command line, train the models and save the weights."""
    if len(argv) == 2 and argv[1] in ("-h", "--help"):
        print(USAGE)
        return (0)
    if len(argv) not in (2, 3):
        print(USAGE, file=sys.stderr)
        return (2)

    dataset_path = argv[1]
    weights_path = argv[2] if len(argv) == 3 else DEFAULT_WEIGHTS

    try:
        header, rows = load_csv(dataset_path)
        check_columns(header, [LABEL_COLUMN, *FEATURES], dataset_path)

        means, stds = compute_normalization(rows, FEATURES)
        matrix = build_matrix(rows, FEATURES, means, stds)
        labels = extract_labels(rows, HOUSES)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    print(f"Loaded {len(rows)} students from {dataset_path}")
    print(
        f"Training {len(HOUSES)} one-vs-all models with batch gradient "
        f"descent ({DEFAULT_EPOCHS} epochs, learning rate "
        f"{DEFAULT_LEARNING_RATE})..."
    )

    models = train_one_vs_all(
        matrix, labels, HOUSES, DEFAULT_LEARNING_RATE, DEFAULT_EPOCHS
    )
    print_losses(matrix, labels, models)

    predictions = predict_labels(matrix, models)
    train_accuracy = accuracy(predictions, labels)

    try:
        save_weights(
            weights_path,
            FEATURES,
            HOUSES,
            means,
            stds,
            models,
            DEFAULT_LEARNING_RATE,
            DEFAULT_EPOCHS,
            len(rows),
        )
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    print(f"Training accuracy: {train_accuracy * 100:.2f}%")
    print(f"Weights saved to {weights_path}")
    return (0)


if (__name__ == "__main__"):
    sys.exit(main(sys.argv))
