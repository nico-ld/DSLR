"""tui.py - Core of Tui -> Class definition"""

import shutil

WIDTH: int = 50


class Tui:
    def __init__(self) -> None:
        self.term_w: int = shutil.get_terminal_size().columns
        self.max_w: int = min(self.term_w, WIDTH)
        self.padding: str = " " * int((self.term_w / 2) - (self.max_w / 2))
        self.infos: list[str] = []

        # Add header
        self.add_static_line("─" * self.max_w, border=("┌", "┐"))

    def add_static_line(
        self, text: str,
        justify: str = "left",
        style: str = "",
        border: tuple[str, str] = ("│", "│"),
        ret: bool = False
    ) -> str | None:
        """Add new static line to the tui"""
        if (justify not in ("left", "center", "right")):
            raise ValueError("Invalid text justify")
        padded: str = text[:self.max_w]

        match justify:
            case "left":
                padded = padded.ljust(self.max_w)
            case "center":
                padded = padded.center(self.max_w)
            case "right":
                padded = padded.rjust(self.max_w)
        line: str = (
            f"{self.padding}{border[0]}{style}{padded}\033[0m{border[1]}"
        )

        if (ret):
            return (line)
        self.infos.append(line)

    def show(self) -> None:
        for line in self.infos:
            print(line[:max(self.max_w, self.term_w)])

        # Add footer
        line = self.add_static_line(
            "─" * self.max_w, border=("└", "┘"), ret=True
        )
        print(line[:max(self.max_w, self.term_w)])
