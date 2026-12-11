"""itertools.combinations_with_replacement where each tuple is read item by item."""

import itertools
import itertools as tools
from itertools import combinations_with_replacement
from itertools import combinations_with_replacement as multisets


def checkouts(limit: int) -> int:
    singles: list[int] = [*list(range(1, 6)), 7]
    doubles: list[int] = [2 * x for x in range(1, 6)] + [14]
    values: list[int] = singles + doubles + [0]
    found = 0
    for double in doubles:
        for throw1, throw2 in combinations_with_replacement(values, 2):
            if double + throw1 + throw2 < limit:
                found += 1
    return found


def repeated(word: str) -> list[str]:
    return [a + b for a, b in combinations_with_replacement(word, 2)]


def dice(n: int) -> None:
    for a, b, c in multisets(range(n), 3):
        print(a, b, c)


def first_match(values: list[int], target: int) -> int:
    answer = -1
    for combo in combinations_with_replacement(values, 3):
        if sum(combo) == target:
            answer = combo[0] * combo[1] * combo[-1]
            break
    return answer


def sizes(values: list[int]) -> None:
    for r in range(4):
        n = 0
        for combo in combinations_with_replacement(values, r):
            n += 1 + len(combo)
        print(r, n)


def nested(values: list[int]) -> int:
    total = 0
    for a, b in combinations_with_replacement(values, 2):
        for c, d in itertools.combinations_with_replacement([a, b], 2):
            total += c * d
    return total


def empty_inputs() -> None:
    nothing: list[int] = []
    for empty in combinations_with_replacement(nothing, 0):
        print("one empty selection", len(empty))
    for unseen in combinations_with_replacement(nothing, 1):
        print("never", len(unseen))
    for larger in combinations_with_replacement([5], 3):
        print("more than the pool", larger[0], len(larger))


def item() -> int:
    print("pool")
    return 1


def size() -> int:
    print("size")
    return 2


def order() -> None:
    for t in combinations_with_replacement([item(), 2], size()):
        print(len(t))
        break


def main() -> None:
    print(checkouts(20))
    print(repeated("xyz"))
    dice(3)
    print(first_match([4, 1, 3], 9))
    sizes([7, 7, 8])
    print(nested([1, 2, 3]))
    empty_inputs()
    order()
    for _ in tools.combinations_with_replacement(range(3, 0, -2), 1):
        print("discarded")


if __name__ == "__main__":
    main()
