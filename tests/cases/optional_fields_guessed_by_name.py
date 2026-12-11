class Cell:
    def __init__(self, value: int) -> None:
        self.value = value
        self.left = None
        self.right = None


cell = Cell(1)
cell.left = Cell(2)
setattr(cell, "right", Cell(3))
print(cell.left.value, cell.right.value)
