import math


def spread(xs: list[float], ks: list[int]) -> int:
    return len({x for k in ks for x in xs})


def declared(xs: list[float], ks: list[int]) -> int:
    return len({x for k in ks for x in xs})


def main() -> None:
    limits: list[float] = [1, math.pi]
    print(len({v for k in range(2) for v in limits}))
    print(spread([1, 2.5], [1, 2]))


if __name__ == "__main__":
    main()
