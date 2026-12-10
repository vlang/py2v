def f(xs: list[float], ys: list[int]) -> None:
    print(len({x for x in xs for y in ys}))


f([float("nan"), float("nan")], [1, 2])
