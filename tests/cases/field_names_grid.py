class Grid:
    ROWS = 2

    def __init__(self, N: int) -> None:
        self.N = N
        self.Cells = [[0] * N for _ in range(Grid.ROWS)]

    def fill(self) -> int:
        for r in range(Grid.ROWS):
            for c in range(self.N):
                self.Cells[r][c] = r * self.N + c
        return sum(sum(row) for row in self.Cells)


g = Grid(3)
print(g.fill(), g.N, getattr(g, "N"), Grid.ROWS)
print(g.Cells, hasattr(g, "Cells"))
