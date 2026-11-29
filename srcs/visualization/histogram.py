from csv import Error as CsvError

import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft
from srcs.logistic_regression.logreg_train_helper import HOUSES


def split_houses(
    header: list[str], rows: list[dict[str, str]], path: str
) -> dict[str, list[dict[str, float]]]:
    ret: dict[str, list[dict[str, float]]] = {
        "Gryffindor": [],
        "Hufflepuff": [],
        "Ravenclaw": [],
        "Slytherin": [],
    }

    for row in rows:
        try:
            csv.check_columns(header, list(row.keys()), path)
        except ValueError:
            continue

        for column, value in row.items():
            if (row["Hogwarts House"] not in HOUSES):
                continue

            converted: float | None = csv.to_float(value)
            if (column != "Index" and converted is not None):
                tmp: dict[str, float] = {}
                tmp[column] = converted
                ret[row["Hogwarts House"]].append(tmp)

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
        print(f"House: {house}, scores: {scores}")
        print("---\n\n")


if (__name__ == "__main__"):
    histogram()