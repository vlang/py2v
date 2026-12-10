"""A name `count` that is not itertools.count where the call is made."""

from itertools import count


def own() -> int:
    def count(start: int) -> list[int]:
        return [start, start + 1]

    total = 0
    for n in count(4):
        total += n
    return total


def library() -> int:
    for n in count(4):
        if n > 5:
            return n
    return 0


print(own(), library())
