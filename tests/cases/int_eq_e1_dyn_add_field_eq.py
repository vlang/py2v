from dataclasses import dataclass
from typing import Any


@dataclass
class Cell:
    value: Any


def f(x: Any) -> Any:
    return x + 3


if __name__ == "__main__":
    print(Cell(f(2)) == Cell(5))
