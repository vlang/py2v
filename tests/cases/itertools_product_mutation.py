"""Python evaluates every argument before `product` copies its pools, so an argument that
changes an earlier pool keeps master's emission, which stops loudly."""
from itertools import product


def second(xs: list[int]) -> list[int]:
    xs.append(2)
    return [3]


def times(xs: list[int]) -> int:
    xs.append(2)
    return 1


def f():
    xs = [1]
    for t in product(xs, second(xs)):
        print(t[0], t[1])
    ys = [1]
    for t in product(ys, repeat=times(ys)):
        print(t[0])


f()
