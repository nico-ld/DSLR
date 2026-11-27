import json
import math
from pathlib import Path


def save_weights(
    path: str,
    features: tuple[str, ...],
    houses: tuple[str, ...],
    means: list[float],
    stds: list[float],
    models: list[list[float]],
    learning_rate: float,
    epochs: int,
    samples: int,
) -> None:
    """Write the trained weights and preprocessing data as JSON."""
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
        "training": {
            "algorithm": "batch gradient descent",
            "learning_rate": learning_rate,
            "epochs": epochs,
            "samples": samples,
        },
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


#helper for load_weights
def float_list(values: object, name: str) -> list[float]:
    """Validate a JSON list of numbers and return it as a list of floats."""
    if (not isinstance(values, list)):
        raise ValueError(f"invalid weights file: '{name}' must be a list")

    numbers: list[float] = []
    for value in values:
        if (isinstance(value, bool) or not isinstance(value, (int, float))):
            raise ValueError(
                f"invalid weights file: '{name}' must contain numbers"
            )
        number: float = float(value)
        if (not math.isfinite(number)):
            raise ValueError(
                f"invalid weights file: '{name}' contains a non-finite number"
            )
        numbers.append(number)
    return (numbers)


#load, validate and normalize json struct of a trained model
def load_weights(path: str) -> dict:
    """Load the weights file and check that it has the expected structure."""
    try:
        with open(path) as file:
            payload = json.load(file)
    except OSError as error:
        raise ValueError(
            f"cannot open {path}: {error.strerror or error}. "
            "Run logreg_train.py first"
        ) from error
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path} is not a valid weights file: {error.msg}"
        ) from error

    if (not isinstance(payload, dict)):
        raise ValueError(f"{path} is not a valid weights file")

    features = payload.get("features")
    houses = payload.get("houses")
    normalization = payload.get("normalization")
    thetas = payload.get("thetas")

    if (not isinstance(features, list) or not features
            or not all(isinstance(name, str) for name in features)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'features' field"
        )
    if (not isinstance(houses, list) or not houses
            or not all(isinstance(house, str) for house in houses)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'houses' field"
        )
    if (len(set(houses)) != len(houses)):
        raise ValueError(
            f"{path} is not a valid weights file: duplicate house names"
        )
    if (not isinstance(normalization, dict)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'normalization' field"
        )
    if (not isinstance(thetas, dict)):
        raise ValueError(
            f"{path} is not a valid weights file: bad 'thetas' field"
        )

    means = float_list(normalization.get("means"), "normalization.means")
    stds = float_list(normalization.get("stds"), "normalization.stds")
    if (len(means) != len(features) or len(stds) != len(features)):
        raise ValueError(
            f"{path} is not a valid weights file: normalization size mismatch"
        )
    if (any(std <= 0.0 for std in stds)):
        raise ValueError(
            f"{path} is not a valid weights file: non-positive standard "
            "deviation"
        )
    if (set(thetas) != set(houses)):
        raise ValueError(
            f"{path} is not a valid weights file: theta/house mismatch"
        )

    models: dict[str, list[float]] = {}
    for house in houses:
        theta = float_list(thetas[house], f"thetas.{house}")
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
