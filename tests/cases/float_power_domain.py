def power(a: float, b: float) -> float:
    return a ** b


def mixed(n: int, b: float) -> float:
    return n ** b


def inverse(n: int) -> float:
    return n ** -1


def builtin(a: float, k: int) -> float:
    return pow(a, k)


def grow(a: float, b: float) -> list[float]:
    x = a
    x **= b
    values = [a, a]
    values[1] **= b
    return [x, values[1]]


def squares(values: list[float]) -> list[float]:
    return [v ** 2 for v in values]


def label(a: float) -> str:
    return f"{a ** 0.5} {a ** 2:.1f}"


def scaled(a: float, e: float = 2.0) -> float:
    return a ** e


print(power(2.0, 10.0), power(-2.0, 3.0), power(0.0, 0.0), power(float("nan"), 0.0), power(1.0, float("nan")))
print(power(-1.0, float("inf")), power(0.0, float("-inf")), power(0.0, float("inf")), power(1e-200, 2.0))
print(power(-0.0, 3.0), power(-0.0, 2.5), power(-0.0, 0.5), power(0.0, 3.0), power(0.5, 1e10), power(-0.5, 1e10))
print(power(float("-inf"), 3.0), power(float("-inf"), -3.0), power(float("inf"), 0.5), power(float("-inf"), 2.5))
print(power(10.0, 308.0), power(2.0, -1074.0), power(float("nan"), 2.0), power(-1.0, float("nan")))
print(mixed(2, 0.5), mixed(-2, 2.0), inverse(4), inverse(-2), builtin(2.0, 3), builtin(2.0, -2))
print(2 ** -1, 10 ** -2, 2.0 ** 0.5, (-2.0) ** 3, 0.0 ** 2, pow(4, -1))
print(grow(2.0, 3.0), squares([1.5, -2.0]), label(2.0), scaled(3.0), scaled(4.0, 0.5))
print(power(2.0, 3.0) == 8.0, [power(2.0, 0.5)], {"root": power(4.0, 0.5)})
