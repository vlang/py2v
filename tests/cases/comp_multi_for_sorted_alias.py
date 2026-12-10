def ident(xs: list[int]) -> list[int]:
    return xs


sorted = ident


def f(xs: list[int]) -> None:
    print(sorted(set(xs)))


f([1, 2, 1])
