"""Predict the Hogwarts house of every student in a test dataset.

Usage:
    python -m srcs.logistic_regression.logreg_predict \
        dataset_test.csv [weights.json] [houses.csv]

The default weights file is models/weights.json and the prediction file is
houses.csv, formatted as follow:

    Index,Hogwarts House
    0,Gryffindor
    1,Hufflepuff
    ...
"""

import sys
from collections import Counter

import srcs.helper.csv_reader as ft_csv
from srcs.logistic_regression.logreg_predict_helper import *
from srcs.logistic_regression.logreg_train_helper import DEFAULT_WEIGHTS
from srcs.model.model import load_weights

USAGE: str = (
    "Usage: logreg_predict.py <dataset_test.csv> "
    "[weights.json] [houses.csv]"
)

def predict(argv: list[str]) -> int:
    """Parse the command line, predict the houses and write houses.csv."""
    if len(argv) == 2 and argv[1] in ("-h", "--help"):
        print(USAGE)
        return (0)
    if len(argv) not in (2, 3, 4):
        print(USAGE, file=sys.stderr)
        return (2)

    dataset_path: str = argv[1]
    weights_path: str = argv[2] if len(argv) >= 3 else DEFAULT_WEIGHTS
    output_path: str = argv[3] if len(argv) == 4 else DEFAULT_OUTPUT

    try:
        # Load the model
        model = load_weights(weights_path)

        # Load and parse the input dataset
        header, rows = ft_csv.load_csv(dataset_path)
        ft_csv.check_columns(header, model["features"], dataset_path)

        # Make predictions
        predictions = predict_houses(rows, model)
        write_predictions(rows, predictions, output_path)

    except ValueError as error:
        print(f"\033[91mError\033[0m: {error}", file=sys.stderr)
        return (1)

    # Print result
    counts: Counter[str] = Counter(predictions)
    summary = ", ".join(
        f"{house}: {counts[house]}"
        for house in model["houses"]
    )
    print(f"Predictions written to {output_path} ({len(predictions)} rows)")
    print(f"Distribution: {summary}")
    return (0)


if (__name__ == "__main__"):
    sys.exit(predict(sys.argv))
