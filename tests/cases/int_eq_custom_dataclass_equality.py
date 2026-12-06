from dataclasses import dataclass
from typing import Any

@dataclass
class Cell:
    value: Any

    def __init__(self, value: Any):
        self.value = value

    def __eq__(self, other: "Cell") -> bool:
        return not (self.value == other.value)

def dyn(x: Any) -> Any:
    return x + 3

if __name__ == "__main__":
    print(Cell(dyn(2)) == Cell(5), Cell(dyn(2)) != Cell(5))
