from typing import Any

class Cell:
    value: Any

    def __init__(self, value: Any):
        self.value = value

def dyn(x: Any) -> Any:
    return x + 3

if __name__ == "__main__":
    left = Cell(dyn(2))
    alias = left
    print(left == alias, left != Cell(dyn(2)))
    print(Cell(dyn(2)) == Cell(5), [Cell(dyn(2))] == [Cell(5)])
