import csv
import math

MISSING: tuple[str, ...] = ("", "nan", "NaN", "NAN")

FEATURES: tuple[str, ...] = (
    "Arithmancy",
    "Astronomy",
    "Herbology",
    "Defense Against the Dark Arts",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Care of Magical Creatures",
    "Charms",
    "Flying",
)


def load_numeric_columns(path: str) -> dict[str, list[float]]:
    """Read a CSV and keep only the numeric columns, without missing values"""

    with open(path, newline="") as f:
        reader: csv.DictReader = csv.DictReader(f)
        header: list[str] = list(reader.fieldnames or [])
        rows: list[dict[str, str]] = list(reader)

    columns: dict[str, list[float]] = {}
    for name in header:

        # Get value from each row for each column
        raw: list[str] = []
        for row in rows:
            if (row[name] is not None and row[name].strip() not in MISSING):
                raw.append(row[name].strip())

        if (not raw):
            continue

        try:
            # fill columns with every values
            columns[name] = [float(v) for v in raw]
        except ValueError:
            continue # at least one value is not a number -> not numeric
    return (columns)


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
