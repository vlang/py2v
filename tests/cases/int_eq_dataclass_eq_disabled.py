from dataclasses import dataclass
from typing import Any


@dataclass(eq=False)
class Cell:
    value: Any


def check(left: Cell, alias: Cell, other: Cell) -> None:
    print(left == alias, left == other, left != other)


if __name__ == "__main__":
    left = Cell(5)
    check(left, left, Cell(5))
