"""tui.py - Core of TUI -> Class definition"""

import shutil
from dataclasses import dataclass

WIDTH: int = 50
RESET: str = "\033[0m"
HIGHLIGHT: str = "\033[7m"

@dataclass
class Line:
    text: str = " "
    type: str = "info"      # "info" | "menu"
    justify: str = "left"   # "left" | "center" "right"
    style: str = ""         # ANSI applied to the inner text only
    border: tuple[str, str] = ("│", "│")

class Tui:
    def __init__(self) -> None:
        # TUI content
        self.__lines: list[Line] = []

        # Menu options
        self.__menu_indexes: list[int] = []
        self.__selected: int = 0

        # Clear Screen
        print("\033[2J", end="")


    # ---- Building ----
    def clear(self):
        self.__lines.clear()
        self.__menu_indexes.clear()

    def add_line(
        self, text: str = " ",
        type: str = "info",
        justify: str = "left",
        style: str = "",
        border: tuple[str, str] = ("│", "│")
    ) -> int:
        """Take in memory the new line"""
        if (justify not in ("left", "center", "right")):
            raise ValueError(f"Invalid text justify '{justify}'")
        if (type not in ("info", "menu")):
            raise ValueError(f"Invalid type line '{type}'")
        self.__lines.append(Line(text, type, justify, style, border))
        if (type == "menu"):
            self.__menu_indexes = self.__get_menu_indexes()
        return (len(self.__lines) - 1)

    def add_separator(self, sep: str = "─"):
        self.add_line(
            sep * min(shutil.get_terminal_size().columns, WIDTH),
            border=("├", "┤")
        )


    # ---- Navigation ----
    def __get_menu_indexes(self) -> list[int]:
        return [i for i, l in enumerate(self.__lines) if l.type == "menu"]

    def move(self, step: int) -> None:
        n = len(self.__menu_indexes)
        if (n):
            self.__selected = (self.__selected + step) % n

    def current_option(self, in_lines: bool = False) -> int | None:
        """Index (in self.__lines) of the highlighted line."""
        ret: int | None = None
        if (self.__menu_indexes):
            ret = self.__menu_indexes[self.__selected]

        # To get index of the action in main loop
        if (ret is not None and not in_lines):
            ret = (ret - 1) % len(self.__menu_indexes)

        return (ret)


    # ---- Rendering ----
    def clear_screen(self) -> None:
        print("\033[1;1H", end="")
        for _ in range(shutil.get_terminal_size().lines):
            print("\033[0K\033[1B", end="")
        print("\033[1;1H", end="", flush=True)

    def __format(
        self, line: Line, w: int, pad: str, active: bool
    ) -> tuple[str, int]:
        text = line.text[:w]
        match line.justify:
            case "left":    text = text.ljust(w)
            case "center":  text = text.center(w)
            case "right":   text = text.rjust(w)

        style = line.style + (HIGHLIGHT if active else "")
        ret: str = f"{pad}{line.border[0]}{style}{text}{RESET}{line.border[1]}"
        return (ret, len(style))

    def render(self) -> None:
        term_w: int = shutil.get_terminal_size().columns
        w: int = min(term_w, WIDTH)
        pad: str = str(" " * ((term_w - w) // 2)) + RESET
        active: int | None = self.current_option(in_lines=True)

        print("\033[?25l", end="")
        out = [f"{pad}┌{'─' * w}┐"[:max(w, term_w)]]
        for idx, line in enumerate(self.__lines):
            formated, excess = self.__format(line, w, pad, idx == active)
            out.append(formated[:max(w, term_w) + excess])
        out.append(f"{pad}└{'─' * w}┘"[:max(w, term_w)])
        out.append(f"{pad}\033[2m ↑/↓ move - Enter to select \033[0m")

        print("\033[H" + "\033[K\n".join(out) + "\033[J", end="", flush=True)
