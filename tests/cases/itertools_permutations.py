"""itertools.permutations where each tuple is read item by item."""

import itertools
import itertools as tools
from itertools import permutations
from itertools import permutations as orderings
from itertools import permutations as enumerate


def words(letters: str, n: int) -> list[str]:
    return ["".join(p) for p in permutations(letters, n)]


def first_order(values: list[int]) -> list[int]:
    for perm in permutations(values, 2):
        if perm[0] > perm[-1]:
            return list(perm)
    return []


def stops_early(n: int) -> int:
    seen = 0
    for perm in permutations(range(n), 4):
        seen += 1
        if perm[3] == 4:
            break
    return seen


def pandigital(digits: str) -> int:
    best = 0
    for perm in itertools.permutations(digits):
        value = int("".join(perm))
        if value % 7 == 0 and value > best:
            best = value
    return best


def duplicates() -> None:
    for a, b, c in permutations([1, 1, 2], 3):
        print(a, b, c)


def sizes(values: list[str]) -> None:
    for r in range(len(values) + 2):
        n = 0
        for perm in permutations(values, r):
            n += 1 + len(perm)
        print(r, n)


def triplet(values: list[int], target: int) -> list[int]:
    for perm in orderings(values, 3):
        if sum(perm) == target:
            return sorted(perm)
    return [0, 0, 0]


def nested() -> int:
    total = 0
    for a, b in permutations([1, 2, 3], 2):
        for perm in permutations([a, b, a * b], 3):
            total += perm[0] * perm[1] - perm[2]
    return total


def item() -> int:
    print("pool")
    return 1


def size() -> int:
    print("size")
    return 2


def order() -> None:
    for a, b in permutations([item(), 2], 2):
        print(a, b)
        break
    for t in permutations([item(), 2], size()):
        print(len(t))
        break


def main() -> None:
    print(words("abcd", 3))
    print(first_order([3, 1, 2]))
    print(stops_early(12))
    print(pandigital("1234"))
    duplicates()
    sizes(["x", "y"])
    print(triplet([5, 1, 4, 2], 7))
    print(nested())
    order()
    for a, b in enumerate("é🙂", 2):
        print(a, b)
    for _ in tools.permutations(range(3, 0, -2), 1):
        print("discarded")
    nothing: list[int] = []
    for perm in permutations(nothing):
        print("one empty permutation", len(perm))


if __name__ == "__main__":
    main()
