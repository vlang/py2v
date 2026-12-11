# A field declared a list, tuple or set of bools shows them as True and False, also where the
# types of a dataclass's or NamedTuple's instances are only known from the class.
from dataclasses import dataclass, field
from typing import List, NamedTuple


@dataclass
class Board:
    cells: list[bool]
    rows: List[List[bool]]
    seen: set[bool]
    pending: list[bool] = field(default_factory=list)

    def show(self) -> str:
        return "cells " + str(self.cells) + f" pending {self.pending}"


@dataclass
class Labeled(Board):
    name: str = ""


class Base:
    flags: list[bool]

    def __init__(self) -> None:
        self.flags = [True, False]


class Renamed(Base):
    flags: str

    def __init__(self) -> None:
        self.flags = "word"


class Retyped(Base):
    def __init__(self) -> None:
        self.flags = "text"


@dataclass
class Pair:
    both: tuple[bool, bool]
    one: tuple[bool]


class Probe(NamedTuple):
    hits: list[bool]
    count: int


def main() -> None:
    board = Board([True, False], [[False], [True, True]], {3 > 2}, [1 > 2])
    print(board.cells, board.rows, board.seen)
    print(str(board.rows), f"{board.seen}", "%s" % (board.pending,))
    print(board.show())
    labeled = Labeled([x > 1 for x in [1, 2]], [], set(), [], "x")
    print(labeled.cells, f"{labeled.seen}", labeled.name)
    probe = Probe([False], 1)
    print(str(probe.hits), f"{probe.hits}")
    print(str(Renamed().flags), f"{Retyped().flags}", Base().flags)
    pair = Pair((True, False), (probe.count > 5,))
    print(pair.both, str(pair.one), f"{pair.both}")


main()
