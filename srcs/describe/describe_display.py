"""Manage the render part of describe function.

Main function: 
    print_describe() -> take a dictonary (numerics columns of the dataset)

    Display every columns (on severals lines if screen is too small)
"""

import shutil

import srcs.helper.ft_math as ft

STATS: list[str] = [
    "Count", "Missing", 
    "Mean", "Std", 
    "Min", "25%", 
    "50%", "75%", 
    "Max", "Range"
]

# Display settings
PRECISION: int = 5  # Decimals shown
GAP: str = "  "     # Space between two columns
MAX_NAME: int = 15  # Longer feature names are shortened


def short_name(name: str) -> str:
    """Shorten a long feature name so it doesn't widen its column"""
    return (name if len(name) <= MAX_NAME else name[:MAX_NAME - 1] + ".")


def split_in_blocks(
    widths: list[int], label_w: int, max_w: int
) -> list[range]:
    """Group columns into blocks that each fit in the terminal width"""
    blocks: list[range] = []
    start: int = 0
    used: int = label_w

    for i, w in enumerate(widths):
        if (i > start and used + len(GAP) + w > max_w):
            blocks.append(range(start, i))
            start, used = i, label_w
        used += len(GAP) + w
    blocks.append(range(start, len(widths)))
    return (blocks)


def print_describe(stats: dict[str, dict[str, float]]) -> None:
    """
    Print the table: one column per feature, one row per statistic.

    Each column is as narrow as its content allows, and the table is cut
    into several blocks if it is wider than the terminal
    """

    # Get name of each feature
    names: list[str] = [short_name(n) for n in stats]

    # Get statistics for each feature
    cells: list[list[str]] = []
    for values in stats.values():
        # Create a list of str to display numerical stats
        feat: list[str] = [f"{values[s]:.{PRECISION}f}" for s in STATS]
        cells.append(feat)

    # Get the list of widths for each column
    # zip() allows to iterate over multiple iterables simultaneously
    widths: list[int] = []
    for name, col in zip(names, cells):
        widths.append(ft.max([len(name), *(len(c) for c in col)]))

    label_w: int = ft.max(len(s) for s in STATS)
    max_w: int = shutil.get_terminal_size().columns

    # A block is a line of features
    for block in split_in_blocks(widths, label_w, max_w):
        # Print block header
        # Print space before first feature name
        print(" " * label_w, end="")

        # Print features name by following a specific string format
        # names[i] -> feature name
        # : -> indicates the begining of format instruction
        # > -> right align
        # {widths[i]} -> width of the field
        print("".join(f"{GAP}{names[i]:>{widths[i]}}" for i in block))

        # Print block content
        for row, stat, in enumerate(STATS):
            # Print stat name
            print(f"{stat:<{label_w}}", end="")

            # Print stat value for each feature
            print("".join(f"{GAP}{cells[i][row]:>{widths[i]}}" for i in block))
        print()
