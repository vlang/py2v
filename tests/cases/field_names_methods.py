from typing import Protocol


class Shape(Protocol):
    def Area(self) -> int: ...


class Sq:
    def __init__(self, n: int) -> None:
        self.n = n
        self.Log: list[str] = []

    def Area(self) -> int:
        return self.n * self.n

    def N(self) -> int:
        return self.n

    def Init(self) -> str:
        return "init"

    def Grow(self, k: int) -> None:
        self.n += k
        self.Log.append("grow")

    @staticmethod
    def Make(k: int) -> "Sq":
        return Sq(k)


class Big(Sq):
    def Area(self) -> int:
        return super().Area() * 10

    def Twice(self) -> int:
        return self.Area() * 2


def total(s: Shape) -> int:
    return s.Area()


s = Sq(3)
s.Grow(1)
print(s.Area(), s.N(), s.Init(), s.Log, total(s))
print(Sq.Make(5).Area())
b = Big(2)
print(b.Area(), b.Twice(), total(b))
print([s.Area(), b.Area()], s.Area() == 16)
