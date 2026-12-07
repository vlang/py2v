def shift(x: float) -> float:
    return x + 1.0


def total(a: int, b: float) -> None:
    acc = 0.5
    acc += max(a, b)
    print(shift(max(a, b)), shift(min(a, b)), acc)


total(4, 3.5)
total(4, 4.5)
