# A list comprehension of values that may be None shows them as Python shows a list.


def f(n: int) -> int | None:
    return n if n > 0 else None


def name(n: int) -> str | None:
    return "it's " + str(n) if n > 0 else None


def half(n: int) -> float | None:
    return n / 2 if n > 0 else None


print([f(x) for x in range(-1, 2)])
print([name(x) for x in range(-1, 2)], f"{[half(x) for x in range(3)]}")
values = [f(1), f(0), f(2)]
print([v for v in values], [v for v in values if v is not None], "%s" % [f(x) for x in range(2)])
