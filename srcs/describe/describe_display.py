import shutil

STATS: list[str] = ["Count", "Mean", "Std", "Min", "25%", "50%", "75%", "Max"]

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

    names: list[str] = [short_name(n) for n in stats]

    cells: list[list[str]] = [
        [f"{values[s]:.{PRECISION}f}" for s in STATS]
        for values in stats.values()
    ]
    # for stat in STATS:
    #     values: list[str] = []
    #     for value in stats.values():
    #         values.append(f"{value:.{PRECISION}f}")
    #     cells.append(values)

    widths: list[int] = []
    for name, col in zip(names, cells):
        widths.append(max(len(name), *(len(c) for c in col)))

    label_w: int = max(len(s) for s in STATS)
    max_w: int = shutil.get_terminal_size().columns

    for block in split_in_blocks(widths, label_w, max_w):
        print(" " * label_w + "".join(
            f"{GAP}{names[i]:>{widths[i]}}" for i in block
        ))

        for row, stat, in enumerate(STATS):
            print(f"{stat:<{label_w}}" + "".join(
                f"{GAP}{cells[i][row]:>{widths[i]}}" for i in block
            ))
        print()
