"""main.py - Main file of Outstanding part (the TUI)"""

import srcs.tui.render.fill_tui as fill
from srcs.tui.model.model import FUNCTIONS, Model
from srcs.tui.model.settings import settings
from srcs.tui.render.keys import read_key, wait_key
from srcs.tui.render.tui import Tui


def loop(tui: Tui, model: Model) -> None:
    while (True):
        # While no action have been done
        func_idx: int | None = None
        while (func_idx is None):
            tui.render()
            match read_key():
                case "UP":      tui.move(-1)
                case "DOWN":    tui.move(1)
                case "ENTER":   func_idx = tui.current_option()
                case "QUIT" | "ESCAPE":    return

        # if func_idx is out of range from FUNCTIONS -> Exit
        if (func_idx > len(FUNCTIONS)):
            return
        elif (func_idx == len(FUNCTIONS)):
            model, error = settings(model)
            if (error == 1):
                return
            tui = fill.tui_home(model)
        else:
            print("\033[H\033[K\033[J", end="")
            model.call(func_idx)
            wait_key()


def main() -> None:
    model: Model = Model()

    try:
        loop(fill.tui_home(model), model)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[?25h")


if (__name__ == "__main__"):
    main()
