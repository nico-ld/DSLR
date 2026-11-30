import sys
from csv import Error as CsvError

import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft
from srcs.logistic_regression.logreg_train_helper import HOUSES

FEATURES: tuple[str, ...] = (
    "Arithmancy",
    "Astronomy",
    "Herbology",
    "Defense Against the Dark Arts",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Care of Magical Creatures",
    "Charms",
    "Flying",
)


def sort_in_house(
    header: list[str], rows: list[dict[str, str]], path: str, house: str
) -> dict[str, float]:
    """Sort scores from a given house in a dict: {feature, score deviance}"""
    tmp: dict[str, list[float]] = {feature: [] for feature in FEATURES}

    for row in rows:
        # Check if there is every expected columns for the wanted house
        try:
            csv.check_columns(header, list(row.keys()), path)
            if (row["Hogwarts House"] != house):
                raise ValueError
        except ValueError:
            continue

        # Add value of each feature in right column
        for column, value in row.items():
            if (column in FEATURES):
                converted: float | None = csv.to_float(value)
                tmp[column].append(
                    float('NaN') if converted is None else converted
                )

    ret: dict[str, float] = {}
    for feature in FEATURES:
        ret[feature] = ft.std(tmp[feature])

    return (ret)


def histogram(path: str = "data/dataset_train.csv") -> None:
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)
    except (OSError, CsvError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

    datas_sorted: dict[str, dict[str, float]] = {}
    for house in HOUSES:
        datas_sorted[house] = sort_in_house(
            datas[0], datas[1], path, house
        )

    for house, features in datas_sorted.items():
        print(f"{house} scores deviance : ")
        for column, deviance in features.items():
            print(f"Feature: {column} -> {deviance}")
        print("\n\n=================\n\n")


if (__name__ == "__main__"):
    if (len(sys.argv) > 1):
        histogram(sys.argv[1])
    else:
        histogram()