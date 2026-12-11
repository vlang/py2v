def ratio(a: float, b: float) -> float:
    return a / b


def mixed(n: int, b: float) -> float:
    return n / b


def scaled(a: float, n: int) -> float:
    return a / n


def guarded(a: float, b: float) -> float:
    return a / b if b != 0 else 0.0


def negated(a: float, b: float) -> float:
    return 0.0 if not b else a / b


def other_name(a: float, b: float, c: float) -> float:
    return a / c if b else -1.0


def harmonic(n: int) -> float:
    total = 0.0
    for i in range(1, n + 1):
        total += 1.0 / i
    return total


def shares(values: list[float], whole: float) -> list[float]:
    return [v / whole for v in values]


def label(a: float, b: float) -> str:
    return f"{a / b:.3f} {a / b}"


def per_unit(total: float, units: float = 4.0) -> float:
    return total / units


def shrink(levels: list[float], d: float) -> None:
    levels[0] /= d
    x = 3.0
    x /= d
    x /= 2
    print(levels, x)


print(ratio(1.0, 4.0), ratio(-1.0, float("inf")), ratio(float("nan"), 2.0), ratio(1.0, -8.0))
print(ratio(-0.0, 5.0), ratio(0.0, -5.0), ratio(float("inf"), 2.0))
print(mixed(3, 2.0), scaled(3.0, 2), scaled(1.0, -3))
print(guarded(1.0, 2.0), guarded(1.0, 0.0), guarded(1.0, -0.0), negated(1.0, 4.0), negated(1.0, 0.0))
print(other_name(1.0, 0.0, 0.0), other_name(1.0, 1.0, 4.0))
print(harmonic(4))
print(shares([1.0, 3.0], 4.0))
print(label(1.0, 3.0))
print(per_unit(10.0), per_unit(10.0, 5.0))
print(ratio(1.0, 3.0) > 0.3, [ratio(1.0, 2.0)], {"half": ratio(1.0, 2.0)})
shrink([1.0, 2.0], 2.0)
