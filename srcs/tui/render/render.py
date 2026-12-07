import shutil

WIDTH: int = 50


def write_line(text: str, style: str = "") -> None:
    # Get line width
    term_w: int = shutil.get_terminal_size().columns
    max_w: int = min(term_w, WIDTH)

    # Get line content and line padding
    padded: str = text[:max_w].ljust(max_w)
    padding: str = " " * int((term_w / 2) - (max_w / 2))
    line: str = f"{padding}│{style}{padded}\033[0m│"

    # Cut line if term is smaller
    print(line[:max(max_w, term_w)])


def render_tui() -> None:
    pass
