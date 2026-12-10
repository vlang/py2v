def coefficients(order: int) -> list[float]:
    return [1.0] + [0.0] * order


def rotate(points: list[int], start: int) -> list[int]:
    return points[start:] + points[:start]


def next_row(rows: list[list[int]]) -> list[int]:
    padded = [0] + rows[-1] + [0]
    return [padded[i] + padded[i + 1] for i in range(len(padded) - 1)]


def evens(limit: int) -> list[int]:
    return [2] + [n for n in range(4, limit, 2)]


def left() -> list[str]:
    print("left")
    return ["l"]


def right() -> list[str]:
    print("right")
    return ["r"]


print(coefficients(3))
print([0] * 3 + [1] * 2)
print(rotate([1, 2, 3, 4, 5], 2))
print(next_row([[1], [1, 1]]))
print(evens(11))
squares = [n * n for n in range(4)]
halves = [n / 2 for n in range(3)]
print(squares[1:] + squares[:1], halves + [2.5])
print(left() + right() + left())
words = ["b", "a"]
loud = [word.upper() for word in words]
print(loud + words[::-1])
grid = [[1, 2], [3]]
print(grid[1:] + [row[:1] for row in grid])
empty: list[int] = []
print([] + squares, squares + [], empty + empty, squares + squares)
