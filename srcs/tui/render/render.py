import shutil

WIDTH: int = 50

def create_line(
    text: str,
    max_w: int,
    padding: str,
    justify: str = "left",
    style: str = "",
    borders: tuple[str, str] = ("│", "│")
) -> str:
    if (justify not in ("left", "center", "right")):
        raise ValueError("Invalid justify property")
    padded: str = ""

    # Pad line inside the tui
    match justify:
        case "left":
            padded = text[:max_w].ljust(max_w)
        case "center":
            padded = text[:max_w].center(max_w)
        case "right":
            padded = text[:max_w].rjust(max_w)
    return (f"{padding}{borders[0]}{style}{padded}\033[0m{borders[1]}")


def render_tui(infos: dict[str, str]) -> None:
    # Set variable to center the content
    term_w: int = shutil.get_terminal_size().columns
    max_w: int = min(term_w, WIDTH)
    padding: str = " " * int((term_w / 2) - (max_w / 2))

    # Print header
    line: str = create_line("─" * max_w, max_w, padding, borders=("┌", "┐"))
    print(f"{line[:max(max_w, term_w)]}")

    # Print infos
    for text, justify in infos.items():
        line = create_line(text, max_w, padding, justify)
        print(f"{line[:max(max_w, term_w)]}")

    # Print footer
    line = create_line("─" * max_w, max_w, padding, borders=("└", "┘"))
    print(f"{line[:max(max_w, term_w)]}")
