import sys
from csv import Error as CsvError

import srcs.describe.describe_display as render
import srcs.helper.csv_reader as csv
import srcs.helper.ft_utils as ft


def describe_columns(
    columns: dict[str, list[float]]
) -> dict[str, dict[str, float]]:
    """Compute count, mean, std, min, quartiles and max for each column"""
    result: dict[str, dict[str, float]] = {}

    for name, values in columns.items():
        result[name] = {
            "Count": float(len(values)),
            "Mean": ft.mean(values),
            "Std": ft.std(values),
            "Min": ft.min(values),
            "25%": ft.percentile(values, 25),
            "50%": ft.percentile(values, 50),
            "75%": ft.percentile(values, 75),
            "Max": ft.max(values)
        }
    return (result)


def describe(path: str) -> None:
    try:
        columns = csv.load_numeric_columns(path)
    except (OSError, CsvError) as e:
        print(f"\033[91mError\033[0m: {e}")
        return

    if (not columns):
        print("\033[91mError\033[0m: no numeric column found")
        return

    render.print_describe(describe_columns(columns))


if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        print("\033[91mError\033[0m: Usage: make describe <dataset>")
        sys.exit(1)
    describe(sys.argv[1])
