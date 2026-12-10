def total(xs: list[int], ys: list[int]) -> int:
    py2v_comp1 = 99
    values: list[int] = sorted({x * y for x in xs for y in ys})
    print(values)
    return py2v_comp1 + sum(values)


print(total([1, 2], [3, 4]))
