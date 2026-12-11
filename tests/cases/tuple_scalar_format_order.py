# Evaluate format arguments once in source order, even if fields repeat them or skip one.
def mark(n: int) -> float:
    print(n)
    return n / 2.0


print("{1}/{0!r}/{1!s}".format((mark(1),), (mark(2),), (mark(3),)))
print("{b} {a} {b}".format(a=(mark(4),), b=(mark(5),)))
labels = ("a'b", "é")
print("%s / %r" % labels)
floats = (1e-7, -0.0)
print("%r / %s" % floats)
print(f"{floats:} {labels!r}")
rendered = [str(labels), repr(labels)]
print(rendered, {"text": repr(labels)})
print(["{!r}".format(labels), f"{labels!r}"])


def render(values: tuple[str, ...]) -> str:
    return repr(values)


print([render(labels)], "repr=" + repr(labels), len(repr(labels)))
