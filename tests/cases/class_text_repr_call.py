"""repr() of an instance whose class is written at the call or where its name is bound."""

from dataclasses import dataclass
from typing import NamedTuple


class Node:
    def __init__(self, length: int) -> None:
        self.minn: int = -1
        self.maxx: int = -1
        self.map_left: list[int] = [-1] * length
        self.left: Node | None = None
        self.right: Node | None = None

    def __repr__(self) -> str:
        return f"Node(min_value={self.minn} max_value={self.maxx})"


@dataclass
class Token:
    offset: int
    length: int
    indicator: str

    def __repr__(self) -> str:
        return f"({self.offset}, {self.length}, {self.indicator})"


class Both:
    def __init__(self, n: int) -> None:
        self.n = n

    def __repr__(self) -> str:
        return f"Both({self.n})"

    def __str__(self) -> str:
        return f"both {self.n}"


@dataclass
class Station:
    gas_quantity: int
    cost: int


class Result(NamedTuple):
    name: str
    value: float


if __name__ == "__main__":
    node = Node(length=27)
    print(repr(node))
    print(repr(node) == str(node))
    node.minn = 2
    print(repr(node), node.maxx)
    token = Token(1, 2, "c")
    print(repr(token), str(token), [Token(3, 4, "d")])
    print(repr(Both(3)), Both(3))
    print(repr(Station(5, 2)), len(repr(Station(5, 2))))
    print(repr(Result("power", 6.0)), repr(Result("half", 1 / 2)))
    made = Station(4, 4)
    made.cost += 1
    print(f"<{repr(made)}>", repr(made) == str(made))
