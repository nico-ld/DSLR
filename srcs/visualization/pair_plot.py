import sys
from csv import Error as CsvError

import matplotlib.pyplot as plt

import srcs.helper.csv_reader as csv
from srcs.helper.hogwarts_constants import FEATURES, HOUSES, HOUSES_COLORS


def pair_plot(
    datas: dict[str, list[float]], houses: list[str], bins: int = 15
) -> None:
    """Scatter plot matrix: every feature against every other, by house.

    datas: {feature: scores}, every list aligned by student, NaN if missing.
    houses: nouse of each student, same order as the lists in datas.
    """
    names: list[str] = list(datas.keys())
    size: int = len(names)
    fig, axes = plt.subplots(size, size, figsize=(2 * size, 2 * size))

    for row, name_y in enumerate(names):
        for col, name_x in enumerate(names):
            ax = axes [row][col]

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

    handles = [
        plt.Line2D([], [], marker="o", linestyle="", color=c, label=h)
        for h, c in HOUSES_COLORS.items()
    ]
    fig.legend(handles=handles, loc="upper right", fontsize=12)
    plt.tight_layout()
    plt.show()


def main(path: str = "data/dataset_train.csv"):
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)
    except (OSError, CsvError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

    houses: list[str] = []
    features: dict[str, list[float]] = {
        feature: [] for feature in FEATURES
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
            if (column not in FEATURES):
                continue
            converted: float | None = csv.to_float(value)
            features[column].append(
                float('nan') if converted is None else converted
            )

    pair_plot(features, houses)


if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        main()
    else:
        main(sys.argv[1])
