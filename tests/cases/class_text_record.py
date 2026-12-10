"""The text of a dataclass or NamedTuple instance whose fields are int, float, str or bool."""

from dataclasses import dataclass, field
from typing import NamedTuple


@dataclass
class Point:
    name: str
    value: float
    n: int = 0
    ok: bool = False

    def scaled(self, k: float) -> float:
        return self.value * k


class Result(NamedTuple):
    name: str
    value: float


@dataclass(frozen=True)
class Flag:
    on: bool


class R(NamedTuple):
    n: int


@dataclass
class Hidden:
    n: int
    secret: int = field(default=7, repr=False)


@dataclass(repr=False)
class Quiet:
    n: int


@dataclass
class Bag:
    items: list[int]


if __name__ == "__main__":
    p = Point("a", 2.5, 3, True)
    print(p)
    print([p])
    print(f"{p} and {p!s}")
    print(str(p) + "!")
    print(Point("it's", 1e-05, -4))
    print(Point('say "hi"', 1e16))
    print(Point("both ' and \"", 6.0))
    print(Point("tab\there\n", float("inf")))
    print(Point("\x00é\\", -0.0, 10**9, True))
    print(Point("", 0.1 + 0.2), Point("x", 1 / 3))
    print(Result("power", 6.0))
    print([Result("power", 6.0), Result("x", 0.1)])
    print(Flag(True), Flag(False), [Flag(True)])
    print(R(1), [R(2)])
    print(p.scaled(2.0))
    p.n += 1
    p.name = "b"
    print(p, "then", p.n)
    # a field declared repr=False is left out of the text
    print(Hidden(1), [Hidden(2, 3)], Hidden(1).secret)
    # these keep their emission: only their fields are read here
    print(Quiet(2).n, Bag([1, 2]).items)
