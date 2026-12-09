from srcs.tui.model.model import FUNCTIONS, Model
from srcs.tui.render.tui import Tui


def tui_settings(model: Model) -> Tui:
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


def tui_home(model: Model) -> Tui:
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
