"""A size call must run before combinations_with_replacement copies a shared pool."""

from itertools import combinations_with_replacement


def size(xs: list[int]) -> int:
    xs.append(3)
    return 2


def run() -> None:
    xs = [1, 2]
    for t in combinations_with_replacement(xs, size(xs)):
        print(t[0], t[1])


run()
