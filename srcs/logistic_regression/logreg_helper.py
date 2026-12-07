from operator import mul

import srcs.helper.csv_reader as csv

DEFAULT_WEIGHTS: str = "models/weights.json"


def build_matrix(
    rows: list[dict[str, str]],
    features: tuple[str, ...],
    means: list[float],
    stds: list[float],
) -> list[list[float]]:
    """Build the normalized feature matrix.

    A missing value is replaced by the feature mean (becomes 0 after
    standardization).
    """
    if (len(features) != len(means) or len(features) != len(stds)):
        raise ValueError("features, means and stds must have the same length")

    print("Building matrix\033[s...", end="")

    matrix: list[list[float]] = []
    for row in rows:
        values: list[float] = []
        for index, feature in enumerate(features):
            value: float | None = csv.to_float(row.get(feature, ""))
            if (value is None):
                value = means[index]
            values.append((value - means[index]) / stds[index])

        matrix.append(values)
    print("\033[u\033[92m  Done !\033[0m")
    return (matrix)


#linear regression calculus
def linear_score(theta: list[float], features: list[float]) -> float:
    """Compute theta^T x, where theta[0] is the intercept."""
    return (theta[0] + sum(map(mul, theta[1:], features)))
