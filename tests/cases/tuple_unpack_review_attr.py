class Box:
    def __init__(self) -> None:
        self.a = 0


def pair() -> tuple[int, int]:
    return 3, 4


def main() -> None:
    obj = Box()
    obj.a, b = pair()
    print(obj.a, b)


main()
