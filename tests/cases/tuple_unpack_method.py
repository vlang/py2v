def bounds(n: int) -> tuple[int, int]:
    return n - 1, n + 1


class Box:
    def __init__(self, n: int) -> None:
        self.n = n
        self.low = 0
        self.high = 0

    def fill(self) -> None:
        self.low, self.high = bounds(self.n)

    def show(self) -> None:
        first, second = self.pair()
        print(first, second, self.low, self.high)

    def pair(self) -> tuple[int, int]:
        return self.n, self.n * 2


def main() -> None:
    box = Box(3)
    box.fill()
    box.show()


main()
