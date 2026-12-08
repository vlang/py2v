def pair() -> tuple[int, int]:
    return 1, 2


def main() -> None:
    xs = [9, 9, 9]
    i = 0
    print(i, xs)
    i, xs[i] = pair()
    print(i, xs)
    j = 5
    j, k = pair()
    print(j, k)


main()
