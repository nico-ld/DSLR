"""pair_plot.py - Used to choose which features we are going to use for 
the logistic regression


Data flow:
    CSV file -> plot
"""

import sys
from csv import Error as CsvError

import matplotlib.lines as line
import matplotlib.pyplot as plt

import srcs.helper.csv_reader as csv
from srcs.helper.hogwarts_constants import HOUSES_COLORS


def plot(
    datas: dict[str, list[float]], houses: list[str], bins: int = 15
) -> None:
    """Scatter plot matrix: every feature against every other, by house.

    datas: {feature: scores}, every list aligned by student, NaN if missing.
    houses: nouse of each student, same order as the lists in datas.
    """
    names: list[str] = list(datas.keys())
    size: int = len(names)
    fig, axes = plt.subplots(size, size, figsize=(2 * size, 2 * size))

    print("\033[1mComputing\033[0m \033[s", end="")
    for row, name_y in enumerate(names):
        for col, name_x in enumerate(names):
            ax = axes[row][col]
            print(f"\033[u\033[0K{name_y} X {name_x}")

            if (row == col):
                # Diagonal: histogram of the feature, one per house
                for house, color in HOUSES_COLORS.items():
                    vals: list[float] = [
                        v for v, h in zip(datas[name_x], houses)
                        if (h == house and v == v)
                    ]
                    ax.hist(vals, bins=bins, alpha=0.5, density=True,
                            color=color)
            else:
                # Off diagonal: scatter plot, x = column, y = row
                for house, color in HOUSES_COLORS.items():
                    pts: list[tuple[float, float]] = [
                        (x, y) for x, y, h in zip(
                            datas[name_x], datas[name_y], houses
                        ) if h == house and x == x and y == y
                    ]
                    ax.scatter([p[0] for p in pts], [p[1] for p in pts],
                        s=2, alpha=0.4, color=color)

            # Names only on the outer edge, ticks are too small to read
            ax.set_xticks([])
            ax.set_yticks([])
            if (row == size - 1):
                ax.set_xlabel(name_x, fontsize=7, rotation=45, ha="right")
            if (col == 0):
                ax.set_ylabel(name_y, fontsize=7, rotation=0, ha="right")
    print("\033[u\033[0K\033[92mDone !\033[0m")

    handles = [
        line.Line2D([], [], marker="o", linestyle="", color=c, label=h)
        for h, c in HOUSES_COLORS.items()
    ]
    fig.legend(handles=handles, loc="upper right", fontsize=12)
    plt.tight_layout() # Avoid overlapping titles and labels
    plt.show()


def pair_plot(path: str):
    """Entry point: show the plot"""
    try:
        datas: tuple[list[str], dict[str, list[float]]] = (
            csv.load_features(path)
        )
        
        plot(datas[1], datas[0])
    except (OSError, CsvError, ValueError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return


if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        print("\033[91mError\033[0m: Usage: make pair_plot ARGS=<dataset>")
    else:
        pair_plot(sys.argv[1])
