import math
import os
from typing import Callable


# ---- Parsers: str -> value, or ValueError ----
def parse_int(s: str) -> int:
    v: int = int(s)
    if (v <= 0):
        raise ValueError(s)
    return (v)


def parse_float(s: str) -> float:
    v: float = float(s)
    if (not math.isfinite(v) or v <= 0):
        raise ValueError(s)
    return (v)

def parse_csv(s: str) -> str:
    if (not s.endswith(".csv") or not os.path.isfile(s)):
        raise ValueError(f"No such file or directory: '{s}'")
    return (s)

def parse_path(s: str) -> str:
    if (not os.path.isdir(os.path.dirname(s) or ".")):
        raise ValueError(f"No such file or directory: '{s}'")
    return (s)


def parse_choice(*options: str) -> Callable[[str], str]:
    def parse(s: str) -> str:
        for o in options:
            if o.lower() == s.lower():
                return (o)
        raise ValueError(f"Invalid Algorithm name: '{s}'")
    return (parse)
