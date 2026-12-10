"""itertools.product where each tuple is read item by item."""

import itertools
from itertools import product
from itertools import product as cartesian


def bits(n: int) -> None:
    for word in product([0, 1], repeat=n):
        print(sum(word), len(word))


def pairs(first: str, second: str) -> list[str]:
    return [a + b for a, b in product(first, second)]


def frequencies(sides: int, dice: int) -> list[int]:
    totals = [0] * (sides * dice + 1)
    faces = range(1, sides + 1)
    for numbers in product(faces, repeat=dice):
        totals[sum(numbers)] += 1
    return totals


def first_key(target: int) -> int:
    for key in cartesian(range(97, 123), repeat=3):
        if key[0] * key[1] - key[2] == target:
            return key[0] + key[1] + key[2]
    return -1


def empty_cases() -> None:
    n = 0
    for empty in product():
        n += 1 + len(empty)
    for empty in product([1, 2], repeat=0):
        n += 10 + len(empty)
    nothing: list[int] = []
    for never in product([1, 2], nothing):
        n += 100 + len(never)
    print(n)


def grid(width: int, height: int) -> int:
    total = 0
    for x, y in itertools.product(range(width), range(height)):
        for a, b, c in product([x, y], [1], [x + y]):
            total += a * b + c
    return total


def main() -> None:
    bits(3)
    print(pairs("ab", "xyz"))
    print(frequencies(4, 3))
    print(first_key(9000))
    empty_cases()
    print(grid(3, 2))


if __name__ == "__main__":
    main()
