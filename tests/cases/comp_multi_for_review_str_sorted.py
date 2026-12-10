def comp_text(xs: list[int], ys: list[int]) -> str:
    return str(sorted({x + y for x in xs for y in ys}))


def labelled(xs: list[int]) -> str:
    return "x:" + str(sorted(set(xs)))


print(comp_text([1, 2, 3], [10, 20]))
print(labelled([3, 1, 2, 1]))
