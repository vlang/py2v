from dataclasses import dataclass
from typing import Any

@dataclass
class Cell:
    value: Any

def dyn(x: Any) -> Any:
    return x + 3

if __name__ == "__main__":
    print(Cell(dyn(2)).value == Cell(5).value)
    print(Cell(dyn(-2)).value == True, Cell(dyn(-2)).value == 1.0)
    print(Cell(dyn(2)).value != 5)
