class Rect:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h

    @property
    def Area(self) -> int:
        return self.w * self.h


r = Rect(2, 5)
print(r.Area)
