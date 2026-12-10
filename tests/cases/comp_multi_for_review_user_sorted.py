def sorted(values: set[int]) -> int:
    return len(values) * 100


def counted(xs: list[int], ys: list[int]) -> int:
    return sorted({x + y for x in xs for y in ys})


print(counted([1, 2], [2, 3]))
