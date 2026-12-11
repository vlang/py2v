# Keep a tuple's native values in storage and give the whole tuple Python text at each sink.
RATIO_PAIR = (1.5, 2.5)


def show(values: tuple[float, ...], labels: tuple[str, ...]) -> None:
    print(values, labels, RATIO_PAIR)


def pair(a: float, b: float) -> tuple[float, float]:
    return a, b


def next_value(i: int) -> float:
    print(i)
    return i / 3.0


floats = (1e16, 1e-7, float("inf"), float("-inf"), float("nan"), -0.0)
labels = ("a'b", "a\\b", "é", "both'\"", "\t\n\r\x00\xa0\u2028")
one = ("one",)
ints = (1, 2)
show(RATIO_PAIR, labels)
print(floats, labels, one, (), ints)
print(str(floats), str(labels), f"{labels!r} {floats}")
print("%s %r" % (one, floats), "{} {label}".format(floats, label=labels))
print((next_value(1), next_value(2)), (next_value(3),))
print("value=" + str(one), len(str(floats)))
print(pair(0.5, 0.25))
