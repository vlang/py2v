class Grid:
    ROWS = 2
    LIMITS = (1, 5)
    Name = "grid"

    def __init__(self, N: int) -> None:
        self.N = N
        self.Cells = [0] * N
        self.ROW_COUNT = Grid.ROWS + self.ROWS

    def total(self) -> int:
        for c in range(self.N):
            self.Cells[c] = c * self.ROW_COUNT
        return sum(self.Cells) + self.LIMITS[1]

    def label(self) -> str:
        return self.Name + str([self.ROWS + i for i in range(2)])


class Wide(Grid):
    def __init__(self, N: int) -> None:
        super().__init__(N)
        self.Extra: int = self.ROWS + 1

    def more(self) -> int:
        return self.ROWS * self.N


class Shadow:
    SIZE = 3

    def __init__(self) -> None:
        self.SIZE = 4


g = Grid(3)
print(g.total(), g.N, g.Cells, g.ROW_COUNT, Grid.ROWS, g.label())
w = Wide(4)
print(w.more(), w.total(), w.Extra, Shadow().SIZE, Shadow.SIZE)
