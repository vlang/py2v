def halves(xs: list[int], ys: list[int]) -> None:
    print(sorted({x / y for x in xs for y in ys}))


def distinct(xs: list[float]) -> None:
    print(sorted(set(xs)))


def main() -> None:
    print(sorted(set([2.5, 1.5, 2.5])))
    ratios = [0.5, 0.25, 0.5]
    print(sorted(set(ratios)))
    counts = [3, 1, 2, 1]
    counts.append(3)
    print(sorted(set(counts)))
    distinct([1.5, 0.5, 1.5])
    halves([1, 2, 3], [2, 4])


if __name__ == "__main__":
    main()
