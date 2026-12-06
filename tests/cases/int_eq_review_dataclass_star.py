from dataclasses import *
from typing import Any

@dataclass
class Cell:
    value: Any

if __name__ == "__main__":
    print(Cell(5) == Cell(5))
