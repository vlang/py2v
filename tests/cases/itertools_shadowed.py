"""Names of itertools functions that are not itertools' where the call is made."""

from itertools import combinations, product


def own() -> int:
    def combinations(items: list[int], r: int) -> list[list[int]]:
        return [items[:r], items[r:]]

    total = 0
    for combo in combinations([1, 2, 3], 1):
        total += combo[0]
    return total


def library() -> int:
    total = 0
    for a, b in combinations([1, 2, 3], 2):
        total += a * b
    for c, d in product([1], [2]):
        total += c + d
    return total


print(own(), library())
