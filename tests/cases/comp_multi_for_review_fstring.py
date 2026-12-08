def describe(xs: list[int], ys: list[int]) -> str:
    return f"items={sorted({x + y for x in xs for y in ys})}"


print(describe([1, 2, 3], [10, 20]))
