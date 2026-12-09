class P:
    def __init__(self) -> None:
        self.k = 3

    def pair(self) -> tuple[int, int]:
        return self.k, self.k + 1


def main() -> None:
    p = P()
    a, b = p.pair()
    print(a, b)


main()
