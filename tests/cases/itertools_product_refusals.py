"""Uses of itertools.product that stay as before: a tuple that is shown, stored or
compared, a starred argument, items of two kinds, a target whose length the source
does not state, and a generator that is not run to its end."""

from itertools import product


def shown(values: list[int]) -> None:
    for pair in product(values, repeat=2):
        print(pair)


def stored(values: list[int]) -> list[tuple[int, int]]:
    found = []
    for pair in product(values, values):
        found.append(pair)
    return found


def compared(values: list[int]) -> int:
    hits = 0
    for pair in product(values, [1]):
        if pair == (2, 1):
            hits += 1
    return hits


def starred(pools: list[list[int]]) -> int:
    total = 0
    for item in product(*pools):
        total += sum(item)
    return total


def mixed(values: list[int], word: str) -> int:
    total = 0
    for n, letter in product(values, word):
        total += n * len(letter)
    return total


def unstated_repeat(values: list[int], n: int) -> int:
    total = 0
    for a, b in product(values, repeat=n):
        total += a * b
    return total


def generator(values: list[int]) -> bool:
    return any(sum(pair) == 3 for pair in product(values, values))


shown([1, 2])
print(stored([1, 2]), compared([1, 2]), starred([[1], [2]]), mixed([1], "ab"))
print(unstated_repeat([1, 2], 2), generator([1, 2]))
