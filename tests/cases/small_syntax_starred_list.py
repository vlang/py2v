def extend(path: list[int], nums: list[int], index: int) -> list[int]:
    return [*path, nums[index]]


def shifted(board: list[int], row: int, col: int) -> list[int]:
    return [*board, row - col, row + col]


def scaled(values: list[float], factor: float) -> list[float]:
    return [*values, values[0] * factor]


def grow(rows: list[list[int]], n: int) -> list[list[int]]:
    return [*rows, [n, n + 1]]


base = [1, 2]
longer = extend(base, [7, 8, 9], 2)
longer.append(5)
print(base, longer)
print(shifted([4], 3, 1))
print(scaled([1.5, 2.0], 2.0))
print(grow([[0, 1]], 2))
