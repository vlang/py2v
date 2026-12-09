from typing import Tuple


def report() -> None:
    quotient, remainder = split(17, 5)
    print(quotient, remainder)
    for step in range(3):
        quotient, remainder = split(quotient + remainder + step, 2)
    print(quotient, remainder)
    _, last = words()
    print(last)


def split(x: int, y: int) -> Tuple[int, int]:
    return x // y, x % y


def words() -> tuple[str, str]:
    return "left", "right"


def shadowed() -> None:
    def split(x: int, y: int) -> list[int]:
        return [x, y]

    a, b = split(4, 6)
    print(a, b)


report()
shadowed()
