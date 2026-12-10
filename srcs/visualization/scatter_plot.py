"""scatter_plot.py - What are the two features that are similar ?

Data flow :
    CSV file -> most_similar_feature -> best[feature1, feature2, correlation]
             -> plot (rows, similar_features, [houses])
"""

import sys
from csv import Error as CsvError
from math import sqrt

import matplotlib.pyplot as plt

import srcs.helper.csv_reader as csv
from srcs.helper.hogwarts_constants import HOUSES_COLORS


def paired_values(
    xs: list[float], ys: list[float]
) -> tuple[list[float], list[float]]:
    """Keep only the sudents that have a value in both columns"""
    pairs: list[tuple[float, float]] = [
        (x, y) for x, y in zip(xs, ys) if x == x and y == y
    ]
    return ([p[0] for p in pairs], [p[1] for p in pairs])


def correlation(xs: list[float], ys: list[float]) -> float:
    """Compute correlation between two features

    xs: list of values
    ys: list of values

    Returns: the correlation
    """
    x_vals, y_vals = paired_values(xs, ys)
    n: int = len(x_vals)
    if (n < 2):
        return (0.0)

    mean_x: float = sum(x_vals) / n
    mean_y: float = sum(y_vals) / n
    cov, var_x, var_y = 0.0, 0.0, 0.0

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
    """Found the pair of features with the strongest correlation

    datas: {feature name: values}

    Returns: name of feature 1, name of feature 2, correlation
    """
    names: list[str] = list(datas.keys())
    best: tuple[str, str, float] = (names[0], names[1], 0.0)
    size: int = len(names)
    total, current = int(size * ((size - 1) / 2)), 0

    print("Reading data to found most similar features... \033[s0%", end="")
    for i in range(size):
        for j in range(i + 1, size):
            corr: float = correlation(datas[names[i]], datas[names[j]])
            if (abs(corr) > abs(best[2])):
                best = (names[i], names[j], corr)

            # percentage displaying
            current += 1
            print(f"\033[u\033[0K{(current / total) * 100:.2f}%", end="", flush=True)
    print()

    return (best)


def plot(
    datas: dict[str, list[float]],
    similar_features: tuple[str, str, float],
    houses: list[str],
) -> None:
    """Scatter plot of two features, optionally colored by house.

    datas: {feature: scores}, every list aligned by student (same index =
    same student), with float('nan') for missing values.
    """
    feature_x, feature_y, corr = similar_features

    # Get the sames amount of values
    x_vals, y_vals = paired_values(datas[feature_x], datas[feature_y])

    fig, ax = plt.subplots(figsize=(8, 6))

    # Houses must be filtered with the same rule as the values
    kept: list[str] = [
        h for x, y, h in zip(datas[feature_x], datas[feature_y], houses)
        if x == x and y == y
    ]

    # Compute each point on plot
    for house, color in HOUSES_COLORS.items():
        ax.scatter(
            [x for x, h in zip(x_vals, kept) if h == house],
            [y for y, h in zip(y_vals, kept) if h == house],
            s=10, alpha=0.6, color=color, label=house
        )
    ax.legend()

    ax.set_xlabel(feature_x)
    ax.set_ylabel(feature_y)
    ax.set_title(f"{feature_x} vs {feature_y} (correlation = {corr:.4f})")
    plt.tight_layout() # Avoid overlapping titles and labels
    plt.show()


def scatter_plot(path: str = "data/dataset_train.csv"):
    """Entry point: load the csv, find most similar features, show plot"""
    try:
        datas: tuple[list[str], dict[str, list[float]]] = (
            csv.load_features(path)
        )

        similar: tuple[str, str, float] = most_similar_features(datas[1])
        print(
            f"Most similar features are : {similar[0]} and {similar[1]} "
            f"with a correlation of {similar[2]:.2f}"
        )

        plot(datas[1], similar, datas[0])
    except (OSError, CsvError, ValueError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return


if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        print("\033[91mError\033[0m: Usage: make scatter_plot ARGS=<dataset>")
    else:
        scatter_plot(sys.argv[1])
