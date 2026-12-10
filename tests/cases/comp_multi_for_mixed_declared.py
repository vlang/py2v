def half(n: int) -> float:
    return n / 2


def main(x: float, n: int, flag: bool) -> None:
    y: float = 2.5
    print(sorted(set([float(2), 1])))
    print(sorted(set([3 / 2, 1])))
    print(sorted(set([y, 1])))
    print(sorted(set([x, n])))
    print(sorted(set([half(3), 1])))
    print(sorted(set([n, flag])))
    print(sorted(set([n, 2 > 1])))


if __name__ == "__main__":
    main(2.5, 1, True)
