from srcs.describe.ft_utils import *
from srcs.describe.describe_display import print_describe

import sys
import csv
import pandas

MISSING: tuple[str, ...] = ("", "nan", "NaN", "NAN")


def load_numeric_columns(path: str) -> dict[str, list[float]]:
    """Read a CSV and keep only the numeric columns, without missing values"""

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        header: list[str] = list(reader.fieldnames or [])
        rows: list[dict[str, str]] = list(reader)

    columns: dict[str, list[float]] = {}
    for name in header:

        # Get value from each row for each column
        raw: list[str] = []
        for row in rows:
            if (row[name] is not None and row[name].strip() not in MISSING):
                raw.append(row[name].strip())

        if (not raw):
            continue

        try:
            # fill columns with every values
            columns[name] = [float(v) for v in raw]
        except ValueError:
            continue # at least one value is not a number -> not numeric
    return (columns)


def describe_columns(
    columns: dict[str, list[float]]
) -> dict[str, dict[str, float]]:
    """Compute count, mean, std, min, quartiles and max for each column"""
    result: dict[str, dict[str, float]] = {}

    for name, values in columns.items():
        result[name] = {
            "Count": float(len(values)),
            "Mean": ft_mean(values),
            "Std": ft_std(values),
            "Min": ft_min(values),
            "25%": ft_percentile(values, 25),
            "50%": ft_percentile(values, 50),
            "75%": ft_percentile(values, 75),
            "Max": ft_max(values)
        }
    return (result)


def describe(path: str) -> None:
    try:
        columns = load_numeric_columns(path)
    except (OSError, csv.Error) as e:
        print(f"\033[91mError\033[0m: {e}")
        return

    if (not columns):
        print("\033[91mError\033[0m: no numeric column found")
        return

    print_describe(describe_columns(columns))


if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        print("\033[91mError\033[0m: Usage: make describe <dataset>")
        sys.exit(1)

    print("=== Real function ===")
    data = pandas.read_csv(sys.argv[1])
    print(data.describe())

    print("\n\n=== My function ===")
    describe(sys.argv[1])
