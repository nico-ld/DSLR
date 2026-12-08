"""tui.py - Core of TUI -> Class definition"""

import shutil

WIDTH: int = 50


class Tui:
    def __init__(self) -> None:
        # Line width and padding
        self.term_w: int = shutil.get_terminal_size().columns
        self.max_w: int = min(self.term_w, WIDTH)
        self.padding: str = " " * int((self.term_w / 2) - (self.max_w / 2))

        # TUI content, format (type, line)
        self.content: list[tuple[str, str]] = []

        # Add default header
        self.add_static_line("─" * self.max_w, border=("┌", "┐"))

    def add_static_line(
        self, text: str,
        type: str = "info",
        justify: str = "left",
        style: str = "",
        border: tuple[str, str] = ("│", "│")
    ) -> str | None:
        """Add new static line to the tui

        text    : Text to display on the line
        justify : {"left" | "center" | "right"} -> text alignment
        style   : Optionnaly add an ANSI code
        border  : (left border, right border)
        """

        # Parse line type and alignment
        if (type not in ("info", "menu")):
            raise ValueError(f"Invalid type line '{type}'")
        elif (justify not in ("left", "center", "right")):
            raise ValueError(f"Invalid text justify '{justify}'")

        # Pad line
        padded: str = text[:self.max_w]
        match justify:
            case "left":
                padded = padded.ljust(self.max_w)
            case "center":
                padded = padded.center(self.max_w)
            case "right":
                padded = padded.rjust(self.max_w)

        # Create and add the line
        self.content.append((
            type, 
            f"{self.padding}{border[0]}{style}{padded}\033[0m{border[1]}"
        ))

    def show(self) -> None:
        # Add default footer
        self.add_static_line("─" * self.max_w, border=("└", "┘"))

        for _, line in self.content:
            print(line[:max(self.max_w, self.term_w)])
