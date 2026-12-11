def floored(a: float, b: float) -> float:
    return a // b


def mixed(n: int, b: float) -> float:
    return n // b


def scaled(a: float, n: int) -> float:
    return a // n


def remainder(a: float, b: float) -> float:
    return a % b


def guarded(a: float, b: float) -> float:
    return a // b if b != 0 else 0.0


def buckets(values: list[float], width: float) -> list[float]:
    return [v // width for v in values]


def label(a: float, b: float) -> str:
    return f"{a // b} {a % b:.2f}"


def steps(total: float, width: float = 0.25) -> float:
    return total // width


def shrink(levels: list[float], d: float) -> list[float]:
    levels[1] //= d
    x = levels[0]
    x //= d
    x //= 2.0
    return [x, levels[1]]


print(floored(7.0, 2.0), floored(-7.0, 2.0), floored(7.0, -2.0), floored(1.0, 0.1), floored(0.3, 0.1))
print(floored(-0.0, 3.0), floored(0.0, -3.0), floored(5.0, float("inf")), floored(-5.0, float("inf")))
print(floored(float("inf"), 3.0), floored(float("nan"), 2.0), floored(-1e-308, 1e308))
print(mixed(7, 2.0), scaled(7.5, 2), scaled(-7.5, 2), remainder(-7.5, 2.0), remainder(7.5, -2.0))
print(guarded(1.0, 0.0), guarded(9.0, 4.0), buckets([0.5, 1.5, -0.5], 1.0), label(7.0, 2.0))
print(steps(1.0), steps(1.0, 0.3), floored(7.0, 2.0) == 3.0, [floored(9.0, 2.0)], {"q": floored(9.0, 2.0)})
print(shrink([9.0, 9.0], 2.0))
