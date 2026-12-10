"""Python evaluates every argument before `combinations` copies its pool, so a size argument
that changes the pool keeps master's emission, which stops loudly, instead of reading the pool
before it changes."""
from itertools import combinations


def size(xs: list[int]) -> int:
    xs.append(3)
    return 2


def f():
    xs = [1, 2]
    for t in combinations(xs, size(xs)):
        print(t[0], t[1])


f()
