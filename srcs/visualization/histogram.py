"""histogram.py - Wich Howarts course has a homogeneous score
distribution between the four houses ?

Data flow :
    CSV file -> sort_in_house -> scores[house][course] = list of scores
             -> get_homogeneity -> ratio[course] = one number per course
             -> plot (histograms + ratios in the titles)
"""

import sys
from csv import Error as CsvError

import matplotlib.pyplot as plt

import srcs.helper.csv_reader as csv
import srcs.helper.ft_math as ft
from srcs.helper.hogwarts_constants import FEATURES, HOUSES, HOUSES_COLORS

# Number of bar in each histogram
BINS: int = 20


def sort_in_house(
    header: list[str], rows: list[dict[str, str]], path: str
) -> dict[str, dict[str, list[float]]]:
    """Group the scores by house, then by course.

    header: names of the CSV columns
    row: one dictionary per student, {column name: value as a string}
    path: path to csv (only used in the error messsage)

    Returns: {house: {course [score, score, ...]}}
    Example: scores ["Gryffindor"]["Potions"] is the list of the Potions
    scores of every Gryffindor student that has one.
    """
    # Start with an empty list for every (house, course) pair, so the
    # code below can append without checking if the list exists
    scores: dict[str, dict[str, list[float]]] = {
        house: {feature: [] for feature in FEATURES} for house in HOUSES
    }

    # Check if the file has the expected format
    if (rows):
        csv.check_columns(header, list(rows[0].keys()), path)

    for row in rows:
        # Get the dictionary of this student's house.
        # .get() gives None if the house is unknown (empty, typo...)
        house_scores = scores.get(row["Hogwarts House"])
        if (house_scores is None):
            continue

        # Missing values are skipped: a course historgram doesn't need
        # the other courses of a student. So a student with a missing
        # Arithmancy score still counts in the Potions histogram
        for feature in FEATURES:
            converted: float | None = csv.to_float(row[feature])
            if (converted is not None and converted == converted):
                house_scores[feature].append(converted)

    if (not any(scores[house][f] for house in HOUSES for f in FEATURES)):
        raise ValueError(
            f"{path}: no student with a know Hogwarts House "
            "(is it a test dataset?)"
        )

    return (scores)


def get_homogeneity(
    scores: dict[str, dict[str, list[float]]]
) -> dict[str, float]:
    """Homogeneity ratio per course (lower = houses more alike).

    ratio = std(mean of each house) / std(all scores of the course)

    - Numerator: how far apart the four house averages are.
    - Denominator: how spread out the scores of the course are overall.
      Dividing by it makes the ratio independent of the course scale
      (a course graded around 1000 and one graded around 5 become comparable).

    ~0   -> the four house means are almost equal: homogeneous course
    high -> the house means are far apart: the course separates houses
    """
    ret: dict[str, float] = {}

    for feature in FEATURES:
        # One average per house for this course (4 numbers)
        house_means: list[float] = [
            ft.mean(scores[house][feature]) for house in HOUSES
        ]

        # Scores of the four houses merged in a single list
        every_score: list[float] = [
            s for house in HOUSES for s in scores[house][feature]
        ]
        overall: float = ft.std(every_score)

        # If overall is 0 (no data, or all scores equal), we avoid the
        # division by zero and return 0.0
        ret[feature] = ft.std(house_means) / overall if overall > 0 else 0.0

    return (ret)


def get_bins(values: list[float], nb_bins: int = BINS) -> list[float]:
    """Compute the bin edges of a histogram, from min to max of values.

    The same edges are used for the four houses of a course. If each house
    had its own bins, the bars would not line up and the shapes could not be
    compared.

    Returns nb_bins + 1 edges (nb_bins bars need nb_bins + 1 limits).
    """
    low: float = min(values)
    high: float = max(values)

    # "or 1.0" avoids a width of 0 if every value is identical
    width: float = (high - low) / nb_bins or 1.0
    return ([low + i * width for i in range(nb_bins + 1)])


def plot(
    scores: dict[str, dict[str, list[float]]], ratios: dict[str, float]
)-> None:
    """Draw one subplot per course, with the four house overlaid."""
    # Course with the lowest ratio = the most homogeneous one
    best: str = min(ratios, key=lambda name: ratios[name])

    # 4x4 grid = 16 cells for 13 courses (the last 3 stay empty)
    fig, axes = plt.subplots(4, 4, figsize=(18, 12))
    flat_axes = list(axes.flat)

    # zip stops at the shortest list, so only the first 13 cells are used
    for ax, feature in zip(flat_axes, FEATURES):
        every_score: list[float] = [
            s for house in HOUSES for s in scores[house][feature]
        ]
        # Same bins for the four houses of this course
        bins: list[float] = get_bins(every_score)

        # four histograms drawn on the same axes = overlay
        for house in HOUSES:
            ax.hist(
                scores[house][feature], bins,
                alpha=0.5,      # half transparent: overlaps stay visible
                density=True,   # area = 1 for each house, so the
                                # different house sizes don't distort
                                # The comparison (y axis is not a count)
                color=HOUSES_COLORS[house], label=house
            )

        # Best course is written in bold red in its title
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
    plt.tight_layout() # Avoid overlapping titles and labels
    plt.show()


def histogram(path: str) -> None:
    """Entry point: load the csv and show the plot"""
    try:
        datas: tuple[list[str], list[dict[str, str]]] = csv.load_csv(path)

        scores: dict[str, dict[str, list[float]]] = sort_in_house(
            datas[0], datas[1], path
        )
        ratios: dict[str, float] = get_homogeneity(scores)
    
        plot(scores, ratios)
    except (OSError, CsvError, ValueError) as err:
        print(f"\033[91mError\033[0m: {err}")
        return

if (__name__ == "__main__"):
    if (len(sys.argv) != 2):
        print("\033[91mError\033[0m: Usage: make histogram ARGS=<dataset>")
    else:
        histogram(sys.argv[1])
