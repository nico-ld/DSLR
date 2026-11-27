"""
Helpers for model.py

simplify JSON read and write functions
"""

import json
import math
from typing import Any

EXPECTED: dict[str, type] = {
    "features": list, "houses": list, "normalization": dict, "thetas": dict
}


def load_payload(path: str) -> Any:
    """Load the wheights file, then return the payload"""
    try:
        with open(path) as file:
            payload: Any = json.load(file)
    except OSError as e:
        raise ValueError(
            f"cannot open {path}: {e.strerror or e}. "
            "Run logreg_train.py first"
        ) from e
    except json.JSONDecodeError as e:
        raise ValueError(
            f"{path} is not a valid weights file: {e.msg}"
        ) from e

    if (not isinstance(payload, dict)):
        raise ValueError(f"{path} is not a valid weights file")
    return (payload)


def parse_payload(payload) -> str | None:
    for key_p, key_e in payload.keys(), EXPECTED.keys():
        # Check if name and type is right
        if (key_p != key_e or not isinstance(payload[key_p], EXPECTED[key_e])):
            return (key_p)

        # No more test for dict
        if (EXPECTED[key_e] == dict):
            continue

        # Check if there is a list and if it's content is valid
        if (not payload[key_p] 
            or not all(isinstance(v, str) for v in payload[key_p])):
            return (key_p)

    return (None)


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
