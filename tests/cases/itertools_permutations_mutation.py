"""A size call must run before permutations copies a shared pool."""

from itertools import permutations


def size(xs: list[int]) -> int:
    xs.append(3)
    return 2


def run() -> None:
    xs = [1, 2]
    for t in permutations(xs, size(xs)):
        print(t[0], t[1])


run()
