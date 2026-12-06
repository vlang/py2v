from dataclasses import dataclass
from typing import Any

@dataclass
class Cell:
    value: Any

if __name__ == "__main__":
    a = Cell(1)
    b = Cell(True)
    c = Cell(1.0)
    print(a.value is b.value, a.value is c.value, a.value is not b.value)
