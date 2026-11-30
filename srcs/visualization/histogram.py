import sys
from csv import Error as CsvError

import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft
from srcs.logistic_regression.logreg_train_helper import HOUSES

FEATURES: tuple[str, ...] = (
    "Arithmancy",
    "Astronomy",
    "Herbology",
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


def split_houses(
    header: list[str], rows: list[dict[str, str]], path: str
) -> dict[str, list[dict[str, float]]]:
    ret: dict[str, list[dict[str, float]]] = {
        "Gryffindor": [],
        "Hufflepuff": [],
        "Ravenclaw": [],
        "Slytherin": [],
    }

    invalid_rows: int = 0
    for row in rows:
        # Check if there is every expected columns
        try:
            csv.check_columns(header, list(row.keys()), path)
        except ValueError:
            invalid_rows += 1
            continue

        # Check if house is valid
        if (row["Hogwarts House"] not in HOUSES):
            invalid_rows += 1
            continue

        # Add values by row if every values is correct
        try:
            tmp: dict[str, float] = {}
            for column, value in row.items():
                if (column not in FEATURES):
                    continue

                converted: float | None = csv.to_float(value)
                tmp[column] = float('NaN') if converted is None else converted

            ret[row["Hogwarts House"]].append(tmp)
        except ValueError:
            invalid_rows += 1


    if (invalid_rows > 0):
        print(f"\033[33m[WARNING] -\033[0m {invalid_rows} rows have been ignored (invalid formats)")
    return (ret)


def histogram(path: str = "data/dataset_train.csv") -> None:
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)
    except (OSError, CsvError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

    splited: dict[str, list[dict[str, float]]] = (
        split_houses(datas[0], datas[1], path)
    )

    for house, scores in splited.items():
        print(house)
        print("-----")
        for dict in  scores:
            print(dict)
            print()
        print("\n\n==============\n\n")


if (__name__ == "__main__"):
    if (len(sys.argv) > 1):
        histogram(sys.argv[1])
    else:
        histogram()