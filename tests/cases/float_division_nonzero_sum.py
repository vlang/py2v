def integral(coefficients: list[float]) -> list[float]:
    result = [0.0] * (len(coefficients) + 1)
    for i in range(len(coefficients)):
        result[i + 1] = coefficients[i] / (i + 1)
    return result


def smoothed(values: list[float], total: float) -> float:
    return total / (len(values) + 1)


def buckets(values: list[float], width: float) -> float:
    return width // (2 + len(values))


def shrink(count: int) -> list[float]:
    levels = [3.0] * count
    for i in range(1, count):
        levels[i] /= i + 1
    return levels


def shifted(total: float, n: int) -> float:
    return total / (n + 1)


def lowered(total: float, n: int) -> float:
    return total / (len([n]) - 1 + n)


print(integral([3.0, 2.0, 1.0]), smoothed([], 3.0), smoothed([1.0], 3.0), buckets([1.0], 7.0))
print(shrink(3), shifted(3.0, 2), shifted(3.0, -2), lowered(3.0, 2))
