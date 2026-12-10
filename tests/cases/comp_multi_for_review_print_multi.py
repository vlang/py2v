def show(xs: list[int]) -> None:
    print(sorted(set(xs)), sum(sorted(set(xs))))


show([3, 1, 2, 1])
