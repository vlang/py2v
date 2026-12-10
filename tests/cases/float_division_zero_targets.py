class Meter:
    def __init__(self) -> None:
        self.level = 10.0
        self.steps: list[str] = []

    def index(self, i: int) -> int:
        self.steps.append("index " + str(i))
        return i

    def divisor(self, d: float) -> float:
        self.steps.append("divisor " + str(d))
        return d


def shrink(d: float) -> None:
    m = Meter()
    levels = [1.0, 2.0, 3.0]
    m.level /= d
    levels[m.index(2)] /= m.divisor(d)
    levels[-1] /= 2.0
    print(m.level, levels, m.steps)


shrink(2.0)
shrink(4.0)
