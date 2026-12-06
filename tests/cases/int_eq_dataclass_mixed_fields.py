from dataclasses import dataclass
from typing import Any


@dataclass
class Cell:
    value: Any
    label: str


def dyn(x: Any) -> Any:
    return x + 3


def check(left: Cell, same: Cell, different: Cell) -> None:
    print(left == same, left == different)


if __name__ == "__main__":
    check(Cell(dyn(2), "x"), Cell(5, "x"), Cell(5, "y"))
