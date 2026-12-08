def pair() -> tuple[int, int]:
    return 7, 8


def main() -> None:
    xs = [0, 0, 0]
    xs[0], xs[1] = pair()
    print(xs)
    xs[2], xs[0] = pair()
    print(xs)


main()
