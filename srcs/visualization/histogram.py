import sys
from csv import Error as CsvError

import matplotlib.pyplot as plt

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

HOUSE_COLORS: dict[str, str] = {
    "Gryffindor": "red",
    "Hufflepuff": "gold",
    "Ravenclaw": "blue",
    "Slytherin": "green"
}

BINS: int = 20


def sort_in_house(
    header: list[str], rows: list[dict[str, str]], path: str, house: str
) -> dict[str, list[float]]:
    """Sort scores from a given house in a dict: {feature, score deviance}"""
    ret: dict[str, list[float]] = {feature: [] for feature in FEATURES}

    for row in rows:
        # Check if there is every expected columns for the wanted house
        try:
            csv.check_columns(header, list(row.keys()), path)
            if (row["Hogwarts House"] != house):
                raise ValueError
        except ValueError:
            continue

        # Add value of each feature, missing values are skipped: a course
        # histogram doesn't need the other courses of the student
        for column, value in row.items():
            if (column in FEATURES):
                converted: float | None = csv.to_float(value)
                if (converted is not None and converted == converted):
                    ret[column].append(converted)

    return (ret)


def get_homogeneity(
    scores: dict[str, dict[str, list[float]]]
) -> dict[str, float]:
    """Std of the house means / overall str, per course (lower = more alike)"""
    ret: dict[str, float] = {}

    for feature in FEATURES:
        house_means: list[float] = [
            ft.mean(scores[house][feature]) for house in HOUSES
        ]
        every_score: list[float] = [
            s for house in HOUSES for s in scores[house][feature]
        ]
        overall: float = ft.std(every_score)
        ret[feature] = ft.std(house_means) / overall if overall > 0 else 0.0

    return (ret)


def get_bins(values: list[float], nb_bins: int = BINS) -> list[float]:
    """Same bin edges for every house, so the historgrams are comparable"""
    low: float = min(values)
    high: float = max(values)
    width: float = (high - low) / nb_bins or 1.0
    return ([low + i * width for i in range(nb_bins + 1)])


def plot(
    scores: dict[str, dict[str, list[float]]], ratios: dict[str, float]
)-> None:
    best: str = min(ratios, key=lambda name: ratios[name])
    fig, axes = plt.subplots(4, 4, figsize=(18, 12))
    flat_axes = list(axes.flat)

    for ax, feature in zip(flat_axes, FEATURES):
        every_score: list[float] = [
            s for house in HOUSES for s in scores[house][feature]
        ]
        bins: list[float] = get_bins(every_score)
        for house in HOUSES:
            ax.hist(
                scores[house][feature], bins, alpha=0.5, density=True,
                color=HOUSE_COLORS[house], label=house
            )

        is_best:bool = (feature == best)
        ax.set_title(
            f"{feature}\nratio = {ratios[feature]:.3f}",
            fontsize=9,
            color="red" if is_best else "black",
            fontweight="bold" if is_best else "normal"
        )
        ax.tick_params(labelsize=7)

    # Hide unused subplots (13 courses in a 4x4 grid)
    for ax in flat_axes[len(FEATURES):]:
        ax.axis("off")

    handles, labels = flat_axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower right", fontsize=11)
    plt.tight_layout()
    plt.show()


def histogram(path: str = "data/dataset_train.csv") -> None:
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)
    except (OSError, CsvError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

    scores: dict[str, dict[str, list[float]]] = {}
    for house in HOUSES:
        scores[house] = sort_in_house(datas[0], datas[1], path, house)

    ratios: dict[str, float] = get_homogeneity(scores)
    for feature, ratio in sorted(ratios.items(), key=lambda kv: kv[1]):
        print(f"{feature}: {ratio:.4f}")

    plot(scores, ratios)

if (__name__ == "__main__"):
    if (len(sys.argv) > 1):
        histogram(sys.argv[1])
    else:
        histogram()