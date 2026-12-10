def flags(xs: list[int], ys: list[int]) -> list[bool]:
    return sorted({x > y for x in xs for y in ys})


print(flags([1, 3], [2]))
