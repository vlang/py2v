from typing import Any


def int_forms() -> None:
    xs = [10, 20, 30, 40, 50, 60, 70]
    a = xs.pop()
    b = xs.pop(0)
    c = xs.pop(1)
    d = xs.pop(-1)
    e = xs.pop(-2)
    print(a, b, c, d, e, xs)
    ys = [1, 2, 3, 4, 5]
    i = 2
    f = ys.pop(i)
    j = -1
    g = ys.pop(j)
    ys.pop(0)
    print(f, g, ys)


def str_forms(words: list[str]) -> str:
    first = words.pop(0)
    last = words.pop(-1)
    return first + last + "".join(words)


def other_forms() -> None:
    fs = [1.5, 2.5, 3.5]
    print(fs.pop(0), fs.pop(-1), fs)
    bs = [True, False, True]
    print(bs.pop(1), len(bs), bs[0], bs[-1])
    grid = [[1], [2, 3], [4]]
    row = grid.pop(0)
    print(row, grid)


def any_forms(items: list[Any]) -> None:
    popped: list[Any] = [items.pop(0), items.pop(), items.pop(-2)]
    print(popped, items)
    head: Any = items.pop(0)
    print(str(head), items)


def shared_forms() -> None:
    a = [1, 2, 3, 4, 5]
    b = a
    x = a.pop(0)
    y = b.pop(-1)
    z = a.pop(1)
    print(x, y, z, a, b)


int_forms()
print(str_forms(["a", "b", "c", "d"]))
other_forms()
any_forms([1, "two", 3.0, None, 5])
shared_forms()
