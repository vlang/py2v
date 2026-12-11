"""Uses of itertools.permutations that stay as before: a tuple that is shown, used as
a key or sliced, a keyword argument, a target whose length the source does not state,
and a generator that is not run to its end."""

from itertools import permutations


def shown(values: list[int]) -> None:
    for perm in permutations(values, 2):
        print(perm)


def keyed(values: list[int]) -> dict[tuple[int, ...], int]:
    table = {}
    for perm in permutations(values):
        table[perm] = perm[0]
    return table


def sliced(values: list[int]) -> int:
    total = 0
    for perm in permutations(values):
        total += sum(perm[:2])
    return total


def keyword(values: list[int]) -> int:
    total = 0
    for perm in permutations(values, r=2):
        total += perm[0]
    return total


def unstated(values: list[int]) -> int:
    total = 0
    for a, b in permutations(values):
        total += a - b
    return total


def generator(values: list[int]) -> bool:
    return any(sum(perm) == 3 for perm in permutations(values, 2))


shown([1, 2])
print(keyed([1, 2]), sliced([1, 2, 3]), keyword([1, 2]), unstated([1, 2]), generator([1, 2]))
