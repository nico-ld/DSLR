import csv

MISSING: tuple[str, ...] = ("", "nan", "NaN", "NAN")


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
