import sys
from csv import Error as CsvError

import srcs.describe.describe_display as render
import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft


def describe_columns(
    columns: dict[str, list[float]]
) -> dict[str, dict[str, float]]:
    """Compute count, mean, std, min, quartiles and max for each column

    columns: {feature, list of value}
    """
    result: dict[str, dict[str, float]] = {}

    for name, values in columns.items():
        values_amount: int = ft.count(values)
        min: float = ft.min(values)
        max: float = ft.max(values)

        result[name] = {
            "Count": values_amount,
            "Missing": len(values) - values_amount,
            "Mean": ft.mean(values),
            "Std": ft.std(values),
            "Min": min,
            "25%": ft.percentile(values, 25),
            "50%": ft.percentile(values, 50),
            "75%": ft.percentile(values, 75),
            "Max": max,
            "Range": max - min
        }
    return (result)


def describe(path: str) -> None:
    """Print somes informations about numeric feature from a csv

    path: the path to the csv
    """
    try:
        datas: tuple[list[str], dict[str, list[float]]] = (
            csv.load_features(path, True)
        )

        render.print_describe(describe_columns(datas[1]))
    except (OSError, CsvError, ValueError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return


if (__name__ == "__main__"):
    if (len(sys.argv) == 2):
        describe(sys.argv[1])
    else:
        print("\033[91mError\033[0m: Usage: make describe ARGS=<dataset>")
