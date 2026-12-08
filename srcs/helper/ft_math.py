import typing as tp
from math import exp, isfinite, sqrt

T = tp.TypeVar("T")


def count(lst: list[float]) -> int:
    total: int = 0

    for num in lst:
        if (isfinite(num)):
            total += 1
    return (total)


def mean(lst: list[float]) -> float:
    total: float = 0
    size: int = 0

    for num in lst:
        if (isfinite(num)):
            total += num
            size += 1
    if (size == 0):
        return (float('NaN'))
    return (total / size)


# Helper for min/max function -> avoid to start with NaN
def first_num(it: tp.Iterator) -> T | None:
    for ele in it:
        if (isfinite(ele)):
            return (ele)
    return (None)


def max(lst: tp.Iterable[T]) -> T:
    it: tp.Iterator = iter(lst)
    max: T | None = first_num(next(it))
    if (not max):
        raise ValueError("Invalid list: no valid number")

    for ele in it:
        if (isfinite(ele)):
            max = ele if ele > max else max
    return (max)

def min(lst: tp.Iterable[T]) -> T:
    it: tp.Iterator = iter(lst)
    min: T | None = first_num(next(it))
    if (not min):
        raise ValueError("Invalid list: no valid number")

    for ele in it:
        if (isfinite(ele)):
            min = ele if ele < min else min
    return (min)


"""
Take a list of float as parameter

Return the standard deviation

The standard deviation measures how spread out values are around the mean.
"""
def std(lst: list[float]) -> float:
    n: int = 0
    for num in lst:
        if (isfinite(num)):
            n += 1
    if (n < 2):
        return (0.0)

    mean_t: float = mean(lst)
    # variance: float = sum((x - mean_t) ** 2 for x in lst) / n
    total: float = 0
    for x in lst:
        if (x != x):
            continue
        total += (x - mean_t) ** 2
    return (sqrt(total / (n - 1)))


"""
Take a list of float and a wanted percentage as parameters

Return a percentile

A percentile indicates the value below which a given percentage of
observations falls. This is calculated with linear interpolation method,
which is the default in NumPy.
"""
def percentile(lst: list[float], p: float) -> float:
    if (p < 0 or p > 100):
        raise ValueError("Percentile must be between 0 and 100")

    # NaN must be removed before sorting: comparisons with NaN are
    # always False, so sorted() would return a wrongly ordered list
    sorted_lst: list[float] = sorted(x for x in lst if x == x)

    # Empty list, or only NaN
    if (not sorted_lst):
        return (0.0)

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


def sigmoid(value: float) -> float:
    """Logistic function g(z) = 1 / (1 + e^-z), with overflow protection."""
    if (value < -35.0):
        return (0.0)
    if (value > 35.0):
        return (1.0)
    return (1.0 / (1.0 + exp(-value)))
