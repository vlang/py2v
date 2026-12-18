# str.zfill is padded only on a proven string; a class with its own zfill keeps
# its method, whatever its arity.
from math import *


class Badge:
    def __init__(self, label: str) -> None:
        self.label = label

    def zfill(self, width: int) -> str:
        return "[" + self.label + ":" + str(width) + "]"


class Grid:
    def __init__(self, rows: int) -> None:
        self.rows = rows

    def zfill(self, a: int, b: int) -> int:
        return self.rows * a + b


def pad(text: str, width: int) -> str:
    return text.zfill(width)


def main() -> None:
    print("42".zfill(5))
    print("-42".zfill(5))
    print("+42".zfill(5))
    print("-".zfill(3))
    print("".zfill(3))
    print("café".zfill(6))
    print("42".zfill(-2))
    width = floor(len("abcd") * 1.5)
    for text in ["7", "-7", "+7", "", "-", "café", "123456789"]:
        print(pad(text, width), pad(text, -2), text.zfill(width))
    badge = Badge("id")
    print(badge.zfill(4))
    grid = Grid(3)
    print(grid.zfill(2, 5))


main()
