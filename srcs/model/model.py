"""model.py - Main functions to use or save a model

save_weights -> save a training, a model
load_weights -> load a model
"""

import json
from pathlib import Path
from typing import Any

import srcs.helper.json_utils as ft
from srcs.helper.hogwarts_constants import HOUSES, OPTIMIZED_FEATURES
from srcs.logistic_regression.logreg_train_helper import (
    DEFAULT_ALGORITHM,
    DEFAULT_EPOCHS,
    DEFAULT_LEARNING_RATE,
)


def save_weights(
    path: str,
    means: list[float],
    stds: list[float],
    models: list[list[float]],
    samples: int,
    features: tuple[str, ...] = OPTIMIZED_FEATURES,
    houses: tuple[str, ...] = HOUSES,
    learning_rate: float = DEFAULT_LEARNING_RATE,
    epochs: int = DEFAULT_EPOCHS,
    algorithm: str = DEFAULT_ALGORITHM,
    batch_size: int | None = None,
) -> None:
    """Write the trained weights and preprocessing data as JSON."""
    training: dict[str, Any] = {
        "algorithm": f"{algorithm} gradient descent",
        "learning_rate": learning_rate,
        "epochs": epochs,
        "samples": samples,
    }
    if (batch_size is not None):
        training["batch_size"] = batch_size

    payload = {
        "features": list(features),
        "houses": list(houses),
        "normalization": {
            "means": means,
            "stds": stds,
        },
        "thetas": {
            house: theta
            for house, theta in zip(houses, models)
        },
        "training": training,
    }

    try:
        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w") as file:
            json.dump(payload, file, indent=2, allow_nan=False)
            file.write("\n")
    except OSError as error:
        raise ValueError(
            f"cannot write {path}: {error.strerror or error}"
        ) from error


#load, validate and normalize json struct of a trained model
def load_weights(path: str) -> dict:
    """Load the weights file and check that it has the expected structure."""
    payload: Any = ft.load_payload(path)

    error: str | None = ft.parse_payload(payload)
    if (error is not None):
        raise ValueError(
            f"{path} is not a valid weigths file: bad '{error}' field"
        )

    # Get values
    features: list[str] = payload["features"]
    houses: list[str] = payload["houses"]
    normalization: dict[str, Any] = payload["normalization"]
    thetas: dict[str, Any] = payload["thetas"]

    means = ft.float_list(normalization.get("means"), "normalization.means")
    stds = ft.float_list(normalization.get("stds"), "normalization.stds")
    if (len(means) != len(features) or len(stds) != len(features)):
        raise ValueError(
            f"{path} is not a valid weights file: normalization size mismatch"
        )
    if (any(std <= 0.0 for std in stds)):
        raise ValueError(
            f"{path} is not a valid weights file: "
            "non-positive standard deviation"
        )
    if (set(thetas) != set(houses)):
        raise ValueError(
            f"{path} is not a valid weights file: theta/house mismatch"
        )

    models: dict[str, list[float]] = {}
    for house in houses:
        theta = ft.float_list(thetas[house], f"thetas.{house}")
        if (len(theta) != len(features) + 1):
            raise ValueError(
                f"{path} is not a valid weights file: bad theta size "
                f"for {house}"
            )
        models[house] = theta

    return ({
        "features": features,
        "houses": houses,
        "means": means,
        "stds": stds,
        "thetas": models,
    })
