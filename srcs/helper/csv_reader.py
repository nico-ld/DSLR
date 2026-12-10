import csv
import math

from srcs.helper.hogwarts_constants import FEATURES, HOUSES


def load_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file and return its header and its rows."""
    try:
        with open(path, newline="") as file:
            #restval adds a blank line if a line as less fields than the header
            reader = csv.DictReader(file, restval="")
            # the [] also means None in python,
            # needed so we check if there's no header without crashing
            header = list(reader.fieldnames or [])
            rows: list[dict[str, str]] = []
            for line_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"{path}:{line_number}: too many fields")
                rows.append(row)
    except OSError as error:
        raise ValueError(
            f"cannot open {path}: {error.strerror or error}"
        ) from error
    except csv.Error as error:
        raise ValueError(f"{path}: {error}") from error

    if (not header):
        raise ValueError(f"{path}: empty file")
    if (not rows):
        raise ValueError(f"{path}: no data row")
    return (header, rows)


def check_columns(header: list[str], columns: list[str], path: str) -> None:
    """Raise error when a required column is missing from a CSV."""
    missing = [name for name in columns if name not in header]
    if (missing):
        raise ValueError(
            f"{path}: missing column(s): {', '.join(missing)}"
        )


def to_float(raw: str | None) -> float | None:
    """Convert a CSV cell to float, or return None if it is missing."""
    if (raw is None):
        return (None)
    text = raw.strip()
    if (not text or text.lower() == "nan"):
        return (None)
    try:
        value = float(text)
    except ValueError:
        return (None)
    return (value if math.isfinite(value) else None)
#yeah, awful signature, but it works ?


def load_features(
    path: str, add_index: bool = False
) -> tuple[list[str], dict[str, list[float]]]:
    """Return value of a csv row by row aligned by student

    path: path to csv
    add_index: boolean to add Index column (used for describe)
    """
    header, rows = load_csv(path)

    columns: tuple[str, ...] = ("Index", *FEATURES) if add_index else FEATURES
    required: list[str] = list(columns)
    if (not add_index):
        required.append("Hogwarts House")
    check_columns(header, required, path)

    houses: list[str] = []
    features: dict[str, list[float]] = {f: [] for f in columns}

    for row in rows:
        # Skip a student whose House is empty or unknown
        if (not add_index):
            if (row["Hogwarts House"] not in HOUSES):
                continue
            houses.append(row["Hogwarts House"])

        for column in columns:
            converted: float | None = to_float(row[column])
            features[column].append(
                float('NaN') if converted is None else converted
            )

    # No student kept: a test dataset has no house, nothing to work on
    if (not add_index and not houses):
        raise ValueError(
            f"{path}: no student with a know Hogwarts House "
            "(is it a test dataset?)"
        )

    return (houses, features)