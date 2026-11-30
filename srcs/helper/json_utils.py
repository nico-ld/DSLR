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


def parse_payload(payload: dict[str, Any]) -> str | None:
    """Return the name of the first invalid key, or None if all is valid"""
    for key, expected_type in EXPECTED.items():
        # Check if name and type is right
        if (key not in payload or not isinstance(payload[key], expected_type)):
            return (key)

        # No more test for dict
        if (expected_type is dict):
            continue

        # Check if there is a list and if it's content is valid
        if (not payload[key] 
                or not all(isinstance(v, str) for v in payload[key])):
            return (key)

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
