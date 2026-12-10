"""itertools.combinations where each tuple is read item by item."""

import itertools
from itertools import combinations
from itertools import combinations as choose


def pairs_with_sum(arr: list[int], req_sum: int) -> int:
    return len([1 for a, b in combinations(arr, 2) if a + b == req_sum])


def triples(n: int) -> None:
    for a, b, c in combinations(range(n), 3):
        print(a, b, c)


def letters(word: str) -> list[str]:
    return ["".join(pair) for pair in combinations(word, 2)]


def first_match(values: list[int], target: int) -> int:
    for pair in combinations(values, 2):
        if sum(pair) == target:
            return pair[0] * pair[1]
    return -1


def sizes(values: list[int]) -> None:
    for r in range(len(values) + 2):
        n = 0
        for combo in combinations(values, r):
            n += 1 + len(combo)
        print(r, n)


def nested(values: list[int]) -> int:
    total = 0
    for a, b in combinations(values, 2):
        for c, d in itertools.combinations([a, b, a + b], 2):
            total += c * d
    return total


def empty_inputs() -> None:
    nothing: list[int] = []
    for combo in combinations(nothing, 0):
        print("one empty combination", len(combo))
    for combo in combinations([1, 2], 3):
        print("never", len(combo))


def totals(values: list[int]) -> list[int]:
    return sorted({a + b for a, b in choose(values, 2)})


def readers(values: list[float]) -> None:
    for combo in combinations(values, 2):
        print(max(combo), min(combo), sorted(combo), list(combo))
        for item in combo:
            print(item)


def main() -> None:
    print(pairs_with_sum([1, 5, 7, 1], 6))
    triples(5)
    print(letters("abcd"))
    print(first_match([3, 9, 4, 6, 2], 10))
    sizes([7, 7, 8])
    print(nested([1, 2, 3]))
    empty_inputs()
    print(totals([1, 2, 3, 4]))
    readers([2.5, 1.0, 3.0])


if __name__ == "__main__":
    main()
