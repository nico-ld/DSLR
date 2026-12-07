"""visualizer.py - Bonus file

Get a representation in real time of the current prediction
"""
from time import sleep

BAR_HEIGHT: int = 5
LINE_WIDTH: int = 30

HOUSES_ANSI: dict[str, str] = {
    "Gryffindor": "\033[91m",
    "Hufflepuff": "\033[93m",
    "Ravenclaw": "\033[94m",
    "Slytherin": "\033[92m"
}


def column_char(level: int, halves: int) -> str:
    """Character of one cell of a column

    level: 0 = bottom cell, BAR_HEIGHT - 1 = top cell
    halves: height of column in half cells (0 to BAR_HEIGHT * 2)
    """
    if (halves == 0):
        # Score of 0: only a thin line at the bottom
        return ("▁" if level == 0 else " ")
    if (halves >= 2 * (level + 1)):
        return ("█")
    if (halves == 2 * level + 1):
        return ("▄")
    return (" ")


def print_legend(distribution: dict[str, int]) -> None:
    """Print the legend at the right of the graph"""
    # Set cursor position
    print("\033[u\033[1B\033[10C", end="")

    for house, color in HOUSES_ANSI.items():
        # Print line and complete with space
        label: str = f" {house}: {distribution[house]}"
        padding: str = " " * (LINE_WIDTH - 1 - len(label))
        print(f"{color}■\033[0m{label}{padding}", end="")

        # Get back at the start of the next line
        print(
            f"\033[{max(LINE_WIDTH, len(label) + 1)}D\033[1B",
            end="", flush=True
        )

    print("\r\033[?25h")


def predict_visualizer(
    distribution: dict[str, int], total: int
) -> None:

    if (total == 1):
        print("\033[s")

    # Hide cursor and save his position
    print("\033[?25l\033[u", end="")

    # Clean screen
    for i in range(15):
        print("\033[1B\033[0K", end="")
    print("\033[u", end="")

    for house, score in distribution.items():
        # Empty column
        print("\033[1C", end="")

        # Height in half cells: 5 cells = 10 levels (█ = 2, ▄ = 1).
        halves: int = 0
        if (score > 0):
            halves = max(1, round(score / total * BAR_HEIGHT * 2))

        # Draw from the top cell to the bottom one, then move the cursor
        # down one line and back on the column
        for level in range(BAR_HEIGHT - 1, -1, -1):
            print(
                f"{HOUSES_ANSI[house]}{column_char(level, halves)}\033[0m"
                "\033[1B\033[1D", end=""
            )

        print(f"\033[{BAR_HEIGHT}A\033[1C", end="", flush=True)

    # Show cursor
    print(f"\033[{BAR_HEIGHT}B", flush=True)

    print_legend(distribution)
    # sleep(0.01)
