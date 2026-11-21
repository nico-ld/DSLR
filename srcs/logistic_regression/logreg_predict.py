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

try:
    from srcs.logistic_regression.logreg_predict_helper import (
        DEFAULT_OUTPUT,
        load_weights,
        predict_houses,
        write_predictions,
    )
    from srcs.logistic_regression.logreg_train_helper import (
        DEFAULT_WEIGHTS,
        check_columns,
        load_csv,
    )
except ModuleNotFoundError:
    # Allows running the file directly: python srcs/.../logreg_predict.py ...
    from logreg_predict_helper import (
        DEFAULT_OUTPUT,
        load_weights,
        predict_houses,
        write_predictions,
    )
    from logreg_train_helper import (
        DEFAULT_WEIGHTS,
        check_columns,
        load_csv,
    )

USAGE: str = (
    "Usage: logreg_predict.py <dataset_test.csv> "
    "[weights.json] [houses.csv]"
)

def main(argv: list[str]) -> int:
    """Parse the command line, predict the houses and write houses.csv."""
    if len(argv) == 2 and argv[1] in ("-h", "--help"):
        print(USAGE)
        return (0)
    if len(argv) not in (2, 3, 4):
        print(USAGE, file=sys.stderr)
        return (2)

    dataset_path = argv[1]
    weights_path = argv[2] if len(argv) >= 3 else DEFAULT_WEIGHTS
    output_path = argv[3] if len(argv) == 4 else DEFAULT_OUTPUT

    try:
        model = load_weights(weights_path)
        header, rows = load_csv(dataset_path)
        check_columns(header, model["features"], dataset_path)
        predictions = predict_houses(rows, model)
        write_predictions(rows, predictions, output_path)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return (1)

    counts = Counter(predictions)
    summary = ", ".join(
        f"{house}: {counts[house]}"
        for house in model["houses"]
    )
    print(f"Predictions written to {output_path} ({len(predictions)} rows)")
    print(f"Distribution: {summary}")
    return (0)


if (__name__ == "__main__"):
    sys.exit(main(sys.argv))
