"""str() of an instance is its __repr__ when the class defines no __str__."""

from dataclasses import dataclass
from typing import NamedTuple


class Plain:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return f"Plain({self.n})"


class Base:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return f"Base({self.n})"


class Child(Base):
    def __repr__(self) -> str:
        return f"Child({self.n})"


@dataclass
class Money:
    cents: int

    def __repr__(self) -> str:
        return f"${self.cents // 100}.{self.cents % 100:02d}"


class Pair(NamedTuple):
    a: int
    b: int

    def __repr__(self) -> str:
        return f"<{self.a}|{self.b}>"


class Both:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return f"Both({self.n})"

    def __str__(self) -> str:
        return f"both {self.n}"


def describe(p: Plain) -> str:
    return str(p) + "/" + f"{p}" + "/" + "{}".format(p)


if __name__ == "__main__":
    p = Plain(3)
    print(p)
    print([p, Plain(4)])
    print(describe(p))
    print("p is", p, "and", [p])
    print(Base(1), Child(2), [Base(3)], [Child(4)])
    print(Money(1234), [Money(5)])
    print(Pair(1, 2), [Pair(3, 4)])
    print(Both(1), str(Both(2)))
    for q in [Plain(1), Plain(2)]:
        print(q, end=" ")
    print()
