def count(values: set[int]) -> int:
    return len(values)


def made(xs: list[int], ys: list[int]) -> set[int]:
    return {a * b for a in xs for b in ys}


def passed(xs: list[int], ys: list[int]) -> None:
    print(count({a * b for a in xs for b in ys}))
    seen = {a * b for a in xs for b in ys}
    print(len(seen))
    print(seen)
    print(sorted(made(xs, ys)))


if __name__ == "__main__":
    passed([3, 2, 1], [1, 2])
