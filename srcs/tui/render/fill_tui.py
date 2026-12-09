from srcs.tui.model.model import FUNCTIONS, Model
from srcs.tui.model.settings import PREDICT, TRAIN, Field
from srcs.tui.render.tui import Tui


def field_text(f: Field, value: object = "") -> str:
    return (f" {f.label:<16} : {value}")


def tui_settings(model: Model, fields: dict[int, Field]) -> Tui:
    tui: Tui = Tui()

    def add_fields(group: list[Field]) -> None:
        for f in group:
            idx = tui.add_line(field_text(f, getattr(model, f.attr)), type="menu")
            fields[idx] = f

    tui.add_line("Model Settings", style="\033[1m")
    tui.add_line()
    add_fields(TRAIN)
    tui.add_line()
    add_fields(PREDICT)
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
    tui.add_line(f" Training Dataset : {model.dataset_train}")
    tui.add_line(f" Training Epochs  : {model.epochs}")
    tui.add_line(f" Learning rate    : {model.learning_rate}")
    tui.add_line(f" Algorithm used   : {model.gradient}")
    tui.add_line(f" Batch size       : {model.batch_size}")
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
