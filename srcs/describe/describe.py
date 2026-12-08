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
        result[name] = {
            "Count": ft.count(values),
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
        print("\033[91mError\033[0m: Usage: make describe <dataset>")
