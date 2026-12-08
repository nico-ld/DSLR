"""main.py - Main file of Outstanding part (the TUI)"""

from srcs.tui.model.model import FUNCTIONS, Model
from srcs.tui.model.settings import settings
from srcs.tui.render.keys import read_key, wait_key
from srcs.tui.render.tui import Tui


def fill_tui(model: Model) -> Tui:
    tui: Tui = Tui()

    tui.add_line("Model Settings", style="\033[1m")
    tui.add_line()
    tui.add_line(f" Training Dataset : {model.dataset_test}")
    tui.add_line(f" Training Epochs  : {model.epochs}")
    tui.add_line(f" Learning rate    : {model.learning_rate}")
    tui.add_line(f" Algorithm used   : {model.gradient}")
    tui.add_separator()

    # Write Data functions
    tui.add_line("Model features", style="\033[1m")
    tui.add_line(
        "-- Data Visualization --", justify="center", style="\033[1m\033[2m"
    )
    for i in range(4):
        tui.add_line(FUNCTIONS[i], type="menu", justify="center")
    tui.add_line()

    # Write AI functions
    tui.add_line("-- AI --", justify="center", style="\033[1m\033[2m")
    for i in range(4, 6):
        tui.add_line(FUNCTIONS[i], type="menu", justify="center")
    tui.add_line()
    tui.add_line("Settings", type="menu", justify="center")
    tui.add_line("Exit", type="menu", justify="center")
    return (tui)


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
                case "QUIT":    return

        # if func_idx is out of range from FUNCTIONS -> Exit
        if (func_idx > len(FUNCTIONS)):
            return
        elif (func_idx == len(FUNCTIONS)):
            model, error = settings(model)
            if (error == 1):
                return
        else:
            print("\033[H\033[K\033[J", end="")
            model.call(func_idx)
            wait_key()


def main() -> None:
    model: Model = Model()

    try:
        loop(fill_tui(model), model)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[?25h")


if (__name__ == "__main__"):
    main()
