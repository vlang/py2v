class Grid:
    def __init__(self) -> None:
        self.cells = [1, 2]

    def grow(self, n: int) -> None:
        for _ in range(n):
            self.cells = [c + c for c in self.cells]


def doubled(n: int) -> list[int]:
    xs = [1, 3]
    for _ in range(n):
        xs = [x + x for x in xs]
    return xs


def filtered(n: int) -> list[int]:
    xs = [1, -3, 5]
    for _ in range(n):
        xs = [x + x + 1 for x in xs if x + x != 0]
    return xs


def appended(n: int) -> list[int]:
    rows = [[1, 1]]
    for _ in range(n):
        rows.append([x + x for x in rows[-1]])
    return rows[-1]


def nested(n: int) -> list[list[int]]:
    grid = [[1, 2], [3, 4]]
    for _ in range(n):
        grid = [[v + v for v in row] for row in grid]
    return grid


def step(values: list[int]) -> list[int]:
    return [v + v for v in values]


def stepped(n: int) -> list[int]:
    values = [1, 7]
    for _ in range(n):
        values = step(values)
    return values


def untyped(xs, n):
    while n > 0:
        xs = [x + x - 1 for x in xs]
        n -= 1
    return xs


def unchanged(n: int) -> None:
    xs = [1, 2, 3]
    fs = [1.5]
    ws = ["a"]
    for _ in range(n):
        xs = [xs[i] + i for i in range(len(xs))]
        xs = [-x for x in xs]
        xs = [x - 1 for x in xs]
        fs = [f + f for f in fs]
        ws = [w + w for w in ws]
    print(xs, fs, ws)


def reparsed(n: int) -> list[int]:
    xs = [1, 2]
    for _ in range(n):
        xs = [int(str(x + x)) for x in xs]
    return xs


def keep(values: list[int]) -> list[int]:
    return values


def copied(n: int) -> list[int]:
    values = [1, 7]
    for _ in range(n):
        values = list(step(values))
        values = step(values)[:]
        values = keep(step(values))
    return values


def hidden(n: int) -> list[int]:
    xs = [0, 2]
    while n:
        xs = [(x if x else 1) + (x if x else 1) for x in [y for y in xs]]
        xs = [sum([x]) + max([x]) for x in xs]
        n -= 1
    return xs


grid = Grid()
grid.grow(3)
print(grid.cells)
print(doubled(3), filtered(3), appended(3), nested(3), stepped(3), untyped([5], 3))
unchanged(3)
totals = [1, 2]
for _ in range(3):
    totals = [t + t for t in totals]
print(totals)
print(reparsed(3), copied(3), hidden(3))
