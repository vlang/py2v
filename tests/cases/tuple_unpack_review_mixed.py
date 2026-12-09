def pair() -> tuple[int, int]:
    return 10, 20


def main() -> None:
    y = 2
    x, y = pair()
    print(x, y)
    y = 5
    y, z = pair()
    print(y, z)


main()
