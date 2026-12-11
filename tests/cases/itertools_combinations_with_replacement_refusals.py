"""Uses of itertools.combinations_with_replacement that stay as before: a tuple that is
shown or stored, a keyword argument, a target whose length the source does not state,
and a generator that is not run to its end."""

from itertools import combinations_with_replacement


def shown(values: list[int]) -> None:
    for combo in combinations_with_replacement(values, 2):
        print(combo)


def stored(values: list[int]) -> list[tuple[int, int]]:
    found = []
    for pair in combinations_with_replacement(values, 2):
        found.append(pair)
    return found


def keyword(values: list[int]) -> int:
    total = 0
    for a, b in combinations_with_replacement(values, r=2):
        total += a * b
    return total


def unstated(values: list[int], r: int) -> int:
    total = 0
    for a, b in combinations_with_replacement(values, r):
        total += a + b
    return total


def generator(values: list[int]) -> bool:
    return any(sum(pair) == 4 for pair in combinations_with_replacement(values, 2))


shown([1, 2])
print(stored([1, 2]), keyword([1, 2]), unstated([1, 2], 2), generator([1, 2]))
