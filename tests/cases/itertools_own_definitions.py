"""A program that defines its own functions named like itertools'."""


def count(start: int) -> list[int]:
    return [start, start * 10]


def permutations(items: list[int], r: int) -> list[int]:
    return [item * r for item in items]


def combinations(items: str, r: int) -> list[str]:
    return [items[:r], items[r:]]


def combinations_with_replacement(items: list[int], r: int) -> list[int]:
    return [item + r for item in items]


def product(first: list[int], second: list[int]) -> list[int]:
    return [len(first), len(second)]


def main() -> None:
    for n in count(3):
        print(n)
    for p in permutations([1, 2, 3], 2):
        print(p)
    for c in combinations("abc", 2):
        print(c)
    for w in combinations_with_replacement([4, 5], 2):
        print(w)
    for q in product([1], [2, 3]):
        print(q)


main()
