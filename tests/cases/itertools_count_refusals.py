"""Uses of itertools.count that stay as before: not the whole iterable of a for
statement, a float or keyword start, a step that is not a literal, or a loop name
the body assigns."""

from itertools import count


def float_start() -> float:
    for x in count(0.5):
        if x > 2:
            return x
    return 0.0


def keyword_start() -> int:
    for n in count(start=3):
        if n > 4:
            return n
    return 0


def zipped(words: list[str]) -> int:
    total = 0
    for i, w in zip(count(1), words):
        total += i * len(w)
    return total


def reassigned() -> int:
    for n in count(1):
        n += 10
        if n > 12:
            return n
    return 0


def variable_step(step: int) -> int:
    for n in count(0, step):
        if n > 5:
            return n
    return 0


print(float_start(), keyword_start(), zipped(["a", "bb"]), reassigned(), variable_step(2))
