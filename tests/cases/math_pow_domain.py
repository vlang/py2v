import math


def power(x: float, y: float) -> float:
    return math.pow(x, y)


def mixed(n: int, k: int) -> float:
    return math.pow(n, k)


def roots(values: list[float]) -> list[float]:
    return [math.pow(v, 0.5) for v in values]


def label(x: float) -> str:
    return f"{math.pow(x, 0.5):.3f} {math.pow(x, 3)}"


def scaled(x: float, e: float = 2.0) -> float:
    return math.pow(x, e)


print(power(2.0, 0.5), power(float("nan"), 0.0), power(1.0, float("nan")), power(-1.0, float("inf")))
print(power(0.0, float("-inf")), power(float("-inf"), 3.0), power(float("-inf"), -3.0), power(float("inf"), -0.5))
print(power(-0.0, 3.0), power(1e-200, 2.0), power(0.5, 1e10), power(-2.0, 3.0), power(0.0, 0.0), power(10.0, 308.0))
print(mixed(2, 3), mixed(2, -1), math.pow(-8.0, 3), roots([4.0, 2.0]), label(2.0), scaled(3.0), scaled(4.0, 0.5))
print(power(2.0, 3.0) == 8.0, [power(2.0, 0.5)], {"cube": power(2.0, 3.0)})
