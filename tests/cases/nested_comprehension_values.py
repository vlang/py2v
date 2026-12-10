print([{y: x + y for y in range(2)} for x in range(3)])
print(len({x: sum(x + y for y in [1, 2]) for x in [1, 2]}))
print(len([[(x, y) for y in [1, 2]] for x in [1, 2]]))
print([[row[pos] for pos in [-1, 0]] for row in [[1, 2], [3, 4]]])
print([[row[pos - 1] for pos in [0, 1]] for row in [[1, 2], [3, 4]]])
print([[row[:pos] for pos in [-1, 10]] for row in [[1, 2], [3, 4]]])
flags = [[len(w) == y for y in [1, 2]] for w in ["a", "bb"]]
print(flags)
assert flags[0][0]
print([[len(w) == y for y in [1, 2]] for w in ["a", "bb"]])
assert [[x * y for y in range(3)] == [0, 2, 4] for x in range(3)] == [False, False, True]
assert [4 in {x * y for y in range(3)} for x in range(3)] == [False, False, True]


def take(items: list[int]) -> list[int]:
    return items


def squares(rows: list[int]) -> list[list[int]]:
    return [take([x * y for y in range(3)]) for x in rows]


def row_totals(rows: list[dict[str, int]]) -> list[int]:
    return [sum(value + len(row) for key, value in row.items() if key != "") for row in rows]


def scaling(factor: float) -> list[list[float]]:
    factor = float(factor)
    return [[factor * int(x == y) for x in range(2)] for y in range(2)]


def main() -> None:
    grid = [squares([1, 2]), squares([3])]
    assert grid[0][1] == [0, 2, 4]
    print(grid)
    print(row_totals([{"one": 1}, {"a": 1, "b": 2, "": 10}]))
    print(scaling(5))
    print([1 + sum(x * y for y in range(3)) for x in range(3)])
    print([1.0 + sum(x * y / 2 for y in range(3)) for x in range(3)])


if __name__ == "__main__":
    main()
