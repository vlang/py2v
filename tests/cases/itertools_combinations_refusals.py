"""Uses of itertools.combinations that stay as before: a tuple that is shown, stored,
compared, sliced or passed on, a keyword or starred argument, a target whose length
the source does not state, and a loop name read after its loop."""

from itertools import combinations


def shown(values: list[int]) -> None:
    for combo in combinations(values, 2):
        print(combo)


def stored(values: list[int]) -> list[tuple[int, int]]:
    found = []
    for pair in combinations(values, 2):
        found.append(pair)
    return found


def compared(values: list[int]) -> int:
    hits = 0
    for pair in combinations(values, 2):
        if pair == (1, 2):
            hits += 1
    return hits


def sliced(values: list[int]) -> int:
    total = 0
    for combo in combinations(values, 3):
        total += len(combo[1:])
    return total


def described(combo: tuple[int, ...]) -> int:
    return len(combo)


def passed(values: list[int]) -> int:
    return sum(described(combo) for combo in combinations(values, 2))


def keyword(values: list[int]) -> int:
    total = 0
    for a, b in combinations(values, r=2):
        total += a * b
    return total


def starred(values: list[int]) -> int:
    total = 0
    for combo in combinations(*[values], 2):
        total += len(combo)
    return total


def unstated(values: list[int], r: int) -> int:
    total = 0
    for a, b in combinations(values, r):
        total += a + b
    return total


def after_loop(values: list[int]) -> int:
    for combo in combinations(values, 2):
        if combo[0] > 1:
            break
    return combo[1]


def listed(values: list[int]) -> int:
    return len(list(combinations(values, 2)))


shown([1, 2, 3])
print(stored([1, 2, 3]), compared([1, 2, 3]), sliced([1, 2, 3, 4]), passed([1, 2, 3]))
print(keyword([1, 2, 3]), starred([1, 2, 3]), unstated([1, 2, 3], 2), after_loop([1, 2, 3]))
print(listed([1, 2, 3]))
