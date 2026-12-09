def show(xs: list[float]) -> None:
    print(sorted(set(xs)))


def pair(x: float, y: float) -> None:
    print(sorted(set([x, y])))


def main() -> None:
    whole = [1, 2.0]
    mixed = [1, 2.5]
    grown = [1.5, 2.5]
    grown.append(1)
    declared: list[float] = [3, 4]
    print(sorted(set(whole)))
    print(sorted(set(mixed)))
    print(sorted(set(grown)))
    print(sorted(set(declared)))
    show([1, 2.5])
    pair(1, 2.5)


if __name__ == "__main__":
    main()
