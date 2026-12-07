import shutil

WIDTH: int = 50


def render_tui() -> None:
    term_w: int = shutil.get_terminal_size().columns

    print(f"Terminal width: {term_w}")
