import readline # noqa: F401 gives the input() working arrows/backspace
from dataclasses import dataclass
from typing import Any, Callable

import srcs.tui.render.fill_tui as fill
from srcs.tui.model.model import GRADIENTS, Model
from srcs.tui.model.parser import *
from srcs.tui.render.ft_input import ft_input
from srcs.tui.render.keys import read_key
from srcs.tui.render.tui import Tui


@dataclass
class Field:
    label: str
    attr: str   # Attribute name on Model
    parse: Callable[[str], Any]


TRAIN: list[Field] = [
    Field("Training Dataset", "dataset_train", parse_csv),
    Field("Training Epoch", "epochs", parse_int),
    Field("Learning rate", "learning_rate", parse_float),
    Field("Algorithm used", "gradient", parse_choice(*GRADIENTS.values())),
    Field("Batch size", "batch_size", parse_int),
]
PREDICT: list[Field] = [
    Field("Testing Dataset", "dataset_test", parse_csv),
    Field("Weights file", "weights", parse_path),
    Field("Output file", "output", parse_path)
]


def edit(tui: Tui, idx: int, model: Model, field: Field) -> str | None:
    prefix: str = fill.field_text(field)
    tui.set_text(idx, prefix)
    tui.render(highlight=False, commands="Enter to confirm - Escape to cancel")
    tui.goto(idx, len(prefix))

    error: str | None = None
    print("\033[?25h", end="", flush=True)

    try:
        raw: str = ft_input().strip()
    except EOFError:
        raw = ""

    if (raw):
        try:
            setattr(model, field.attr, field.parse(raw))
        except ValueError as err:
            error = str(err)

    # redraw the line with the (possibly unchanged) current value
    tui.set_text(idx, fill.field_text(field, getattr(model, field.attr)))
    return (error)


def edit_gradient(tui: Tui, idx: int, model: Model, field: Field) -> None:
    error: str | None = None
    lst: list[str] = list(GRADIENTS.keys())
    curr: int = [
        index for index, algo in enumerate(list(GRADIENTS.values()))
        if algo == model.gradient
    ][0]

    while (True):
        prefix: str = fill.field_text(field, f"< {GRADIENTS[lst[curr]]} >")
        tui.set_text(idx, prefix)
        tui.render(
            highlight=False,
            commands="<-/-> move - Enter to select (Escape to cancel)",
            error=error
        )

        match read_key():
            case "ESCAPE":
                return
            case "LEFT":
                curr = (curr - 1) % len(lst)
                continue
            case "RIGHT":
                curr = (curr + 1) % len(lst)
                continue
            case "ENTER":
                try:
                    setattr(model, field.attr, 
                        field.parse(GRADIENTS[lst[curr]]))
                    break
                except ValueError as err: error = str(err)

    tui.set_text(idx, fill.field_text(field, getattr(model, field.attr)))


def settings(model: Model) -> tuple[Model, int]:
    fields: dict[int, Field] = {}
    tui: Tui = fill.tui_settings(model, fields)
    error: str | None = None

    while (True):
        tui.render(error=error)
        match read_key():
            case "UP":      tui.move(-1)
            case "DOWN":    tui.move(1)
            case "QUIT" | "ESCAPE":    return (model, 1)
            case "ENTER":
                idx = tui.current_option(in_lines=True)
                field = fields.get(idx)
                if (field is None):
                    return (model, 0)
                elif (field.attr == "gradient"):
                    edit_gradient(tui, idx, model, field)
                else:
                    error = edit(tui, idx, model, field)
