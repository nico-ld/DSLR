"""main.py - Main file of Outstanding part (the Tui)"""

from srcs.tui.model.model import Model
from srcs.tui.render.keys import read_key
from srcs.tui.render.tui import Tui


def loop(tui: Tui, model: Model) -> None:
    while (True):
        tui.render()
        match read_key():
            case "UP":
                tui.move(-1)
            case "DOWN":
                tui.move(1)
            case "EOF" | "ESCAPE":
                return


def main() -> None:
    # Create and init objects
    tui: Tui = Tui()
    model: Model = Model()

    tui.add_line(f"Training Dataset : {model.dataset_test}")
    tui.add_line(f"Training Epochs  : {model.epochs}")
    tui.add_line(f"Learning rate    : {model.learning_rate}")
    tui.add_line(f"Algorithm used   : {model.gradient}")
    tui.add_separator()
    tui.add_line("This is a menu option", type="menu", justify="center")
    tui.add_line("This is a second menu option", type="menu", justify="center")
    tui.add_line("This is to check accuracy", type="menu", justify="center")
    try:

        loop(tui, model)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[?25h")


if (__name__ == "__main__"):
    main()
