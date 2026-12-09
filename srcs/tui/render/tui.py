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

    def set_text(self, idx: int, text: str) -> None:
        """Change the text of an existing line (idx comes from add_line)."""
        self.__lines[idx].text = text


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
            ret = self.__selected
        return (ret)

    def goto(self, idx: int, offset: int) -> None:
        """Put the cursor on line `idx`, `offset` chars into its text area."""
        term_w: int = shutil.get_terminal_size().columns
        margin: int = (term_w - min(term_w, WIDTH)) // 2
        print(f"\033[{idx + 2};{margin + offset + 2}H", end="", flush=True)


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


    def render(
        self, highlight: bool = True,
        commands: str | None = None,
        error: str | None = None
    ) -> None:
        """Display the TUI"""
        term_w: int = shutil.get_terminal_size().columns
        w: int = min(term_w, WIDTH)
        pad: str = str(" " * ((term_w - w) // 2)) + RESET

        # To highlight the current menu option
        active: int | None = (
            self.current_option(in_lines=True) if highlight else None
        )

        # Hide cursor
        print("\033[?25l", end="")

        # Get TUI content
        out = [f"{pad}┌{'─' * w}┐"[:max(w, term_w)]]
        for idx, line in enumerate(self.__lines):
            formated, excess = self.__format(line, w, pad, idx == active)
            out.append(formated[:max(w, term_w) + excess])
        out.append(f"{pad}└{'─' * w}┘"[:max(w, term_w)])

        # Change commands instruction
        out.append(f"{pad}\033[2m "
            + ("↑/↓ move - Enter to select" if commands is None else commands)
            + RESET)

        # Display error message
        if (error is not None):
            out.append(
                f"{pad}\033[1m\033[91m ERROR: {RESET}\033[91m{error}{RESET}"
            )

        print("\033[H" + "\033[K\n".join(out) + "\033[J", end="", flush=True)
