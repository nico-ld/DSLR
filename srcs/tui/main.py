"""main.py - Main file of Outstanding part (the Tui)"""

from typing import Any, Callable

from srcs.tui.model.model import Model
from srcs.tui.render.keys import read_key, wait_key
from srcs.tui.render.tui import Tui
from srcs.visualization.histogram import histogram
from srcs.visualization.pair_plot import pair_plot
from srcs.visualization.scatter_plot import scatter_plot


def fill_tui(model: Model) -> Tui:
    tui: Tui = Tui()

    tui.add_line(f"Training Dataset : {model.dataset_test}")
    tui.add_line(f"Training Epochs  : {model.epochs}")
    tui.add_line(f"Learning rate    : {model.learning_rate}")
    tui.add_line(f"Algorithm used   : {model.gradient}")
    tui.add_separator()
    tui.add_line("Histogram", type="menu", justify="center")
    tui.add_line("Scatter plot (most similar features)", type="menu", justify="center")
    tui.add_line("pair plot", type="menu", justify="center")
    tui.add_line("Exit", type="menu", justify="center")

    return (tui)


def loop(tui: Tui, model: Model, actions: list[Callable[[Any], Any]]) -> None:
    while (True):
        action: int | None = None
        while (action is None):
            tui.render()
            match read_key():
                case "UP":      tui.move(-1)
                case "DOWN":    tui.move(1)
                case "ENTER":   action = tui.current_option()
                case "EOF" | "ESCAPE": return

        # If not in actions list -> Exit
        if (action >= len(actions)):
            return
        else:
            print("\033[H\033[K\033[J")
            actions[action](model.dataset_train)
            wait_key()


def main() -> None:
    model: Model = Model()
    actions: list[Callable[[Any], Any]] = [
        histogram,
        scatter_plot,
        pair_plot
    ]

    try:
        loop(fill_tui(model), model, actions)
    except KeyboardInterrupt:
        pass
    finally:
        print("\033[?25h")


if (__name__ == "__main__"):
    main()
