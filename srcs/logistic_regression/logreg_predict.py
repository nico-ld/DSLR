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

import srcs.helper.csv_reader as ft_csv
from srcs.logistic_regression.logreg_helper import DEFAULT_WEIGHTS
from srcs.logistic_regression.logreg_predict_helper import *
from srcs.model.model import load_weights

USAGE: str = (
    "Usage: logreg_predict.py <dataset_test.csv> "
    "[weights.json] [houses.csv]"
)

def predict(
    dataset_path: str,
    weights_path: str = DEFAULT_WEIGHTS,
    output_path: str = DEFAULT_OUTPUT
) -> int:
    """Parse the command line, predict the houses and write houses.csv."""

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

    # Print Output path
    print(f"Predictions written to {output_path} ({len(predictions)} rows)")
    return (0)


if (__name__ == "__main__"):
    if len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help"):
        print(USAGE)
        sys.exit(0)
    if len(sys.argv) not in (2, 3, 4):
        print(USAGE, file=sys.stderr)
        sys.exit(2)

    predict(
        sys.argv[1],
        sys.argv[2] if len(sys.argv) == 3 else DEFAULT_WEIGHTS,
        sys.argv[3] if len(sys.argv) == 4 else DEFAULT_OUTPUT
    )
