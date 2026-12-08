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
        self.__default: tuple[str, str]= (
            f"{self.padding}┌" + str("─" * self.max_w) + "\033[0m┐",
            f"{self.padding}└" + str("─" * self.max_w) + "\033[0m┘"
        )

    def add_line(
        self, text: str = " ",
        type: str = "info",
        justify: str = "left",
        style: str = "",
        border: tuple[str, str] = ("│", "│")
    ) -> None:
        """Add new static line to the tui

        text    : Text to display on the line
        justify : {"left" | "center" | "right"} -> text alignment
        style   : Optionnaly add an ANSI code
        border  : (left border, right border)
        """

        # Parse line type and alignment
        if (type not in ("info", "menu", "top", "bot")):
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

    def add_separator(self, sep: str = "─"):
        self.add_line(sep * self.max_w, border=("├", "┤"))

    def clear_screen(self) -> None:
        print("\033[1;1H", end="")
        for _ in range(shutil.get_terminal_size().lines):
            print("\033[0K\033[1B", end="")
        print("\033[1;1H", end="", flush=True)

    def show(self) -> None:
        self.clear_screen()

        # Print Header
        print(self.__default[0])

        # Print Content
        for _, line in self.content:
            print(line[:max(self.max_w, self.term_w)])

        # Print Footer
        print(self.__default[1])
