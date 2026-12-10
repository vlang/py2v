# A comprehension over a list its loop rebinds: an addition of its items inside a call, a display
# or a formatted string keeps V's own operator, which V compiles there; one on the element's own
# arithmetic (through unary operators and conditional expressions) is checked for overflow.

def form1(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int(str(v + v)) for v in xs]
    return xs


def form2(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int(f"{v + v}") for v in xs]
    return xs


def form3(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int(f"{v + v!r}") for v in xs]
    return xs


def form4(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int("{}".format(v + v)) for v in xs]
    return xs


def form5(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int("%d" % (v + v)) for v in xs]
    return xs


def form6(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int("%s" % (v + v)) for v in xs]
    return xs


def form7(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int("%r" % (v + v)) for v in xs]
    return xs


def form8(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [max(v + v, 1) + 1 for v in xs]
    return xs


def form9(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [len(str([v + v])) for v in xs]
    return xs


def form10(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [len(str((v + v, 1))) for v in xs]
    return xs


def form11(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int(str(max(v + v, 1))) for v in xs]
    return xs


def form12(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [abs(v + v) for v in xs]
    return xs


def form13(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [(v + v) % 7 for v in xs]
    return xs


def form14(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [-(v + v) for v in xs]
    return xs


def form15(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [(v + v if v else 1) + 1 for v in xs]
    return xs


def mixed(n: int) -> list[int]:
    xs = [1]
    for _ in range(n):
        xs = [sum([x]) + x for x in xs]
    return xs


print(form1(2), form2(2), form3(2), form4(2), form5(2))
print(form6(2), form7(2), form8(2), form9(2), form10(2))
print(form11(2), form12(2), form13(2), form14(2), form15(2))
print(mixed(3))
