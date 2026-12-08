from srcs.tui.model.model import Model
from srcs.tui.render.keys import read_key
from srcs.tui.render.tui import Tui


def fill_tui(model: Model) -> Tui:
    tui: Tui = Tui()

    tui.add_line("Model Settings", style="\033[1m")
    tui.add_line()
    tui.add_line(f" Training Dataset : {model.dataset_test}", type="menu")
    tui.add_line(f" Training Epochs  : {model.epochs}", type="menu")
    tui.add_line(f" Learning rate    : {model.learning_rate}", type="menu")
    tui.add_line(f" Algorithm used   : {model.gradient}", type="menu")
    tui.add_line()
    tui.add_line(f" Testing Dataset  : {model.dataset_test}", type="menu")
    tui.add_line(f" Weights file     : {model.weights}", type="menu")
    tui.add_line(f" Output file      : {model.output}", type="menu")
    tui.add_line()
    tui.add_line("Go back", type="menu", justify="center")
    tui.add_separator()

    tui.add_line("Model features", style="\033[1m")
    tui.add_line(
        "-- Data Visualization --", justify="center", style="\033[1m\033[2m"
    )
    tui.add_line("Data part use the Training dataset only.", justify="center")
    tui.add_line(
        "Testing dataset don't have 'Hogwart houses',", justify="center"
    )
    tui.add_line("which is necessary to train the model", justify="center")
    tui.add_line()

    tui.add_line("-- AI --", justify="center", style="\033[1m\033[2m")
    tui.add_line("Train function use training dataset", justify="center")
    tui.add_line("Predict function use testing dataset", justify="center")
    return (tui)


def settings(model: Model) -> tuple[Model, int]:
    tui: Tui = fill_tui(model)
    while (True):
        func_idx: int | None = None
        while (func_idx is None):
            tui.render()
            match read_key():
                case "UP":      tui.move(-1)
                case "DOWN":    tui.move(1)
                case "ENTER":   func_idx = tui.current_option()
                case "QUIT":    return (model, 1)

    return (model, 0)
