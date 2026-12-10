"""Members of the itertools module that py2v does not translate keep every itertools
call of the file as before, since such a member is written as an empty stub: a printed
tuple, a member no translation covers, and a count loop that alone would translate."""

import itertools


def shown() -> None:
    for p in itertools.permutations([1, 2, 3], 2):
        print(p)


def running() -> None:
    for x in itertools.accumulate([1, 2, 3]):
        print(x)


def first(words: list[str]) -> str:
    for n in itertools.count(0):
        return words[n]
    return ""


shown()
running()
print(first(["a", "b"]))
