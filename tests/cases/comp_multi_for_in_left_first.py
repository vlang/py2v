class Holder:
    def __init__(self) -> None:
        self.v = 1


def emit(h: Holder, x: int) -> int:
    print("emit")
    h.v = 2
    return x


def f(xs: list[int], ys: list[int]) -> None:
    h = Holder()
    print(h.v in {emit(h, x) for x in xs for y in ys})
    print(h.v not in {emit(h, x) for x in xs for y in ys})


f([1], [0])
