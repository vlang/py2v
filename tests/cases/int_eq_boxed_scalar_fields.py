from dataclasses import dataclass
from typing import Any

@dataclass
class Cell:
    value: Any

def dyn(x: Any) -> Any:
    return x + 3

def check(actual: Cell, expected: Cell, one: Cell) -> None:
    print(actual.value == expected.value)
    print(one.value == True, one.value == 1.0)
    print(actual.value != 5)

if __name__ == "__main__":
    check(Cell(dyn(2)), Cell(5), Cell(dyn(-2)))
