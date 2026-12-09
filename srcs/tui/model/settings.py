import srcs.tui.render.fill_tui as fill
from srcs.tui.model.model import Model
from srcs.tui.render.keys import read_key
from srcs.tui.render.tui import Tui


def settings(model: Model) -> tuple[Model, int]:
    tui: Tui = fill.tui_settings(model)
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
