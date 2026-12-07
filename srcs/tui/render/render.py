import shutil

WIDTH: int = 50

def write_line(
    text: str, max_w: int, padding: str, justify: str = "left", style: str = ""
) -> None:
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
    print(f"{padding}│{style}{padded}\033[0m│")


def render_tui(content: dict[str, str]) -> None:
    # Set variable to center the content
    term_w: int = shutil.get_terminal_size().columns
    max_w: int = min(term_w, WIDTH)
    padding: str = " " * int((term_w / 2) - (max_w / 2))

    for text, justify in content.items():
        write_line(text, max_w, padding, justify)
