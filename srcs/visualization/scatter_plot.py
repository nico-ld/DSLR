import sys
from csv import Error as CsvError
from math import sqrt

import matplotlib.pyplot as plt

import srcs.helper.csv_reader as csv
from srcs.logistic_regression.logreg_train_helper import FEATURES, HOUSES


def paired_values(
    xs: list[float], ys: list[float]
) -> tuple[list[float], list[float]]:
    """Keep only the sudents that have a value in both columns"""
    pairs: list[tuple[float, float]] = [
        (x, y) for x, y in zip(xs, ys) if x == x and y == y
    ]
    return ([p[0] for p in pairs], [p[1] for p in pairs])


def correlation(xs: list[float], ys: list[float]) -> float:
    x_vals, y_vals = paired_values(xs, ys)
    n: int = len(x_vals)
    if (n < 2):
        return (0.0)

    mean_x: float = sum(x_vals) / n
    mean_y: float = sum(y_vals) / n
    cov: float = 0.0
    var_x: float = 0.0
    var_y: float = 0.0

    for x, y in zip(x_vals, y_vals):
        cov += (x - mean_x) * (y - mean_y)
        var_x += (x - mean_x) ** 2
        var_y += (y - mean_y) ** 2

    if (var_x == 0 or var_y == 0):
        return (0.0)
    return (cov / sqrt(var_x * var_y))

def most_similar_features(
    datas: dict[str, list[float]]
) -> tuple[str, str, float]:
    """Pair of features with the strongest correlation (sign ignored)"""
    names: list[str] = list(datas.keys())
    best: tuple[str, str, float] = (names[0], names[1], 0.0)

    for i in range(len(names)):
        for j in range(len(names)):
            corr: float = correlation(datas[names[i]], datas[names[j]])
            if (abs(corr) > abs(best[2])):
                best = (names[i], names[j], corr)
    return (best)


def scatter_plot(
    datas: dict[str, list[float]],
    feature_x: str,
    feature_y: str,
    houses: list[str] | None = None,
) -> None:
    """Scatter plot of two features, optionally colored by house.

    datas: {feature: scores}, every list aligned by student (same index =
    same student), with float('nan') for missing values.
    """
    x_vals, y_vals = paired_values(datas[feature_x], datas[feature_y])
    corr: float = correlation(datas[feature_x], datas[feature_y])

    fig, ax = plt.subplots(figsize=(8, 6))

    if (houses is None):
        ax.scatter(x_vals, y_vals, s=10, alpha=0.6)
    else:
        colors: dict[str, str] = {
            "Gryffindor": "red", "Hufflepuff": "gold",
            "Ravenclaw": "blue", "Slytherin": "green"
        }

        # Houses must be filtered with the same rule as the values
        kept: list[str] = [
            h for x, y, h in zip(datas[feature_x], datas[feature_y], houses)
            if x == x and y == y
        ]

        for house, color in colors.items():
            ax.scatter(
                [x for x, h in zip(x_vals, kept) if h == house],
                [y for y, h in zip(y_vals, kept) if h == house],
                s=10, alpha=0.6, color=color, label=house
            )
        ax.legend()

    ax.set_xlabel(feature_x)
    ax.set_ylabel(feature_y)
    ax.set_title(f"{feature_x} vs {feature_y} (correlation = {corr:.4f})")
    plt.tight_layout()
    plt.show()


def features_selection() -> tuple[int, int]:
    feat1: int | None = None
    feat2: int | None = None
    error_msg: str | None = None

    print("\033[s", end="")
    while (feat1 is None or feat2 is None):
        # Clear terminal
        print("\033[u", end="")
        for i in range(30):
            print("\033[0K\033[1B", end="", flush=True)

        # Print first line
        print(
            "\033[uSelect the " +
            str("first " if feat1 is None else "second ") +
            f"feature [0 - {len(csv.FEATURES) - 1}]"
        )

        # Print every features
        for index in range(len(csv.FEATURES)):
            print(f"{index} - {csv.FEATURES[index]}")

        # In case of error
        if (error_msg is not None):
            print(error_msg)
            error_msg = None

        # User Choice
        try:
            feat = int(input(" >> "))
            if (feat < 0 or feat > len(csv.FEATURES) - 1):
                raise IndexError
            if (feat1 is None):
                feat1 = feat
            else:
                feat2 = feat
        except ValueError:
            error_msg = "\033[91mError: Invalid value: only INT are accepted\033[0m"
        except IndexError:
            error_msg = "\033[91mError: Invalid value: out of range\033[0m"

    return (feat1, feat2)

def main(path: str = "data/dataset_train.csv"):
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)
    except (OSError, CsvError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

    houses: list[str] = []
    features: dict[str, list[float]] = {
        feature: [] for feature in csv.FEATURES
    }

    for row in datas[1]:
        try:
            csv.check_columns(datas[0], list(row.keys()), path)
            if (row["Hogwarts House"] not in HOUSES):
                raise ValueError
            houses.append(row["Hogwarts House"])
        except ValueError:
            continue

        for column, value in  row.items():
            if (column not in csv.FEATURES):
                continue
            converted: float | None = csv.to_float(value)
            features[column].append(
                float('nan') if converted is None else converted
            )

    a, b = features_selection()
    scatter_plot(features, csv.FEATURES[a], csv.FEATURES[b], houses)


if (__name__ == "__main__"):
    if (len(sys.argv) == 2):
        main(sys.argv[1])
    else:
        main()