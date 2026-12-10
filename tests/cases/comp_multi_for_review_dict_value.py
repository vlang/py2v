def grouped(xs: list[int], ys: list[int]) -> dict[str, list[int]]:
    return {"items": sorted({x + y for x in xs for y in ys})}


print(grouped([1, 2, 3], [10, 20]))
