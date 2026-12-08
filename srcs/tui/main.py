"""main.py - Main file of Outstanding part (the Tui)"""

from srcs.tui.model.model import Model
from srcs.tui.render.tui import Tui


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

    tui.render()


if (__name__ == "__main__"):
    main()
