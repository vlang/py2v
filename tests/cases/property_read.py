class Rect:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h

    @property
    def area(self) -> int:
        return self.w * self.h

    @property
    def label(self) -> str:
        return f"{self.w}x{self.h}"

    def bigger(self, other: "Rect") -> bool:
        return self.area > other.area


class Square(Rect):
    def __init__(self, n: int) -> None:
        super().__init__(n, n)


def describe(r: Rect) -> str:
    return r.label + "=" + str(r.area)


r = Rect(2, 5)
s = Square(3)
print(r.area, r.area + 1, f"{r.label}: {r.area:>4}", describe(r))
print([r.area, s.area], r.bigger(Rect(3, 3)), s.area == 9, max(r.area, s.area), s.label)
t = (r.area, s.area)
d = {"r": r.area}
print(t, d, abs(r.area - 100), -s.area, r.area // 3, [r.label, s.label])
