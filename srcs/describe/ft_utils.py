from math import sqrt


def ft_mean(lst: list[float]) -> float:
    return (sum(lst) / len(lst))


def ft_max(lst: list[float]) -> float:
    max: float = lst[0] if len(lst) > 0 else 0

    for ele in lst:
        max = ele if ele > max else max
    return (max)


def ft_min(lst: list[float]) -> float:
    min: float = lst[0] if len(lst) > 0 else 0

    for ele in lst:
        min = ele if ele < min else min
    return (min)


"""
Take a list of float as parameter

Return the standard deviation

The standard deviation measures how spread out values are around the mean.
"""
def ft_std(lst: list[float]) -> float:
    n: int = len(lst)
    if (n == 0):
        return (0.0)

    mean: float = ft_mean(lst)
    variance: float = sum((x - mean) ** 2 for x in lst) / n
    return (sqrt(variance))


"""
Take a list of float and a wanted percentage as parameters

Return a percentile

A percentile indicates the value below which a given percentage of
observations falls. This is calculated with linear interpolation method,
which is the default in NumPy.
"""
def ft_percentile(lst: list[float], p: float) -> float:
    if (not lst):
        return (0.0)
    if (p < 0 or p > 100):
        raise ValueError("Percentile must be between 0 and 100")

    # The list have to be sorted
    sorted_lst: list[float] = sorted(lst)

    # Calculate the position of the percentile
    index: float = (len(sorted_lst) - 1) * p / 100

    # Indexes around the percentile, in case of not integer percentile
    lower: int = int(index)
    upper: int = lower + 1

    if (upper >= len(sorted_lst)):
        return (sorted_lst[lower])

    # Perform linear interpolation and return percentile
    fraction: float = index - lower
    diff: float = sorted_lst[upper] - sorted_lst[lower]

    return (sorted_lst[lower] + fraction * diff)
